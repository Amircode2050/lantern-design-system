"""Build the playground: a static page for GitHub Pages (Settings, Pages, deploy from the docs/ folder).

    python build/site.py                 render the README's library thumbnails and write the page
    python build/site.py --skip-render   rewrite the page, styles, tokens and live scene data only

Writes docs/index.html, system.html and library.html, and docs/site/ (styles, fonts, per-colour tokens, the Tailwind theme, scene templates and each
language's scene words). The page draws every scene live in any colour, shade, custom colour, type set and language;
it needs no build step or server code and links to release downloads for the skill zips and slide templates.
"""

import argparse
import hashlib
from html import escape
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
from export import (  # noqa: E402
    ui_components,
    icon_grid,
    icon_sprite,
    reduced_motion_css,
    shared_tokens,
    tailwind_js,
    tokens_css,
    tokens_json,
    variant_css,
)
import new_theme  # noqa: E402
from kit import _ADV, FONT_MANIFEST, ROOT, SYS, F, T, grain_amp, grain_field, load_theme, render, set_theme  # noqa: E402
from kit import wrap as kit_wrap  # noqa: E402
from new_theme import NAMES, STEPS  # noqa: E402
from readme import BEST_FOR, ORDER  # noqa: E402

OWNER = "Amircode2050"
REPO_URL = f"https://github.com/{OWNER}/lantern-design-system"
DOCS, SITE = REPO / "docs", REPO / "docs" / "site"
PAGES = (
    ("play", "index.html", "Lantern playground"),
    ("system", "system.html", "Lantern design system"),
    ("library", "library.html", "Lantern scene library"),
)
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
    """lantern.css: the shared tokens once, each type set, then every colour and variant as attribute blocks."""
    out = [":root {", *("  " + x for x in shared_tokens()), "}", reduced_motion_css().rstrip()]
    for key, d in SYS["type_sets"].items():
        fonts = " ".join(f"--font-{r}: {SYS['fonts'][d[r]]['stack']};" for r in ("display", "sans", "mono"))
        out.append(f'[data-type="{key}"] {{ {fonts} --subtitle-style: {d["subtitle_style"]}; }}')
    for c, k, _, tok in themes():
        for v in ("dark", "light"):
            body = variant_css(tok["variants"][v]["colors"], v == "light")
            out.append(f'[data-color="{c}"][data-shade="{k}"][data-theme="{v}"] {{\n  color-scheme: {v};\n  {body}\n}}')
    (SITE / "lantern.css").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")


def fonts():
    """The Latin files of every family, and Vazirmatn's Arabic for the Persian scenes (each with its unicode range)."""
    out = SITE / "fonts"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    rules = []
    for f in FONT_MANIFEST["files"]:
        if f["subset"] != "latin" and not (f["family"] == "Vazirmatn" and f["subset"] == "arabic"):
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
    return [(c, slug(n), n, t) for c in ORDER for n, t in new_theme.shade_themes(c)]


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
    """docs/site/scenes/<scene>.json: the scene's clean art (no words) as an SVG template per variant, with each colour
    a numbered slot, the fonts as type-set placeholders, the alt text as @A@, and the slot values for every colour and
    shade. The page lays the words over it with the same layout as kit.title_block() and callout() (engine.js words()).
    A scene whose drawing itself carries words (a chart's labels) also gets its art per language under "art"."""
    out = SITE / "scenes"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    all_t = themes()
    stacks = {
        SYS["fonts"][SYS["type_sets"][SYS["default_type_set"]][r]]["stack"]: r[0].upper()
        for r in ("display", "sans", "mono")
    }

    def runs(s, v, lang=None):
        out = []
        for c, _, _, t in all_t:
            use(c, t, v)
            F.use(SYS["default_type_set"])
            out.append(scenes.build(s, 3.0, annotate=False, lang=lang))
        assert len({HEX.sub("#", r) for r in out}) == 1, f"{s} {v}: the drawing changes with the colour, not its hex"
        assert "@" not in out[0], f"{s}: '@' marks the template slots, so a scene may not contain it"
        F.use("modern")  # its subtitles are upright, the default's italic: the difference marks the subtitle slots
        upright = [m.group(1) for m in ITALIC.finditer(scenes.build(s, 3.0, annotate=False, lang=lang))]
        return out, upright

    def template(rs, upright, index):
        it = iter(zip(*[[h.lower() for h in HEX.findall(r)] for r in rs]))
        tpl = HEX.sub(lambda m: "@" + str(index[next(it)]) + "@", rs[0])
        tpl = FONT.sub(lambda m: f'font-family="@{stacks[m.group(1)]}@"', tpl)
        up = iter(upright)
        tpl = ITALIC.sub(lambda m: 'font-style="@I@"' if next(up) != m.group(1) else m.group(0), tpl)
        tpl = re.sub(r'(id="|url\(#|href="#)', r"\1@P@", tpl)
        tpl, n = re.subn(r"<title>.*?</title>", "<title>@A@</title>", tpl, count=1)
        assert n == 1, "every scene has alt text"
        return tpl

    no_title = lambda svg: re.sub(r"<title>.*?</title>", "", svg)  # noqa: E731
    for s in scenes.SCENES:
        doc = {"tpl": {}, "pal": {}, "mix": {}}
        for v in ("dark", "light"):
            rs, upright = runs(s, v)
            slots, index = [], {}
            for col in zip(*[[h.lower() for h in HEX.findall(r)] for r in rs]):
                index.setdefault(col, len(index))
                if index[col] == len(slots):
                    slots.append(col)
            doc["tpl"][v] = template(rs, upright, index)
            doc["pal"][v] = {f"{c}/{k}": "".join(sl[i][1:] for sl in slots) for i, (c, k, *_) in enumerate(all_t)}
            doc["mix"][v] = recipes(slots, all_t, v)
            for lang in scenes.languages():
                use(all_t[0][0], all_t[0][3], v)
                F.use(SYS["default_type_set"])
                if no_title(scenes.build(s, 3.0, annotate=False, lang=lang)) == no_title(rs[0]):
                    continue
                lr, lu = runs(s, v, lang)
                cols = set(zip(*[[h.lower() for h in HEX.findall(r)] for r in lr]))
                assert cols <= set(index), f"{s} {lang}: the translated drawing uses colours the English one does not"
                doc.setdefault("art", {}).setdefault(lang, {})[v] = template(lr, lu, index)
        (out / f"{s}.json").write_text(json.dumps(doc, separators=(",", ":")), encoding="utf-8", newline="\n")
        print(s, flush=True)
    set_theme("dark", SYS["default_color"])


