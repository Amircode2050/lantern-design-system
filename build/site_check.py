"""Use the playground in a real browser and fail on anything broken. Needs Playwright with Chromium.

    python build/site_check.py

Serves docs/ locally, then checks: no console errors; the section links scroll without reloading; every colour,
variant and language draws the stage with no missing colour; a shared link opens its view; the words editor redraws
the scene; every export format downloads at its size; tokens.css matches docs/site/tokens for each colour; the
library search; reduced motion stops the stage moving; no sideways scrolling on a phone.
"""

import functools
import http.server
import struct
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

DOCS = Path(__file__).resolve().parent.parent / "docs"
SIZES = {"slide": (1920, 1080), "slide2": (3840, 2160), "clean": (1920, 1080), "square": (1080, 1080),
         "portrait": (1080, 1350), "story": (1080, 1920), "labels": (1080, 1920)}  # fmt: skip


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    handler = functools.partial(Quiet, directory=str(DOCS))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_port}/"


def main():
    srv, url = serve()
    bad = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 900}, accept_downloads=True)
        page.on("console", lambda m: m.type == "error" and bad.append(f"console: {m.text}"))
        page.on("pageerror", lambda e: bad.append(f"page error: {e}"))
        page.goto(url)
        page.wait_for_selector("#stage g.part")

        page.click('.sw[data-c="red"]')
        page.evaluate("window.__still = 1")
        page.click('nav a[href="#library"]')
        page.wait_for_timeout(1200)
        if page.evaluate("window.__still !== 1 || state.color !== 'red'"):
            bad.append("a section link reloaded the page or lost the colour")

        missing = page.evaluate("""async () => {
          const out = [];
          for (const lang of DATA.langs.map((l) => l[0])) { state.lang = lang; await loadWords(lang);
            for (const c of Object.keys(DATA.colors)) for (const v of ["dark", "light"]) {
              state.color = c; state.variant = v; render(); await new Promise((r) => setTimeout(r, 80));
              const h = document.querySelector("#stage").innerHTML;
              if (!h.includes("<svg") || /undefined|NaN/.test(h)) out.push(`${lang} ${c} ${v}`);
            } }
          return out; }""")
        bad += [f"stage did not draw: {m}" for m in missing]

        page.evaluate("location.hash = 'color=gold&variant=light&type=swiss&scene=bank&lang=es'")
        page.wait_for_timeout(800)
        if page.evaluate("[state.color, state.variant, state.scene, state.lang].join()") != "gold,light,bank,es":
            bad.append("a shared link did not open its view")

        page.evaluate("document.querySelector('#edit').open = true")
        page.fill("#w-a", "A new answer line")
        page.wait_for_timeout(600)
        if "A new answer line" not in page.inner_html("#stage"):
            bad.append("editing the words did not redraw the scene")
        page.fill(
            "#w-t1", "¿Quién cuida el dinero → y cómo?"
        )  # the arrow is beyond Latin-1, which btoa alone cannot carry
        page.wait_for_timeout(600)
        shared = page.evaluate("link()")
        page.click("#words-reset")
        page.evaluate("history.replaceState(null, '', location.pathname)")
        page.evaluate(f"location.hash = {shared.split('#', 1)[1]!r}")
        page.wait_for_timeout(800)
        if "A new answer line" not in page.inner_html("#stage") or "Quién cuida" not in page.inner_html("#stage"):
            bad.append("a link did not carry the edited words")
        page.click("#words-reset")

        page.fill("#hextext", "#2a9d8f")
        page.select_option("#harmony", "complementary")
        page.wait_for_timeout(500)
        shared = page.evaluate("link()")
        page.evaluate("RESET.all(); render()")
        page.evaluate(f"location.hash = {shared.split('#', 1)[1]!r}")
        page.wait_for_timeout(800)
        if page.evaluate("[state.custom, state.recipe && state.recipe.harmony].join()") != "#2a9d8f,complementary":
            bad.append("a link did not carry the colour and its recipe")
        page.evaluate("RESET.all(); render()")

        for fmt in ["slide", "slide2", "svg", "clean", "square", "portrait", "story", "labels"]:
            page.select_option("#fmt", fmt)
            with page.expect_download(timeout=60000) as d:
                page.click("#export")
            data = Path(d.value.path()).read_bytes()
            if fmt == "svg":
                if not data.startswith(b"<svg") or b"mix-blend-mode" not in data:
                    bad.append("svg export is not the scene with its blend modes")
            elif struct.unpack(">II", data[16:24]) != SIZES[fmt]:
                bad.append(f"{fmt} export is {struct.unpack('>II', data[16:24])}, not {SIZES[fmt]}")

        for c in page.evaluate("Object.keys(DATA.colors)"):
            got = page.evaluate(f"""() => {{ state = {{ ...DEFAULT, color: "{c}", variant: DATA.colors["{c}"].variant,
              type: DATA.colors["{c}"].type }}; render(); return tokensCss(); }}""")
            if got.strip() != (DOCS / "site" / "tokens" / f"{c}.css").read_text(encoding="utf-8").strip():
                bad.append(f"tokens.css for {c} differs from docs/site/tokens/{c}.css")

        page.fill("#find", "bank")
        if " of " not in page.inner_text("#found"):
            bad.append("library search shows no count")
        page.fill("#find", "")

        # the interface kit's behaviour (ui.js): keyboard tabs, a dialog, and sample links that keep the view
        page.click("#ui-tab-day")
        page.keyboard.press("ArrowRight")
        if page.get_attribute("#ui-tab-night", "aria-selected") != "true" or not page.is_visible("#ui-panel-night"):
            bad.append("the kit's tabs do not move with the arrow keys")
        page.click('[data-open="ui-modal"]')
        opened = page.evaluate("document.getElementById('ui-modal').open")
        page.keyboard.press("Escape")
        if not opened or page.evaluate("document.getElementById('ui-modal').open"):
            bad.append("the kit's dialog does not open and close")
        if not page.evaluate(
            "[...document.querySelectorAll('#ui-demo .icon use')].every((u) => u.getBBox().width > 0)"
        ):
            bad.append("an icon in the kit does not draw")
        before = page.evaluate("location.hash")
        page.click('#ui-demo .crumbs a[href="#"]')
        if page.evaluate("location.hash") != before:
            bad.append("a sample link in the kit changed the page address")

        page.emulate_media(reduced_motion="reduce")
        page.wait_for_timeout(300)
        if page.evaluate("document.querySelector('#stage').classList.contains('moving')"):
            bad.append("the stage still moves with reduced motion on")

        page.set_viewport_size({"width": 375, "height": 812})
        page.wait_for_timeout(500)
        if page.evaluate("document.documentElement.scrollWidth > innerWidth + 1"):
            bad.append("the page scrolls sideways on a phone")
        browser.close()
    srv.shutdown()
    print("\n".join(bad) or "playground: all checks passed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
