"""Check that the playground draws what the Python tools draw. Needs Node; exit code 1 if anything differs.

    python build/engine_check.py

- theme maths: docs/site/engine.js build() and variantCss() against new_theme.build() and export.variant_css(), for
  every colour's recipe around its own core and four other cores
- social cards: social.card() against engine.js card() in each scene, language and format, byte for byte
- word wrapping: textwrap.wrap() against engine.js wrap(), on every label and on made-up edge cases
- whole scenes: a scene template from docs/site/scenes, filled with a colour's slots and a type set's fonts, with the
  words layer engine.js lays over it (words from docs/site/words, positions from the page's data), against
  scenes.build(), byte for byte, for every scene in every language, across colours, variants and type sets
"""

import importlib.util
import json
import random
import shutil
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src" / "scripts"))
sys.path.insert(0, str(REPO / "build"))
import new_theme  # noqa: E402
import scenes  # noqa: E402
import social  # noqa: E402
from export import variant_css  # noqa: E402
from kit import SYS, F, colors, load_theme, set_canvas  # noqa: E402

_spec = importlib.util.spec_from_file_location("lantern_site", REPO / "build" / "site.py")  # not the stdlib site
_site = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_site)
themes, use = _site.themes, _site.use

FORMATS = ["square", "portrait", "story"]
# colour/shade, variant, type set; each scene is checked in each language with one of these, in turn
LOOKS = [("blue", 0, "dark", "classic"), ("white", 0, "light", "garamond"), ("red", 1, "dark", "swiss"),
         ("gold", 0, "light", "technical"), ("teal", 0, "dark", "modern"), ("purple", 0, "light", "editorial"),
         ("orange", 0, "dark", "geometric")]  # fmt: skip

JS = r"""
const fs = require("fs"), [, , engine, fixture, docs] = process.argv;
const E = require(engine), D = JSON.parse(fs.readFileSync(fixture, "utf8"));
const html = fs.readFileSync(docs + "/index.html", "utf8");
const DATA = JSON.parse(html.match(/const DATA = (\{.*\});\n/)[1]);
let bad = 0, n = 0;
const say = (...a) => { if (bad++ < 12) console.log(...a); };
for (const k of D.themes) {
  const t = E.build(D.ref, k.core, k.recipe);
  for (const v of ["dark", "light"]) {
    for (const part of ["colors", "fx"]) for (const [key, val] of Object.entries(k[part][v])) {
      n++; if (JSON.stringify(t.variants[v][part][key]).toLowerCase() !== JSON.stringify(val).toLowerCase()) say(part, k.c, k.core, v, key);
    }
    const css = E.variantCss(t.variants[v].colors, v === "light", D.names, D.S);
    for (const m of k.css[v].matchAll(/--([a-z0-9-]+): ([^;]+);/g)) { n++; if (css[m[1]] !== m[2]) say("css", k.c, k.core, v, m[1], css[m[1]], m[2]); }
    n++; if (Object.keys(css).length !== [...k.css[v].matchAll(/--([a-z0-9-]+): /g)].length) say("css count", k.c, v);
  }
}
const words = {}, docsOf = {};
for (const s of D.scenes) {
  const want = s.svg, doc = docsOf[s.scene] ||= JSON.parse(fs.readFileSync(`${docs}/site/scenes/${s.scene}.json`, "utf8"));
  const w = (words[s.lang] ||= JSON.parse(fs.readFileSync(`${docs}/site/words/${s.lang}.json`, "utf8")))[s.scene];
  const p = doc.pal[s.variant][s.key], pal = [];
  for (let i = 0; i < p.length; i += 6) pal.push("#" + p.slice(i, i + 6));
  const ty = DATA.types.find((x) => x[0] === s.type), TY = { D: ty[2], S: ty[3], M: ty[4], I: ty[5] };
  const layer = E.words(w, DATA.layout[s.scene].at, s.colors, TY, DATA.adv, s.variant === "light");
  const got = E.scene(((doc.art && doc.art[s.lang]) || doc.tpl)[s.variant], pal, TY, "", w.alt, layer).replace(/<g class="part">(.*?)<\/g>/g, "$1");  // the page groups each label to light it on hover
  n++;
  const card = E.card(E.scene(((doc.art && doc.art[s.lang]) || doc.tpl)[s.variant], pal, TY, "", w.alt), w, s.fmt, DATA.layout[s.scene].focus, s.T, TY, DATA.adv);
  if (card !== s.card) {
    let i = 0; while (card[i] === s.card[i]) i++;
    say("card", s.scene, s.lang, s.fmt, s.key, s.variant, "at", i, "got", card.slice(i - 80, i + 80), "want", s.card.slice(i - 80, i + 80));
  }
  n++;
  if (got !== want) {
    let i = 0; while (got[i] === want[i]) i++;
    say("scene", s.scene, s.lang, s.key, s.variant, s.type, "at", i, "\n  got ", got.slice(i - 60, i + 60), "\n  want", want.slice(i - 60, i + 60));
  }
}
for (const [text, width, want] of D.wraps) {
  n++;
  const got = E.wrap(text, width);
  if (JSON.stringify(got) !== JSON.stringify(want)) say("wrap", JSON.stringify(text), width, "got", JSON.stringify(got), "want", JSON.stringify(want));
}
console.log(`${n} comparisons, ${bad} differ`);
process.exit(bad ? 1 : 0);
"""


