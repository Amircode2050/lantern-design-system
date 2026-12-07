"""export: hand a colour theme to a codebase or a web page.

    python export.py blue out/blue                    tokens.css, fonts.css, tailwind.theme.js, ui.css, ui.js, icons.svg, demo.html
    python export.py purple out/p --type editorial    choose the type set
    python export.py blue out/b --default light       light on :root, dark under [data-theme="dark"]

tokens.css uses the same variable names for every colour, so switching colour is swapping one file,
and switching variant is setting data-theme="dark" or "light" on <html>. tokens.json holds the same tokens in the
Design Tokens format (DTCG 2025.10), for Figma plugins, Style Dictionary and other tools.
"""

import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import ROOT, SYS, colors, contrast, font_css, hexmix, load_theme, stack_families
from new_theme import NAMES


def _px(n):
    return "0" if n == 0 else f"{n}px"


def _alpha(hex6, a):
    """#rrggbb at opacity a as #rrggbbaa."""
    return f"{hex6}{round(a * 255):02x}"


def shadows(c, light):
    """--shadow-1 to 4: the elevation recipe in the theme's ink; on dark grounds each also gets a faint top edge in
    the text colour, since a shadow alone barely shows there."""
    e = SYS["elevation"]
    out = []
    for level in e["layers"]["light" if light else "dark"]:
        parts = [
            f"{_px(x)} {_px(y)} {_px(b)}{' ' + _px(sp) if sp else ''} {_alpha(c['INK'], a)}" for x, y, b, sp, a in level
        ]
        if not light:
            parts.insert(0, f"inset 0 1px 0 {_alpha(c['T1'], e['highlight'])}")
        out.append(", ".join(parts))
    return out


def shared_tokens(type_set=None):
    """The :root variables that are the same in every colour and variant (fonts only when a type set is given)."""
    out = []
    if type_set:
        d = SYS["type_sets"][type_set]
        out += [f"--font-{r}: {SYS['fonts'][d[r]]['stack']};" for r in ("display", "sans", "mono")]
        out.append(f"--subtitle-style: {d['subtitle_style']};")
    for name, s in SYS["type_scale"].items():
        out += [f"--fs-{name}: {s['size']}px;", f"--lh-{name}: {s['line']}px;"]
    out += [f"--space-{i + 1}: {v}px;" for i, v in enumerate(SYS["spacing"])]
    out += [f"--radius-{i + 1}: {v}px;" for i, v in enumerate(SYS["radius"])]
    m = SYS["motion"]
    out += [f"--duration-{k}: {v['ms']}ms;" for k, v in m["duration"].items()]
    out += [f"--ease-{k}: cubic-bezier({', '.join(str(x) for x in v['curve'])});" for k, v in m["easing"].items()]
    out += [f"--layer-{k}: {v};" for k, v in SYS["layers"].items()]
    out += [f"--bp-{k}: {v}px;" for k, v in SYS["breakpoints"].items()]
    out.append(f"--opacity-disabled: {SYS['opacity']['disabled']};")
    return out


def reduced_motion_css():
    """With reduced motion every duration becomes a millisecond: nothing moves, but transition events still fire."""
    ms = SYS["motion"]["reduced"]
    return (
        "@media (prefers-reduced-motion: reduce) {\n  :root { "
        + " ".join(f"--duration-{k}: {ms}ms;" for k in SYS["motion"]["duration"])
        + " }\n}\n"
    )


