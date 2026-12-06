"""Build the playground: a static page for GitHub Pages (Settings, Pages, deploy from the docs/ folder).

    python build/site.py                 render the README's library thumbnails and write the page
    python build/site.py --skip-render   rewrite the page, styles, tokens and live scene data only

Writes docs/index.html and docs/site/ (styles, fonts, per-colour tokens, scene templates). The page draws every scene
live in any colour, shade or custom colour; it needs no build step or server code and links to release downloads for
the skill zips and slide templates.
"""

import argparse
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src" / "scripts"))
sys.path.insert(0, str(REPO / "build"))
import scenes  # noqa: E402
from build import COLORS, VERSION  # noqa: E402
from export import tokens_css, variant_css  # noqa: E402
import new_theme  # noqa: E402
from kit import FONT_MANIFEST, ROOT, SYS, F, T, grain_amp, grain_field, load_theme, render, set_theme  # noqa: E402
from new_theme import NAMES, STEPS  # noqa: E402
from readme import BEST_FOR, ORDER  # noqa: E402

OWNER = "Amircode2050"
REPO_URL = f"https://github.com/{OWNER}/lantern-design-system"
DOCS, SITE = REPO / "docs", REPO / "docs" / "site"
FEATURED = ["supply_chain", "cloud_computing", "data_centre", "power_grid", "knowledge_base", "sales_funnel"]
SHORT = {
    "supply_chain": "Supply chain",
    "cloud_computing": "The cloud",
    "data_centre": "Data centre",
    "power_grid": "Power grid",
    "knowledge_base": "Knowledge base",
    "sales_funnel": "Sales funnel",
    "ai_agent": "AI agent",
    "tech_debt": "Technical debt",
}


def styles():
    """lantern.css: the type scale once, each type set, then every colour and variant as attribute blocks."""
    out = [":root {"]
    for name, s in SYS["type_scale"].items():
        out += [f"  --fs-{name}: {s['size']}px;", f"  --lh-{name}: {s['line']}px;"]
    out += [f"  --space-{i + 1}: {v}px;" for i, v in enumerate(SYS["spacing"])]
    out += [f"  --radius-{i + 1}: {v}px;" for i, v in enumerate(SYS["radius"])] + ["}"]
    for key, d in SYS["type_sets"].items():
        fonts = " ".join(f"--font-{r}: {SYS['fonts'][d[r]]['stack']};" for r in ("display", "sans", "mono"))
        out.append(f'[data-type="{key}"] {{ {fonts} --subtitle-style: {d["subtitle_style"]}; }}')
    for c, k, _, tok in themes():
        for v in ("dark", "light"):
            body = variant_css(tok["variants"][v]["colors"], v == "light")
            out.append(f'[data-color="{c}"][data-shade="{k}"][data-theme="{v}"] {{\n  color-scheme: {v};\n  {body}\n}}')
    (SITE / "lantern.css").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")


def fonts():
    """The page is in English, so it serves the Latin files of every family (with their unicode ranges)."""
    out = SITE / "fonts"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    rules = []
    for f in FONT_MANIFEST["files"]:
        if f["subset"] != "latin":
            continue
        shutil.copy(ROOT / "assets" / "fonts" / f"{f['file']}.woff2", out / f"{f['file']}.woff2")
        rules.append(
            f"@font-face {{ font-family: '{f['family']}'; font-weight: {f['weight']}; font-style: {f['style']}; "
            f"font-display: swap; unicode-range: {f['range']}; src: url(fonts/{f['file']}.woff2) format('woff2'); }}"
        )
    shutil.copy(ROOT / "assets" / "fonts" / "LICENSES.txt", out / "LICENSES.txt")
    (SITE / "fonts.css").write_text("\n".join(rules) + "\n", encoding="utf-8", newline="\n")


def images():
    """The library thumbnails for the README, spread across the colours (the page draws its scenes live)."""
    from PIL import Image

    tmp = Path(tempfile.mkdtemp(prefix="lantern-site-"))
    (SITE / "lib").mkdir(parents=True, exist_ok=True)

    def save(svg, out, width):
        png = render(svg, str(tmp / "frame.png"), scale=1)
        im = Image.open(png).convert("RGB")
        im.thumbnail((width, width))
        im.save(out, "WEBP", quality=80, method=6)

    for i, s in enumerate(scenes.SCENES):
        c = ORDER[i % len(ORDER)]
        set_theme(load_theme(c).get("default_variant", "dark"), c)
        save(scenes.build(s, 3.0), SITE / "lib" / f"{s}.webp", 800)


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def themes():
    """Every colour and each of its shade options as (colour, shade key, shade name, theme). A shade is the colour's
    recipe rebuilt around another core, exactly as `new_theme.py <name> <hex> --from <colour>` would build it."""
    out = []
    for c in ORDER:
        tok = load_theme(c)
        r = dict(
            harmony="warm", accent=None, ground_chroma=1.0, deep=1.0, type=None, default_variant="dark", label=None
        )
        r.update({k: v for k, v in (tok.get("recipe") or {}).items() if v is not None})
        for sh in tok.get("shades") or [{"name": tok["name"], "core": tok["core"]}]:
            t = tok
            if sh["core"].lower() != tok["core"].lower():
                t = new_theme.build(
                    c,
                    sh["core"],
                    r["harmony"],
                    r["accent"],
                    r["ground_chroma"],
                    r["deep"],
                    r["type"],
                    r["default_variant"],
                    tok.get("shades"),
                    r["label"],
                )
                t["name"] = tok["name"]
            out.append((c, slug(sh["name"]), sh["name"], t))
    return out


