"""Check the interface kit and the playground for accessibility, Windows contrast themes and looks. Needs Playwright
with Chromium, and axe-core (npm ci).

    python build/ui_check.py              axe and forced colours; on Linux the screenshots too
    python build/ui_check.py --update     write the screenshots to build/visual as the new baseline

1. axe-core on the three playground pages and on the demo page export.py writes, in dark and light, in four colours.
2. Forced colours (Windows contrast themes): the selected tab, the current page, a checked switch, progress and the
   focus ring stay visible.
3. Every component in the reference (system.html) in Blue, dark and light, compared with build/visual. Fonts draw a
   little differently on each system, so the baseline is made where CI runs (Linux): after a change that is meant to
   look different, CI fails and attaches the new screenshots as "ui-check"; check them, then put them in build/visual.
"""

import argparse
import functools
import http.server
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parent.parent
DOCS, VISUAL, OUT = REPO / "docs", REPO / "build" / "visual", REPO / "out" / "ui-check"
AXE = REPO / "node_modules" / "axe-core" / "axe.min.js"
COLORS = ("blue", "gold", "white", "rose")  # a dark ground, a near-black one, the light one, and a warm one


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(DOCS)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_port}/"


def axe(page, where):
    """Every axe violation on the page, as one line each."""
    page.add_script_tag(path=str(AXE))
    found = page.evaluate("""async () => (await axe.run(document, { resultTypes: ["violations"] })).violations
      .map((v) => `${v.id} (${v.impact}): ${v.nodes.slice(0, 3).map((n) => n.target.join(" ")).join(", ")}`)""")
    return [f"axe, {where}: {v}" for v in found]


def differs(a, b):
    """The share of pixels that differ by more than a font's anti-aliasing would, or 1 if the sizes differ."""
    if a.size != b.size:
        return 1.0
    diff = ImageChops.difference(a.convert("RGB"), b.convert("RGB")).convert("L").point(lambda x: 255 if x > 40 else 0)
    return sum(diff.histogram()[255:]) / (a.size[0] * a.size[1])


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--update", action="store_true", help="write the screenshots to build/visual")
    a = ap.parse_args()
    if not AXE.exists():
        sys.exit("axe-core is missing: run npm ci")
    srv, url = serve()
    bad = []
    with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        page.on("pageerror", lambda e: bad.append(f"page error: {e}"))

        # 1. axe on the playground and the exported demo
        for c in COLORS:
            for v in ("dark", "light"):
                for f in ("index.html", "system.html", "library.html"):
                    page.goto(f"{url}{f}#color={c}&variant={v}")
                    page.wait_for_timeout(900)
                    bad += axe(page, f"{f} {c} {v}")
                out = Path(tmp, c)
                if not out.exists():
                    script = REPO / "skills" / f"lantern-{c}" / "scripts" / "export.py"
                    subprocess.run([sys.executable, str(script), c, str(out)], check=True, capture_output=True)
                page.goto((out / "demo.html").as_uri())
                if v == "light":
                    page.click("#toggle")
                page.wait_for_timeout(300)
                bad += axe(page, f"demo.html {c} {v}")

        # 2. forced colours: state that colour alone carries must stay visible
        page.goto(url + "system.html")
        page.wait_for_selector("#ui-docs")
        page.emulate_media(forced_colors="active")
        page.wait_for_timeout(300)
        state = page.evaluate("""() => {
          const cs = (el, pseudo) => getComputedStyle(document.querySelector(el), pseudo);
          const sw = document.querySelector("#c-switch input");
          const pager = document.querySelector('#c-pagination a[aria-current="page"]');
          const btn = document.querySelector("#c-button .btn"); btn.focus();
          return {
            forced: matchMedia("(forced-colors: active)").matches,
            tab: cs("#doc-tab-1").borderBottomStyle !== "none" && parseFloat(cs("#doc-tab-1").borderBottomWidth) >= 2,
            unselected: cs("#doc-tab-2").borderBottomColor !== cs("#doc-tab-1").borderBottomColor,
            switch: getComputedStyle(sw).backgroundColor !== getComputedStyle(sw, "::before").backgroundColor,
            pager: parseFloat(getComputedStyle(pager).borderTopWidth) >= 2,
            focus: getComputedStyle(btn).outlineStyle !== "none" && parseFloat(getComputedStyle(btn).outlineWidth) >= 2,
          };
        }""")
        if not state.pop("forced"):
            bad.append("forced colours: the browser did not switch them on")
        bad += [f"forced colours: {k} is not visible" for k, ok in state.items() if not ok]
        page.emulate_media(forced_colors="none")

        # 3. every component, compared with the baseline
        if a.update or sys.platform == "linux":
            page.emulate_media(reduced_motion="reduce")  # loops and entrances hold still for the camera
            new = []
            for v in ("dark", "light"):
                page.goto(f"{url}system.html#color=blue&variant={v}")
                page.wait_for_selector("#ui-docs")
                page.wait_for_timeout(900)
                for el in page.query_selector_all("#ui-docs .doc"):
                    name = f"{el.get_attribute('id')[2:]}-{v}.png"
                    shot = Path(tmp, name)
                    el.query_selector(".doc-ex").screenshot(path=str(shot), animations="disabled")
                    base = VISUAL / name
                    if a.update:
                        VISUAL.mkdir(parents=True, exist_ok=True)
                        shot.replace(base)
                    elif not base.exists() or differs(Image.open(shot), Image.open(base)) > 0.005:
                        OUT.mkdir(parents=True, exist_ok=True)
                        shot.replace(OUT / name)
                        new.append(name)
            if new:
                bad.append(
                    f"looks changed or new: {', '.join(new)} (saved in out/ui-check; if meant, move them to build/visual)"
                )
        browser.close()
    srv.shutdown()
    print("\n".join(bad) or "interface kit: all checks passed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