def variant_css(c, light):
    surface = c["G600"] if light else c["G900"]
    fill, on_fill = c["CORE_FILL"], c["ON_CORE"]
    if contrast(fill, surface) < 3:  # a core too close to the page (ivory on white): buttons fall back to ink
        fill, on_fill = c["T1"], surface
    raw = [f"--{NAMES[k]}: {c[k]};" for k in NAMES if k in c] + [
        f"--ok: {c['OK']};",
        f"--warn: {c['WARN']};",
        f"--err: {c['ERR']};",
    ]
    on_accent = max((c["INK"], "#ffffff"), key=lambda x: contrast(x, c["W300"]))
    sem = {
        "bg": c["G700"] if light else c["G950"],
        "surface": surface,
        "surface-2": c["G800"],
        "border": c["L300"] if light else c["V500"],
        "text": c["T1"],
        "text-2": c["T2"],
        "text-3": c["T3"],
        "primary": fill,
        "on-primary": on_fill,
        "primary-hover": hexmix(fill, c["INK"] if light or on_fill == "#ffffff" else "#ffffff", 0.14),
        "accent-fg": c["W300"],
        "on-accent": on_accent,
        "link": c["L100"],
        "info": c["L100"],
        "support": c["B200"],
        "ring": c["L200"],
        "surface-overlay": c["G600"] if light else c["G800"],
        "scrim": _alpha(c["INK"] if light else c["VIGN"], SYS["opacity"]["scrim"]["light" if light else "dark"]),
        "state-hover": _alpha(c["T1"], SYS["opacity"]["hover"]),
        "state-press": _alpha(c["T1"], SYS["opacity"]["press"]),
    }
    sem.update({f"shadow-{i + 1}": v for i, v in enumerate(shadows(c, light))})
    return "\n  ".join(raw + [f"--{k}: {v};" for k, v in sem.items()])


def tokens_css(color, type_set, default):
    tok = load_theme(color)
    other = "light" if default == "dark" else "dark"
    return (
        f'/* {tok["name"]} theme, core {tok["core"]}. Variant: set data-theme="dark" or "light" on <html>. */\n'
        f":root {{\n  "
        + "\n  ".join(shared_tokens(type_set))
        + "\n}\n"
        + reduced_motion_css()
        + f':root, [data-theme="{default}"] {{\n  color-scheme: {default};\n  {variant_css(tok["variants"][default]["colors"], default == "light")}\n}}\n'
        f'[data-theme="{other}"] {{\n  color-scheme: {other};\n  {variant_css(tok["variants"][other]["colors"], other == "light")}\n}}\n'
    )


def tailwind_js():
    cols = ",\n      ".join(
        f"'{v}': 'var(--{v})'"
        for v in list(NAMES.values())
        + [
            "ok",
            "warn",
            "err",
            "bg",
            "surface",
            "surface-2",
            "border",
            "text",
            "text-2",
            "text-3",
            "primary",
            "on-primary",
            "accent-fg",
            "on-accent",
            "link",
            "surface-overlay",
            "scrim",
            "state-hover",
            "state-press",
        ]
    )
    size = ",\n      ".join(f"'{n}': ['var(--fs-{n})', 'var(--lh-{n})']" for n in SYS["type_scale"])
    return (
        "// Tailwind theme extension. Load tokens.css first; every value is a CSS variable, so themes and variants swap at runtime.\n"
        "module.exports = {\n  theme: { extend: {\n    colors: {\n      " + cols + "\n    },\n"
        "    fontFamily: { display: 'var(--font-display)', sans: 'var(--font-sans)', mono: 'var(--font-mono)' },\n"
        "    fontSize: {\n      " + size + "\n    },\n"
        "    spacing: { "
        + ", ".join(f"'ds-{i + 1}': 'var(--space-{i + 1})'" for i in range(len(SYS["spacing"])))
        + " },\n"
        "    borderRadius: { "
        + ", ".join(f"'ds-{i + 1}': 'var(--radius-{i + 1})'" for i in range(len(SYS["radius"])))
        + " },\n"
        "    boxShadow: { "
        + ", ".join(f"'ds-{i + 1}': 'var(--shadow-{i + 1})'" for i in range(len(SYS["elevation"]["use"])))
        + " },\n"
        "    transitionDuration: { "
        + ", ".join(f"'ds-{k}': 'var(--duration-{k})'" for k in SYS["motion"]["duration"])
        + " },\n"
        "    transitionTimingFunction: { "
        + ", ".join(f"'ds-{k}': 'var(--ease-{k})'" for k in SYS["motion"]["easing"])
        + " },\n"
        "    zIndex: { " + ", ".join(f"'ds-{k}': 'var(--layer-{k})'" for k in SYS["layers"]) + " },\n"
        "    opacity: { 'ds-disabled': 'var(--opacity-disabled)' },\n"
        "    screens: { " + ", ".join(f"'ds-{k}': '{v}px'" for k, v in SYS["breakpoints"].items()) + " },\n"
        "  } },\n};\n"
    )