def use(c, t, v):
    """Point kit's T at a theme dict (shades are not files, so set_theme cannot load them)."""
    x = t["variants"][v]
    T.__dict__.clear()
    T.__dict__.update(x["colors"])
    T.__dict__.update(x["fx"])
    T.variant, T.light, T.color, T.name, T.tok = v, v == "light", c, t["name"], t


def flat(t, v):
    """Every hex token of a variant by name; list entries are NAME.i."""
    out = {}
    for d in (t["variants"][v]["colors"], t["variants"][v]["fx"]):
        for k, x in d.items():
            for i, y in enumerate(x) if isinstance(x, list) else [(None, x)]:
                if isinstance(y, str) and HEX.fullmatch(y):
                    out[k if i is None else f"{k}.{i}"] = y.lower()
    return out


HEX = re.compile(r"#[0-9a-fA-F]{6}\b")
FONT = re.compile(r'font-family="([^"]*)"')
ITALIC = re.compile(r'font-style="(italic|normal)"')


def recipes(slots, all_t, v):
    """How to rebuild each colour slot of a scene for a colour the page makes up: a token, a mix of two tokens, or
    (rare) nothing, when the page falls back to re-hueing the nearest installed colour's value."""
    import numpy as np

    names = sorted(set.intersection(*(set(flat(t, v)) for *_, t in all_t)))
    rgb = lambda h: [int(h[i : i + 2], 16) for i in (1, 3, 5)]
    tok = np.array([[rgb(flat(t, v)[n]) for *_, t in all_t] for n in names], float)  # (n, themes, 3)
    A, D = tok[:, None], tok[None, :] - tok[:, None]
    dd = (D * D).sum((2, 3))
    out = []
    for slot in slots:
        S = np.array([rgb(h) for h in slot], float)
        exact = np.where((np.abs(tok - S).max((1, 2))) == 0)[0]
        if len(exact):
            out.append([names[exact[0]]])
            continue
        t = np.where(dd > 0, ((S - A) * D).sum((2, 3)) / np.maximum(dd, 1e-9), 0).clip(0, 1)
        err = np.abs(np.round(A + t[..., None, None] * D) - S).max((2, 3))
        i, j = np.unravel_index(err.argmin(), err.shape)
        out.append([names[i], names[j], round(float(t[i, j]), 4)] if err[i, j] <= 1 else [])
    return out


def scene_data():
    """docs/site/scenes/<scene>.json: the scene as an SVG template per variant, with each colour a numbered slot, the
    fonts as type-set placeholders, and the slot values for every colour and shade; the page fills them in live."""
    out = SITE / "scenes"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    all_t = themes()
    plain = scenes.callout  # each numbered part in its own group, so the page can light one up on hover
    scenes.callout = lambda *a, **k: f'<g class="part">{plain(*a, **k)}</g>'
    for s in scenes.SCENES:
        doc = {"tpl": {}, "pal": {}, "mix": {}}
        for v in ("dark", "light"):
            runs = []
            for c, _, _, t in all_t:
                use(c, t, v)
                F.use(SYS["default_type_set"])
                runs.append(scenes.build(s, 3.0))
            shape = {HEX.sub("#", r) for r in runs}
            assert len(shape) == 1, f"{s} {v}: the drawing changes with the colour, not only its hex values"
            F.use("modern")  # its subtitles are upright, the default's italic: the difference marks the subtitle slots
            upright = [m.group(1) for m in ITALIC.finditer(scenes.build(s, 3.0))]
            stacks = {
                SYS["fonts"][SYS["type_sets"][SYS["default_type_set"]][r]]["stack"]: r[0].upper()
                for r in ("display", "sans", "mono")
            }
            assert "@" not in runs[0], f"{s}: '@' marks the template slots, so a scene may not contain it"
            seqs = [[h.lower() for h in HEX.findall(r)] for r in runs]
            slots, index = [], {}
            for col in zip(*seqs):
                index.setdefault(col, len(index))
                if index[col] == len(slots):
                    slots.append(col)
            it = iter(zip(*seqs))
            tpl = HEX.sub(lambda m: "@" + str(index[next(it)]) + "@", runs[0])
            tpl = FONT.sub(lambda m: f'font-family="@{stacks[m.group(1)]}@"', tpl)
            up = iter(upright)
            tpl = ITALIC.sub(lambda m: 'font-style="@I@"' if next(up) != m.group(1) else m.group(0), tpl)
            tpl = re.sub(r'(id="|url\(#|href="#)', r"\1@P@", tpl)
            doc["tpl"][v] = tpl
            doc["pal"][v] = {f"{c}/{k}": "".join(sl[i][1:] for sl in slots) for i, (c, k, *_) in enumerate(all_t)}
            doc["mix"][v] = recipes(slots, all_t, v)
        (out / f"{s}.json").write_text(json.dumps(doc, separators=(",", ":")), encoding="utf-8", newline="\n")
        print(s, flush=True)
    scenes.callout = plain
    set_theme("dark", SYS["default_color"])