def fixture():
    out = {"ref": {"core": new_theme.REF["core"], "variants": new_theme.REF["variants"]}, "names": new_theme.NAMES,
           "S": {"elevation": SYS["elevation"], "opacity": SYS["opacity"]}}  # fmt: skip
    out["themes"] = []
    for c in colors():
        t = load_theme(c)
        r = dict(
            harmony="warm", accent=None, ground_chroma=1.0, deep=1.0, type=None, default_variant="dark", label=None
        )
        r.update({k: v for k, v in (t.get("recipe") or {}).items() if v is not None})
        for core in [t["core"], "#e4002b", "#3a7d44", "#ffd400", "#777777"]:
            b = new_theme.build(c, core, r["harmony"], r["accent"], r["ground_chroma"], r["deep"], r["type"],
                                r["default_variant"], t.get("shades"), r["label"])  # fmt: skip
            out["themes"].append({
                "c": c, "core": core, "recipe": t.get("recipe") or {},
                "colors": {v: b["variants"][v]["colors"] for v in ("dark", "light")},
                "fx": {v: b["variants"][v]["fx"] for v in ("dark", "light")},
                "css": {v: variant_css(b["variants"][v]["colors"], v == "light") for v in ("dark", "light")},
            })  # fmt: skip
    shades = {}
    for c, k, _, t in themes():
        shades.setdefault(c, []).append((k, t))
    out["scenes"] = []
    langs = ["en", *scenes.languages()]
    for i, s in enumerate(scenes.SCENES):
        for j, lang in enumerate(langs):
            c, sh, v, ty = LOOKS[(i + j) % len(LOOKS)]
            k, t = shades[c][min(sh, len(shades[c]) - 1)]
            use(c, t, v)
            F.use(ty)
            cols = {x: getattr(sys.modules["kit"].T, x) for x in ("T1", "T2", "T3", "W100", "W300", "VIGN", "G600")}
            svg = scenes.build(s, 3.0, lang=None if lang == "en" else lang)
            fmt = FORMATS[(i + 2 * j) % 3]
            card = social.card(s, fmt, 3.0, lang=None if lang == "en" else lang)  # the still social.py makes
            set_canvas()
            T = {**t["variants"][v]["colors"], **t["variants"][v]["fx"], "light": v == "light"}
            out["scenes"].append({"scene": s, "lang": lang, "key": f"{c}/{k}", "variant": v, "type": ty, "colors": cols,
                                  "svg": svg, "fmt": fmt, "card": card, "T": T})  # fmt: skip
    F.use(SYS["default_type_set"])
    out["wraps"] = wraps()
    return out


def wraps():
    """Text for textwrap: every label body in every language, and made-up text with the cases textwrap treats
    specially (hyphens, em-dashes, long words, runs of spaces, characters beyond the basic plane)."""
    texts = []
    for lang in ["en", *scenes.languages()]:
        for s in scenes.SCENES:
            texts += [label[-1] for label in scenes.scene_words(s, None if lang == "en" else lang)["labels"]]
    rng = random.Random(7)
    bits = ["state-of-the-art", "well-known", "a--b", "x---y", "pre-", "-lead", "co-op", "e-mail", "1-2", "A-1-b",
            "supercalifragilisticexpialidocious", "naïve", "Straße", "数据中心", "🚀🚀", "مرکز-داده", "über-cool", "..", "?!",
            "it's", "(braces)", "  ", "data", "flows", "here", "and", "there"]  # fmt: skip
    for _ in range(600):
        texts.append(" ".join(rng.choice(bits) for _ in range(rng.randint(1, 14))))
    cases = [[t, w, textwrap.wrap(t, w)] for t in texts for w in (rng.choice([3, 5, 8, 12]), 30, 34)]
    # before 3.13, textwrap kept a trailing space when it cut a word longer than the line into a full line; the
    # page follows the newer behaviour, so older Pythons skip those cases (labels never have such long words)
    if sys.version_info < (3, 13):
        cases = [c for c in cases if all(len(x) <= c[1] for x in c[0].split())]
    return cases


def main():
    node = shutil.which("node")
    if not node:
        sys.exit("engine_check needs Node.js (https://nodejs.org)")
    tmp = Path(tempfile.mkdtemp(prefix="lantern-engine-"))
    (tmp / "fixture.json").write_text(json.dumps(fixture()), encoding="utf-8")
    (tmp / "check.js").write_text(JS, encoding="utf-8")
    r = subprocess.run([node, str(tmp / "check.js"), str(REPO / "docs/site/engine.js"), str(tmp / "fixture.json"),
                        str(REPO / "docs")])  # fmt: skip
    shutil.rmtree(tmp, ignore_errors=True)
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