def layout():
    """Where each scene's words go, recorded from a real build: the label slots and the anchors their leaders reach
    (after the scene's enlargement), and the box social cards crop the drawing to."""
    out, seen = {}, []
    plain = scenes.callout
    scenes.callout = lambda x, y, title, lines, anchor, side="left", tag=None: seen.append([x, y, *anchor]) or ""
    try:
        for s in scenes.SCENES:
            seen.clear()
            scenes.build(s, 3.0)
            sc = scenes.SCENES[s]
            zt = scenes.zoomer(sc["zoom"])
            out[s] = {"at": [list(a) for a in seen], "focus": [*zt(sc["focus"][:2]), *zt(sc["focus"][2:])]}
    finally:
        scenes.callout = plain
    return out


def words():
    """docs/site/words/<lang>.json: every scene's words in that language, the labels wrapped as build() wraps them."""
    out = SITE / "words"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    langs = ["en", *scenes.languages()]
    for lang in langs:
        doc = {}
        for s in scenes.SCENES:
            w = scenes.scene_words(s, lang)
            doc[s] = {
                "title": list(w["title"]),
                "answer": w["answer"],
                "labels": [[t, kit_wrap(txt, 30 if x < 960 else 34)] for (x, _), _, t, txt in w["labels"]],
                "credit": w["credit"],
                "alt": w["alt"],
            }
        (out / f"{lang}.json").write_text(
            json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n"
        )
    return langs


def grain():
    """One tile of the static grain the renderer lays over every frame; the page blends it over the live scenes."""
    from PIL import Image

    n = grain_field(512, 512, grain_amp(1920))[..., 0]
    Image.fromarray((n * 255).round().astype("uint8"), "L").save(SITE / "grain.png", optimize=True)


def voice():
    """The slot limits and the words to avoid, read from the voice guide so the page and the skills say the same."""
    md = (REPO / "build" / "templates" / "voice.md").read_text(encoding="utf-8")

    def table(head):
        part = md.split(head, 1)[1].split("\n## ", 1)[0]
        rows = [r.strip().strip("|").split("|") for r in part.splitlines() if r.startswith("|")]
        return [[c.strip() for c in r] for r in rows[2:]]

    return {"limits": table("## Patterns and limits"), "avoid": table("## Words to avoid")}


def ui_demo():
    """The interface kit's own demo page (src/ui/demo.html) without its header, so the page shows what export.py ships."""
    html = (ROOT / "ui" / "demo.html").read_text(encoding="utf-8")
    body = re.search(r"<main[^>]*>(.*)</main>", html, re.S).group(1)
    return re.sub(r"\s*<header.*?</header>", "", body, count=1, flags=re.S).strip().replace("{ICON_GRID}", icon_grid())


def ui_docs():
    """The interface kit's reference (src/ui/components.html) for the design system page: each component live, with
    its rule and its markup to copy."""
    out = []
    for i, c in enumerate(ui_components()):
        slug = re.sub(r"[^a-z]+", "-", c["name"].lower()).strip("-")
        classes = ", ".join(f"<code>{x}</code>" for x in c["classes"].split(", "))
        out.append(
            f'<article class="doc" id="c-{slug}"><div class="doc-text"><h3 class="t-label-title">{c["name"]}</h3>'
            f'<p class="doc-classes">{classes}</p><p class="t-body">{c["rule"]}</p>'
            f'<details><summary>Show the HTML</summary><pre id="c-html-{i}">{escape(c["html"])}</pre></details>'
            f'<button class="btn btn-ghost size-sm" type="button" data-copy="c-html-{i}">Copy HTML</button></div>'
            f'<div class="doc-ex">{c["html"]}</div></article>'
        )
    return "\n".join(out)