def grain():
    """One tile of the static grain the renderer lays over every frame; the page blends it over the live scenes."""
    from PIL import Image

    n = grain_field(512, 512, grain_amp(1920))[..., 0]
    Image.fromarray((n * 255).round().astype("uint8"), "L").save(SITE / "grain.png", optimize=True)


def page():
    ref = new_theme.REF
    data = {
        "owner": OWNER,
        "steps": STEPS,
        "featured": FEATURED,
        "types": [
            [k, v["label"]] + [SYS["fonts"][v[r]]["stack"] for r in ("display", "sans", "mono")] + [v["subtitle_style"]]
            for k, v in SYS["type_sets"].items()
        ],
        "default_type": SYS["default_type_set"],
        "names": NAMES,
        "ref": {"core": ref["core"], "variants": ref["variants"]},
        "grain": {
            v: [ref["variants"][v]["fx"]["GRAIN_OVERLAY"], ref["variants"][v]["fx"]["GRAIN_SCREEN"]]
            for v in ("dark", "light")
        },
        "colors": {},
        "scenes": {
            n: {
                "title": " ".join(sc["title"]),
                "answer": sc["answer"],
                "alt": sc["alt"],
                "short": SHORT.get(n, n.replace("_", " ").capitalize()),
                "parts": [[title, txt] for _, _, title, txt in scenes.scene_words(n)["labels"]],
            }
            for n, sc in scenes.SCENES.items()
        },
    }
    for c, k, name, t in themes():
        if c not in data["colors"]:
            base = load_theme(c)
            data["colors"][c] = {
                "name": base["name"],
                "core": base["core"].lower(),
                "built": COLORS[c]["built"],
                "best": BEST_FOR[c],
                "variant": base.get("default_variant", "dark"),
                "type": base.get("default_type", "classic"),
                "recipe": base.get("recipe") or {},
                "ground": base["variants"]["dark"]["colors"]["G900"],
                "light": base["variants"]["dark"]["colors"]["W300"],
                "metal": base["variants"]["dark"]["colors"]["IN500"],
                "shades": [],
            }
        d = t["variants"]["dark"]["colors"]
        data["colors"][c]["shades"].append(
            {"key": k, "name": name, "core": t["core"].lower(), "ramp": [d[f"CORE_{s}"] for s in STEPS]}
        )
    html = (REPO / "build" / "templates" / "site.html").read_text(encoding="utf-8")
    for k, v in (
        ("data", json.dumps(data, separators=(",", ":"))),
        ("repo", REPO_URL),
        ("version", VERSION),
        ("scene_count", str(len(scenes.SCENES))),
    ):
        html = html.replace("{{" + k + "}}", v)
    (DOCS / "index.html").write_text(html, encoding="utf-8", newline="\n")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--skip-render", action="store_true")
    a = ap.parse_args()
    SITE.mkdir(parents=True, exist_ok=True)
    (SITE / "tokens").mkdir(exist_ok=True)
    styles()
    fonts()
    shutil.copy(ROOT / "ui" / "ui.css", SITE / "ui.css")
    shutil.copy(REPO / "build" / "templates" / "engine.js", SITE / "engine.js")
    for c in ORDER:
        t = load_theme(c)
        css = tokens_css(c, t.get("default_type", "classic"), t.get("default_variant", "dark"))
        (SITE / "tokens" / f"{c}.css").write_text(css, encoding="utf-8", newline="\n")
    (SITE / "icon.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><circle cx="12" cy="3.5" r="2" fill="none" '
        'stroke="#1c1c1e" stroke-width="1.4"/><path d="M7 9l2-3h6l2 3z" fill="#1c1c1e"/><rect x="7.5" y="9" width="9" '
        'height="9" rx="1" fill="#f4b740"/><path d="M8 18h8l-1.5 3h-5z" fill="#1c1c1e"/></svg>\n',
        encoding="utf-8",
        newline="\n",
    )
    if not a.skip_render:
        images()
    scene_data()
    grain()
    page()
    print(f"wrote {DOCS / 'index.html'} and {SITE}")


if __name__ == "__main__":
    main()