def _color(hex8):
    """A #rrggbb or #rrggbbaa value as a DTCG colour."""
    rgb = [round(int(hex8[i : i + 2], 16) / 255, 4) for i in (1, 3, 5)]
    out = {"colorSpace": "srgb", "components": rgb, "hex": hex8[:7]}
    if len(hex8) == 9:
        out["alpha"] = round(int(hex8[7:9], 16) / 255, 4)
    return out


def _dim(n, unit="px"):
    return {"value": n, "unit": unit}


def tokens_json(color, type_set, default):
    """Every token of tokens.css in the Design Tokens format (DTCG 2025.10): colours and shadows per variant, the
    rest shared. Font sizes and spacing are in px, as in the CSS."""
    tok = load_theme(color)
    d = SYS["type_sets"][type_set]
    m, e = SYS["motion"], SYS["elevation"]

    def variant(v):
        c = tok["variants"][v]["colors"]
        light = v == "light"
        vals = dict(re.findall(r"--([a-z0-9-]+): (#[0-9a-f]{6,8});", variant_css(c, light)))
        out = {k: {"$type": "color", "$value": _color(x)} for k, x in vals.items()}
        for i, level in enumerate(e["layers"][v]):
            layers = [{"color": _color(_alpha(c["INK"], a)), "offsetX": _dim(x), "offsetY": _dim(y), "blur": _dim(b),
                       "spread": _dim(sp)} for x, y, b, sp, a in level]  # fmt: skip
            if not light:
                layers.insert(0, {"color": _color(_alpha(c["T1"], e["highlight"])), "offsetX": _dim(0),
                                  "offsetY": _dim(1), "blur": _dim(0), "spread": _dim(0), "inset": True})  # fmt: skip
            out[f"shadow-{i + 1}"] = {"$type": "shadow", "$value": layers, "$description": e["use"][i]}
        return out

    return {
        "$description": f"Lantern {tok['name']}, core {tok['core']}, {d['label']} type set. Default variant: {default}.",
        "font": {
            r: {"$type": "fontFamily", "$value": [f.strip().strip("'") for f in SYS["fonts"][d[r]]["stack"].split(",")]}
            for r in ("display", "sans", "mono")
        },
        "font-size": {
            n: {"$type": "dimension", "$value": _dim(x["size"]), "$description": x["use"]}
            for n, x in SYS["type_scale"].items()
        },
        "line-height": {n: {"$type": "dimension", "$value": _dim(x["line"])} for n, x in SYS["type_scale"].items()},
        "space": {str(i + 1): {"$type": "dimension", "$value": _dim(v)} for i, v in enumerate(SYS["spacing"])},
        "radius": {str(i + 1): {"$type": "dimension", "$value": _dim(v)} for i, v in enumerate(SYS["radius"])},
        "duration": {
            k: {"$type": "duration", "$value": {"value": v["ms"], "unit": "ms"}, "$description": v["use"]}
            for k, v in m["duration"].items()
        },
        "ease": {
            k: {"$type": "cubicBezier", "$value": v["curve"], "$description": v["use"]} for k, v in m["easing"].items()
        },
        "layer": {k: {"$type": "number", "$value": v} for k, v in SYS["layers"].items()},
        "breakpoint": {k: {"$type": "dimension", "$value": _dim(v)} for k, v in SYS["breakpoints"].items()},
        "opacity": {"disabled": {"$type": "number", "$value": SYS["opacity"]["disabled"]}},
        "dark": variant("dark"),
        "light": variant("light"),
    }