# the effects a social card's ground needs (kit.std_defs and background); its colours come from the theme's CSS
CARD_FX = (
    "VIGN_MAX",
    "LIT",
    "GLOW",
    "COOL",
    "HALO",
    "HALO_OP",
    "METALV",
    "METALH",
    "WARMWIN",
    "STAR",
    "STAR_OP",
    "TWINKLE",
)


def page(langs):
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
        "scenes": {n: SHORT.get(n, n.replace("_", " ").capitalize()) for n in scenes.SCENES},
        "layout": layout(),
        "langs": [[k, "English" if k == "en" else scenes._translation(k)["language"]] for k in langs],
        "adv": {**_ADV, "Vazirmatn": SYS["fonts"]["Vazirmatn"]["adv"]},
        "scale": SYS["type_scale"],
        "spacing": SYS["spacing"],
        "shared": shared_tokens(),
        "reduced": reduced_motion_css(),
        "S": {"elevation": SYS["elevation"], "opacity": SYS["opacity"]},
        "motion": SYS["motion"],
        "layers": SYS["layers"],
        "breakpoints": SYS["breakpoints"],
        "radius": SYS["radius"],
        "voice": voice(),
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
        fill = {v: [t["variants"][v]["colors"][x] for x in ("CORE_FILL", "ON_CORE")] for v in ("dark", "light")}
        data["colors"][c]["shades"].append(
            {
                "key": k,
                "name": name,
                "core": t["core"].lower(),
                "ramp": [d[f"CORE_{s}"] for s in STEPS],
                "fill": fill,
                "fx": {v: {x: t["variants"][v]["fx"][x] for x in CARD_FX} for v in ("dark", "light")},
            }  # fmt: skip
        )
    html = (REPO / "build" / "templates" / "site.html").read_text(encoding="utf-8")
    payload = json.dumps(data, separators=(",", ":"))
    # one short hash of everything the page loads, added to its addresses, so a browser never mixes old and new files
    h = hashlib.sha1(payload.encode())
    for f in sorted(SITE.rglob("*")):
        if f.is_file() and f.suffix in (".css", ".js", ".json"):
            h.update(f.read_bytes())
    for k, v in (
        ("v", h.hexdigest()[:10]),
        ("data", payload),
        ("repo", REPO_URL),
        ("icons", icon_sprite()),
        ("version", VERSION),
        ("scene_count", str(len(scenes.SCENES))),
        ("ui_demo", ui_demo()),
        ("ui_docs", ui_docs()),
    ):
        html = html.replace("{{" + k + "}}", v)
    # one template, three pages: each shows its own sections (data-on) and shares the script and the view on screen
    for page, file, title in PAGES:
        out = html.replace("{{page}}", page).replace("<title>Lantern playground</title>", f"<title>{title}</title>")
        (DOCS / file).write_text(out, encoding="utf-8", newline="\n")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--skip-render", action="store_true")
    a = ap.parse_args()
    SITE.mkdir(parents=True, exist_ok=True)
    (SITE / "tokens").mkdir(exist_ok=True)
    styles()
    fonts()
    for f in ("ui.css", "ui.js", "icons.svg"):
        shutil.copy(ROOT / "ui" / f, SITE / f)
    shutil.copy(REPO / "build" / "templates" / "engine.js", SITE / "engine.js")
    for c in ORDER:
        t = load_theme(c)
        css = tokens_css(c, t.get("default_type", "classic"), t.get("default_variant", "dark"))
        (SITE / "tokens" / f"{c}.css").write_text(css, encoding="utf-8", newline="\n")
        dtcg = tokens_json(c, t.get("default_type", "classic"), t.get("default_variant", "dark"))
        (SITE / "tokens" / f"{c}.json").write_text(
            json.dumps(dtcg, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"
        )
    (SITE / "icon.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><circle cx="12" cy="3.5" r="2" fill="none" '
        'stroke="#1c1c1e" stroke-width="1.4"/><path d="M7 9l2-3h6l2 3z" fill="#1c1c1e"/><rect x="7.5" y="9" width="9" '
        'height="9" rx="1" fill="#f4b740"/><path d="M8 18h8l-1.5 3h-5z" fill="#1c1c1e"/></svg>\n',
        encoding="utf-8",
        newline="\n",
    )
    if not a.skip_render:
        images()
    (SITE / "tailwind.theme.js").write_text(tailwind_js(), encoding="utf-8", newline="\n")
    scene_data()
    langs = words()
    grain()
    page(langs)
    print(f"wrote the three pages in {DOCS} and {SITE}")


if __name__ == "__main__":
    main()
