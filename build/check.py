"""Repository checks that need no browser. Exit code 1 if anything fails.

    python build/check.py

- every theme passes the contrast rules
- every skill folder, marketplace entry and SKILL.md agree on names
- every SKILL.md has a description of at most 1024 characters
- every generated skill carries the same engine as src/
- the exported UI tokens keep buttons, text and links readable in every theme and variant
- every library scene draws, and its labels point at anchors it defines
- every font file matches its recorded hash, and each skill carries the font packs it should
- every translation covers every scene with the scene's own labels
"""

import filecmp
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src" / "scripts"))
import export  # noqa: E402
from kit import check_tokens, colors, contrast  # noqa: E402


def frontmatter(md):
    m = re.match(r"---\n(.*?)\n---\n", md, re.S)
    if not m:
        return {}
    out = {}
    for line in m.group(1).splitlines():
        key, _, value = line.partition(":")
        out[key.strip()] = value.strip().strip('"')
    return out


def same_tree(a, b):
    cmp = filecmp.dircmp(a, b, ignore=["__pycache__"])
    if cmp.left_only or cmp.right_only or cmp.diff_files or cmp.funny_files:
        return False
    return all(same_tree(Path(a) / d, Path(b) / d) for d in cmp.common_dirs)


def ui_contrast():
    """The interface pairs of every colour and shade, both variants: actions, and text on cards and on anything
    floating (menus, toasts, dialogs on --surface-overlay)."""
    import new_theme

    out = []
    for color in colors():
        for shade, theme in new_theme.shade_themes(color):
            for variant in ("dark", "light"):
                css = export.variant_css(theme["variants"][variant]["colors"], variant == "light")
                v = dict(re.findall(r"--([a-z0-9-]+): (#[0-9a-f]{6});", css))
                rules = [("primary", "surface", 3), ("on-primary", "primary", 4.5), ("text", "surface", 7),
                         ("link", "surface", 4.5)]  # fmt: skip
                # edges that identify a control or a status (inputs, switches, progress, alerts) need 3:1 (WCAG 1.4.11)
                rules += [(t, b, 3) for t in ("text-3", "ok", "warn", "err", "info") for b in ("surface", "bg")]
                rules += [
                    (t, "surface-overlay", need)
                    for t, need in (("text", 7), ("text-2", 4.5), ("text-3", 4.5), ("link", 4.5))
                ]
                out += [
                    f"{color} ({shade}) {variant} UI: {a} on {b} = {contrast(v[a], v[b]):.2f}"
                    for a, b, need in rules
                    if contrast(v[a], v[b]) < need
                ]
    return out


def scene_check():
    import scenes

    out = []
    for name, sc in scenes.SCENES.items():
        _, anchors = sc["draw"](0.0)
        out += [f"scene {name}: label anchor {k!r} missing" for _, k, _, _ in sc["labels"] if k not in anchors]
        if len(sc["labels"]) > 4 or len(sc["title"]) > 2:
            out.append(f"scene {name}: at most two title lines and four labels")
    return out


def translation_check():
    """Every translation covers every scene, with exactly the scene's labels and at most two title lines."""
    import scenes

    out = []
    for lang in scenes.languages():
        tr = scenes._translation(lang)
        for name, sc in scenes.SCENES.items():
            w = tr["scenes"].get(name)
            if w is None:
                out.append(f"{lang}: scene {name} is not translated")
                continue
            want = {k for _, k, _, _ in sc["labels"]}
            if set(w["labels"]) != want:
                out.append(f"{lang}: {name} labels {sorted(w['labels'])} should be {sorted(want)}")
            if not 1 <= len(w["title"]) <= 2 or not w["answer"] or not w["alt"]:
                out.append(f"{lang}: {name} needs one or two title lines, an answer and alt text")
        if "credit" not in tr:
            out.append(f"{lang}: credit line missing")
    return out


def font_check(on_disk):
    """Every font file matches its recorded hash; the master skill carries every pack, colour skills carry `core`."""
    import hashlib

    manifest = json.loads((REPO / "src" / "assets" / "fonts" / "manifest.json").read_text(encoding="utf-8"))
    out = []
    for name in ["src"] + sorted(on_disk):
        folder = REPO / "src" / "assets" / "fonts" if name == "src" else REPO / "skills" / name / "assets" / "fonts"
        want = {f["file"] for f in manifest["files"] if name in ("src", "lantern") or f["pack"] == "core"}
        have = {p.stem for p in folder.glob("*.woff2")}
        if have != want:
            out.append(f"{name}: fonts {sorted(have ^ want)[:4]} differ from the packs it should carry")
        for f in manifest["files"]:
            p = folder / (f["file"] + ".woff2")
            if p.exists() and hashlib.sha256(p.read_bytes()).hexdigest() != f["sha256"]:
                out.append(f"{name}: {p.name} does not match its recorded hash")
    return out


def main():
    problems = list(check_tokens()) + ui_contrast() + scene_check() + translation_check()

    market = json.loads((REPO / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    listed = {p["name"]: p for p in market["plugins"]}
    on_disk = {p.name for p in (REPO / "skills").iterdir() if p.is_dir()}
    if set(listed) != on_disk:
        problems.append(f"marketplace lists {sorted(listed)} but skills/ holds {sorted(on_disk)}")
    for f in ("plugin.json",):  # the whole-collection manifests for other agents
        if json.loads((REPO / f).read_text(encoding="utf-8")).get("version") != market["metadata"]["version"]:
            problems.append(f"{f}: version disagrees with the marketplace")

    for name in sorted(on_disk):
        skill = REPO / "skills" / name
        entry = listed.get(name, {})
        if entry.get("source") != f"./skills/{name}":
            problems.append(f"{name}: marketplace source is {entry.get('source')!r}")
        manifest = json.loads((skill / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        if manifest.get("name") != name or manifest.get("version") != entry.get("version"):
            problems.append(f"{name}: plugin.json name or version disagrees with the marketplace")
        for f in ("README.md", "LICENSE", "NOTICE"):
            if not (skill / f).is_file():
                problems.append(f"{name}: {f} missing from the skill folder")
        fm = frontmatter((skill / "SKILL.md").read_text(encoding="utf-8"))
        if fm.get("name") != name:
            problems.append(f"{name}: SKILL.md name is {fm.get('name')!r}")
        if not 0 < len(fm.get("description", "")) <= 1024:
            problems.append(f"{name}: description length {len(fm.get('description', ''))}")
        for part in ("scripts", "ui"):
            if not same_tree(REPO / "src" / part, skill / part):
                problems.append(f"{name}: {part}/ differs from src/{part}; run python build/build.py --skip-render")

    problems += font_check(on_disk)
    for p in problems:
        print("FAIL", p)
    print(f"{len(on_disk)} skills checked, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