def ui_components():
    """The interface kit's reference (ui/components.html): name, classes, rule (HTML) and example markup of each."""
    src = (ROOT / "ui" / "components.html").read_text(encoding="utf-8")
    pat = r'<article data-name="([^"]+)" data-classes="([^"]+)">\s*<p>(.*?)</p>\s*<template>\n(.*?)\s*</template>\s*</article>'
    return [
        {"name": n, "classes": c, "rule": " ".join(r.split()), "html": h} for n, c, r, h in re.findall(pat, src, re.S)
    ]


def ui_components_md():
    """The reference as Markdown, for references/themes.md: each component's classes, rule and markup."""
    md = lambda s: re.sub(r"</?code>", "`", s).replace("&lt;", "<").replace("&gt;", ">")  # noqa: E731
    return "\n\n".join(
        f"### {c['name']}\n{', '.join(f'`{x}`' for x in c['classes'].split(', '))}. {md(c['rule'])}\n\n```html\n{c['html']}\n```"
        for c in ui_components()
    )


def icon_names():
    """The icons in ui/icons.svg, in order, and which of them point a way (mirrored right to left)."""
    return re.findall(
        r'<symbol id="i-([a-z-]+)"( data-mirror)?', (ROOT / "ui" / "icons.svg").read_text(encoding="utf-8")
    )


def icon_sprite():
    """ui/icons.svg to paste into a page, so <use href="#i-name"> works even from a file opened on disk."""
    svg = re.sub(r"<!--.*?-->\s*", "", (ROOT / "ui" / "icons.svg").read_text(encoding="utf-8"), flags=re.S)
    return svg.replace(
        "<svg ", '<svg aria-hidden="true" style="position:absolute;width:0;height:0;overflow:hidden" ', 1
    ).strip()


def icon_grid():
    """Every icon with its name, for the demo page."""
    cells = "".join(
        f'<button class="btn icon-cell" type="button" data-icon="{n}"><svg class="icon{" icon-dir" if m else ""}" aria-hidden="true">'
        f'<use href="#i-{n}"/></svg><span>{n}</span></button>'
        for n, m in icon_names()
    )
    return (
        "<style>.icon-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(104px, 1fr)); gap: 8px; }"
        " .icon-cell { flex-direction: column; min-height: 84px; padding: 12px 4px; font: 400 12px/1.2 var(--font-mono); color: var(--text-2); }"
        " .icon-cell .icon { width: 24px; height: 24px; color: var(--text); }</style>"
        f'<div class="icon-grid">{cells}</div>'
    )


def export(color, out, type_set=None, default="dark"):
    tok = load_theme(color)
    type_set = type_set or tok.get("default_type") or SYS["default_type_set"]
    d = SYS["type_sets"][type_set]
    os.makedirs(out, exist_ok=True)

    def w(name, s):
        Path(out, name).write_text(s, encoding="utf-8", newline="\n")

    w("tokens.css", tokens_css(color, type_set, default))
    w("tokens.json", json.dumps(tokens_json(color, type_set, default), indent=1, ensure_ascii=False) + "\n")
    fams = [f for r in ("display", "sans", "mono") for f in stack_families(SYS["fonts"][d[r]]["stack"])]
    w("fonts.css", font_css(list(dict.fromkeys(fams))))  # the set's fonts and their fallbacks for other scripts
    w("tailwind.theme.js", tailwind_js())
    for f in ("ui.css", "ui.js", "icons.svg"):
        shutil.copy(ROOT / "ui" / f, os.path.join(out, f))
    w(
        "demo.html",
        (ROOT / "ui" / "demo.html")
        .read_text(encoding="utf-8")
        .replace("{NAME}", tok["name"])
        .replace("{DEFAULT}", default)
        .replace("{TYPE}", d["label"])
        .replace("{ICONS}", icon_sprite())
        .replace("{ICON_GRID}", icon_grid()),
    )
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(
        description="Export a colour theme as CSS variables, fonts, a Tailwind theme and a UI demo."
    )
    ap.add_argument("color", choices=colors())
    ap.add_argument("out")
    ap.add_argument("--type", default=None, choices=list(SYS["type_sets"]))
    ap.add_argument("--default", default="dark", choices=["dark", "light"])
    a = ap.parse_args()
    print(export(a.color, a.out, a.type, a.default))
