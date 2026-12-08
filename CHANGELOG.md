# Changelog

All notable changes to this project are recorded here. Versions follow [semantic versioning](https://semver.org): a new colour or component is a minor release, a change that breaks existing scenes or token names is a major one.

## 1.5.0

- New tokens in every colour: motion (four durations and three easings, cut to 1 ms for anyone who prefers reduced motion), elevation (four shadows drawn in the theme's own ink, with a top highlight in dark), state layers for hover and press, an overlay surface and a scrim for menus and dialogs, stacking layers, breakpoints and a disabled opacity.
- `tokens.json`: every colour's tokens in the W3C design tokens format (2025.10), from `export.py` and on the playground.
- `tailwind.theme.js` adds the shadows, durations, easings, layers, opacity and breakpoints.
- The playground shows the new tokens: shadow samples beside the colour tokens, and durations, easings, layers and breakpoints with what each is for.
- The contrast check covers text on the overlay surface in every colour and shade, and control and status edges at 3:1.
- The interface kit grows from eight components to 24: select, text area, checkbox, radio, switch, tabs, nav bar, breadcrumbs, pagination, alert, toast, tooltip, dialog, progress, empty state and skeleton join the button, card, field, table, tag, callout, stat and slide frame. Controls come in two sizes (`.size-sm`), every component works right to left, motion follows the new tokens and stops for anyone who prefers reduced motion, and selection stays visible in Windows contrast themes.
- `ui.js`: keyboard tabs, dialogs opened with `data-open`, and tooltips that Escape dismisses, with no dependencies. `export.py` ships it beside `ui.css`.
- Inputs, selects and switches have edges in `--text-3`, at 3:1 or more against the surface in every colour, so they can be found without colour (WCAG 1.4.11).
- The demo page (`demo.html`) and the playground show every component, with a right-to-left switch on the demo.
- The playground is three pages. The first keeps what most people come for: pick a colour, see a scene, export it, try your own colour and download. The design system (ramp, tokens, type, space and words, the interface kit, contrast) and the library (scenes, more, scripts) have pages of their own, and the colour, scene and words go with you between them.
- A reference for every component on the design system page and in `references/themes.md`: its classes, the rule for using it and its markup, live and ready to copy, from one source (`ui/components.html`).
- `build/ui_check.py` runs axe-core on the three pages and the demo in four colours, dark and light; checks that selection, switches, progress and focus stay visible in Windows contrast themes; and compares every component with a screenshot. CI runs it. It found and fixed: ramp labels under 4.5:1 on the middle steps of Gold and White, token and library buttons whose spoken names did not start with their words, the loading skeleton's label, repeated landmark names in the demo, and a command box the keyboard could not scroll.
- `ui.css` adds `.sr-only` for words meant only for screen readers.
- 48 interface icons of Lantern's own (`icons.svg`): navigation, actions, status, media, files and the lantern itself, on a 24 px grid with 1.5 px rounded strokes in `currentColor`. Icons that point a way turn round on right-to-left pages, status icons differ in shape as well as colour, and the playground copies any icon as an SVG file.
- The playground fits phones and tablets: the section links wrap under the name, the colour ramp drops its hex labels when narrow, and nothing widens the page sideways.
- 24 new library scenes, 48 in all: an AI agent, a chatbot, a card payment, vaccines and vaccine memory, an election, trains, an airport, an app release, a warehouse, email, a heatwave, insurance, encryption, a blockchain, a neural network, a search engine, inflation, the immune system, climate, a feedback loop, technical debt, company decisions and a roadmap. Each comes in Persian and Spanish too.
- A new one-minute teaser: the playground in use, a coding agent drawing a five-slide deck with Lantern, and the scenes in twelve colours, with music of its own.
- The playground opens with "One Lantern. Twelve colours." and asks anyone who uses a scene or template to credit Lantern with a link.
- The playground draws every scene live: all library scenes follow the colour, shade, variant and type set you pick, and any of them opens on the stage.
- Shade options in the playground (Crimson, Burgundy, Silver, Jade and the rest) rebuild the whole page and every scene, exactly as `new_theme.py --from` builds them.
- A custom colour, or any step of a shade ramp, rebuilds the whole page and every scene with the same theme maths as the Python tools (`docs/site/engine.js`).
- The scene on the stage moves: flow marks pulse along their lines, stars twinkle and lamp pools breathe. It stays still for anyone who prefers reduced motion, and a button pauses it.
- Pointing at a numbered part of a scene, or at its button below, dims the other labels and shows what that part does.
- Export the scene on screen as PNG, SVG (fonts embedded), a 1080 x 1080 square or a 1080 x 1920 story, in the colours on screen. The story is laid out for a phone: the question on top, the drawing large with numbered markers, and its three parts written out below.
- Links keep the colour, shade, ramp step, variant, type set and scene, so a copied link opens exactly what was on screen.
- A contrast check shows the WCAG ratios of the colours on screen, for the interface and for the scene rules.
- The playground in Spanish and Persian: the scenes, the stage and every export follow the language, right to left included.
- Edit the words of any scene on the page, with leader lines laid out as the Python tools lay them, and a voice check against the writing rules.
- More exports: a 3840 x 2160 slide for print, the drawing without words, a 1080 x 1350 portrait post, and the alt text to copy. SVG and PNG exports keep the scene's blend modes, so they match the screen.
- New sections: the commands that make the view on screen, every token with its value, the type scale, spacing and radius, the voice limits, the whole interface kit, and what else Lantern makes (portraits, break slides, the component sheet, loops).
- Your colour takes a recipe: how its light is made, its ground strength and the depth of the dark ground.
- `tokens.css` from the playground follows the shade, ramp step, type set and variant on screen; `tailwind.theme.js`, `ui.css`, the Persian templates and the all-colours zip are on the page too.
- Search the scene library.
- Social posts from the playground are the same images `social.py` makes: a fresh star field drawn for the post's size, byte for byte the same SVG.
- Words typed on the page wrap exactly as Python's `textwrap` wraps them, and a copied link carries them, along with the light chosen for your own colour.
- The contrast check now covers every shade, not only each colour's own core. Cyan's Aqua shade failed it in the dark variant (white titles on its lightest ground reached 6.98:1, under 7:1); a theme's dark grounds are now darkened as far as white titles need, which changes Aqua's ground-600 from #016276 to #056174 and nothing else.
- `ui.css`: a table scrolls inside its card instead of widening the page on a phone.
- The playground's files carry a version in their address, so after an update no browser mixes old and new files.
- Fixed: links to the page's sections reloaded the page and reset the colour; seven scenes (AI agent, chatbot, knowledge base, research lab, retail store, school, search engine) drew some shapes without a colour; leader lines ignored the chosen type set; the square export letterboxed the slide; reduced motion did not stop the pulse on a numbered part.
- Accessibility: a skip link and main landmark, labelled controls, announcements that no longer repeat on hover, 13 px as the smallest text on a phone, and a message when copying is blocked.
- `build/engine_check.py` compares the page's drawing with the Python tools byte for byte in every scene and language, and `build/site_check.py` uses the page in a browser; both run in CI.

## 1.3.0

- Slide templates in an editorial layout: thin rules, small labels and page numbers, and more room. Each illustrated explainer frames its drawing, numbers its three parts and describes them beside it as editable text; the chart slide sets its key number large. Persian templates follow the same layout, right to left.
- Antigravity CLI replaces Gemini CLI, which Google retired for most users in June 2026: `npx skills add Amircode2050/lantern-design-system -a antigravity-cli`. `gemini-extension.json` is gone.
- A 26-second tour of the playground, linked from the README and the playground.
- The README's slide-template preview is rendered by PowerPoint when it is installed.

## 1.2.1

- `lantern-design-system.zip` on every release: the whole marketplace in one download, for installing in Claude Code without git (`claude plugin marketplace add ./lantern-design-system`).
- One install route per agent: Codex (`codex plugin marketplace add`), GitHub Copilot CLI, Gemini CLI (`gemini extensions install`), Cursor team marketplaces, OpenCode and Grok Build. The repo root is also an Agent Plugins plugin (`plugin.json`), a Gemini CLI extension and a Codex marketplace (`.agents/plugins/marketplace.json`).
- Install troubleshooting in the README: the full HTTPS address when SSH or checkout fails, and the Windows long-path setting.

## 1.2.0

- The 24 library scenes in Persian and Spanish: every title, answer, label and alt text, matched to the scene's own labels (`scenes.py bank fa`, `social.py ... es`, `build(name, lang=...)`). CI checks that every translation covers every scene.
- A Persian slide template, right to left throughout: right-to-left paragraphs, mirrored layouts, Persian digits, a chart that reads from the right, and Vazirmatn as the font. Persian templates for every colour are attached to the release.
- Right-to-left text that is centred or anchored to one side now keeps its place (social cards, credit lines).
- Polished portraits: natural hair that tapers into the nape, a notched lapel and a lit shoulder, a robot visor set into its recess, a chest panel, and bodies that run off the frame instead of floating.
- Unit tests (`python -m unittest discover -s tests`) for the colour maths, themes, brand colours, fonts, right-to-left text, scenes, translations and slide-template words, run in CI on Python 3.11 and 3.13.
- An evaluation suite in `evals/` that measures what the skill adds over plain Claude (colour first, the right scene, brand and Persian commands, the slide voice), run with `claude plugin eval skills/lantern`.
- Every SKILL.md carries the Agent Skills `license`, `compatibility` and `metadata` fields, and all skills pass the specification's validator.

## 1.1.0

- Four new type sets: **Technical** (IBM Plex), **Geometric** (DM Serif Display and DM Sans), **Garamond** (EB Garamond with Inter) and **Swiss** (Inter Tight with Inter), for seven in all.
- Many languages: accented Latin for Central and Eastern European languages, Turkish and Vietnamese; Cyrillic and Greek; and Arabic script (Persian, Arabic, Urdu) set right to left, with titles moving to the top right and every text block aligned to its right edge.
- Font packs: the master skill carries every font; colour skills carry the core fonts and add others with `python scripts/fonts.py add <pack>`, which downloads only pinned files and checks each against its recorded hash. `fonts.py verify` re-checks them, and CI checks every font in every skill.
- The renderer embeds only the script subsets a piece of text uses, so English slides render as lightly as before.
- `python scripts/examples.py languages` renders one slide in six languages and type sets.
- The picker, the playground and the README show all seven type sets; the README has a Languages section.

## 1.0.2

- Every skill folder is now a complete, self-contained plugin: it carries its own `.claude-plugin/plugin.json`, a README that says what it runs and connects to, and the `LICENSE` and `NOTICE` files, so a copied folder keeps its licence and each skill can be listed in plugin directories.
- The README opens with the playground: screenshots, what each part of the page does, and a link row under the title. The repository has a social preview image, which the playground also uses when its link is shared.
- Playground images are smaller (1280 pixels wide), which keeps the repository well under directory size limits.
- The minimum Pillow version is now 12.3.0, which carries recent security fixes.
- CI uses the current `actions/checkout` and `actions/setup-python`, still pinned to exact commits. Dependabot now raises a minimum version only when it has to.

## 1.0.1

Security and robustness.

- `brand.py` reads public web addresses only: local, private and non-web addresses are refused, every redirect is checked, and compressed pages are unpacked within the same 2 MB limit. `brand.py --selftest` checks this, and CI runs it.
- Websites that send compressed pages unasked are now read correctly.
- The master skill's description no longer trips a prompt-injection rule in skill scanners.
- CI actions are pinned to exact commits, with Dependabot keeping them current.
- Every skill now lives in its own folder under `skills/` (the Agent Skills layout), so it installs in Claude Code, Codex, Gemini CLI, GitHub Copilot, Cursor and other agents that read `SKILL.md`. Claude Code installs each skill straight from its folder. The README covers terminal installs and other agents.

## 1.0.0

First public release.

- Twelve colour themes: Black, White, Blue, Purple, Green, Red, Gray, Teal, Gold, Orange, Cyan and Rose, each with dark and light variants, an 11-step shade ramp and two alternative shades.
- The `lantern` master skill, which shows a two-step picker and asks for colour, variant, type set and shade, plus one skill per colour.
- A drawing engine and a library of about forty components for cut-away scenes and close-up portraits, including the hanging lantern.
- Three type sets (Classic, Modern, Editorial) with bundled fonts.
- Seamless GIF and MP4 loops with a seam check.
- A theme generator, a reference-image reader, token export to CSS and Tailwind, and a UI layer with eight components.
- A voice guide for words on slides and screens.
- Contrast checks for every text and flow colour in every theme.
- A scene library of 24 ready cut-aways (supply chain, data pipeline, data centre, power grid, the web, the cloud, a sales funnel and more), each with its words and each a seamless loop.
- `brand.py`: a complete theme from a website, a logo or a hex value, with previews and tokens.
- `social.py`: any scene as a square, 4:5 or 9:16 post, still or as an MP4 loop.
- `deck.py`: an editable ten-slide template for PowerPoint, Keynote and Google Slides in any colour, with a native chart; templates for every colour are attached to the release.
- Eleven new components for towns and utilities: house, road, truck, pylon, turbine, solar panel, tank, tree, shelf, bed and dish.
- A playground page for GitHub Pages where the whole page takes on the chosen colour.
