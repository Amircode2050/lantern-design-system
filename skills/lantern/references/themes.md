# Colours, type sets and export

## What a theme is
One file in `themes/`, named after the colour (`themes/blue.json`). It holds the name, the core brand colour, the accent harmony, a default type set, and two variants (`dark`, `light`), each with `colors` (the role tokens) and `fx` (derived gradients and strengths). The kit lists whatever is in that folder: `colors()`.

`set_theme(variant, color, type_set)` selects all three; anything left out keeps its current value.

## Add a colour
```bash
python scripts/new_theme.py lilac "#8E7CC3" --preview out
python scripts/picker.py --all
```
1. `new_theme.py` builds both variants from the one colour, fits every text and flow colour to the contrast rules, stores the 50-950 ramp and a button-safe fill, writes `themes/lilac.json`, and with `--preview` renders the component sheet in dark and light.
2. Look at both previews. If the grounds are too light or too dark, re-run with `--deep`. If the light fights the brand colour, try `--accent` or another `--harmony`.
3. `picker.py --all` refreshes the overview (`assets/picker.jpg`) and every detail sheet (`assets/picker/<colour>.jpg`).
4. Show the previews to the user and get a yes before using the theme in real work.

| Option | Values | Use |
|---|---|---|
| `--harmony` | `warm` (default) | An amber light whatever the brand hue. Safest: it always reads as lamplight. |
| | `complementary` | The light sits opposite the brand hue. Strong contrast; check it does not turn the light green or violet. |
| | `analogous` | The light sits 40 degrees from the brand hue. Quiet, low contrast. |
| | `monochrome` | The light is a pale tint of the brand hue. For black, white and grey systems, where light is simply white. |
| `--accent` | `#rrggbb` or `core` | The exact colour of the light; overrides `--harmony`. `core` makes the brand colour itself the light. |
| `--ground-chroma` | number, default 1.0 | Scales how coloured the ground and structure are. About 0.2 gives a warm near-black, for gold, orange and yellow, whose own dark shades turn muddy brown. |
| `--deep` | number, default 1.0 | Scales the lightness of the dark grounds. About 0.55 for a near-black system. |
| `--type` | `classic`, `modern`, `editorial` | The type set the theme uses unless told otherwise. |
| `--default-variant` | `dark` or `light` | The variant recommended in the picker (White uses light). |
| `--label` | text | How the light is described in the picker, for example "champagne light". |
| `--shades` | `Name=#hex ...` | The family's shade options, current shade first. Shown in the picker detail sheet. |
| `--from` | theme name | Copy another theme's recipe (all of the above), to build another shade of the same family. |
| `--force` | | Overwrite an existing theme of the same name. |

How the installed themes were built (for rebuilding or adding shades):

| Theme | Core | Recipe |
|---|---|---|
| Blue | Blue #3366FF | hand-tuned, amber light |
| Purple | Purple #6A57B8 | hand-tuned, warm peach light |
| Black | Jet #1C1C1E | `--accent "#D4AF37" --deep 0.55 --type classic` |
| White | Ivory #FAF8F2 | `--harmony monochrome --deep 0.7 --type editorial --default-variant light` |
| Green | Forest #1B4D3E | amber light, `--type classic` |
| Red | Maroon #7A1F2B | `--accent "#D8B47A" --type editorial` (champagne) |
| Gray | Charcoal #36454F | amber light, `--type modern` |
| Teal | Deep teal #0F766E | amber light, `--type modern` |
| Gold | Metallic gold #D4AF37 | `--accent core --ground-chroma 0.22 --deep 0.6 --type classic` |
| Orange | Burnt orange #CC5500 | `--accent "#F28C28" --ground-chroma 0.22 --deep 0.6 --type modern` |
| Cyan | Bright cyan #1CABE2 | amber light, `--ground-chroma 1.6 --deep 1.05 --type modern` (saturated so it stays distinct from Teal) |
| Rose | Rose #C2185B | `--accent "#D8B47A" --type editorial` (champagne) |

Hand-tuning afterwards is fine: edit the JSON, then run `python scripts/kit.py`, which re-checks contrast for every installed theme.

Black and white systems: use a near-black or near-white core with `--harmony monochrome`. A neutral core has no hue, so the whole structure becomes grey and the light becomes white.

## Start from reference images
```bash
python scripts/intake.py ref1.png ref2.jpg
```
Prints the dominant colours of the images, the most characteristic one, the nearest installed theme, and the `new_theme.py` command to build a new theme from it when nothing installed is close. Use it when the user drops images and says "like this". Then read the images yourself for elements worth adding to the scene (the script only reads colour).

## Type sets
Defined in `system.json`; any set works with any colour.

| Set | Display | Sans | Mono | Mood |
|---|---|---|---|---|
| classic | PT Serif | Inter | JetBrains Mono | bookish, scholarly, calm |
| modern | Space Grotesk | Inter | JetBrains Mono | technical, crisp, product-like |
| editorial | Fraunces | Source Sans 3 | JetBrains Mono | magazine, expressive, warm |

The subtitle is italic in classic and editorial and upright in modern (Space Grotesk has no italic). To add a set: put the woff2 files in `assets/fonts/`, add the family under `fonts` in `system.json` (stack, average advance, files) and the pairing under `type_sets`, then run `python scripts/kit.py` and `python scripts/picker.py`.

The type scale, spacing steps and radii are also in `system.json`; `ts("title-lg")` returns a size.

## Export to code
```bash
python scripts/export.py blue out/blue --type classic --default dark
```
Writes five files:

| File | Contents |
|---|---|
| `tokens.css` | Every token as a CSS variable (including `--core-50` to `--core-950`), for both variants (`data-theme="dark"` or `"light"` on `<html>`), plus semantic variables (`--bg`, `--surface`, `--text`, `--primary`, `--accent-fg`, `--link` and so on), fonts, the type scale, spacing and radii. Variable names are the same for every colour, so changing colour is swapping this one file. |
| `fonts.css` | `@font-face` rules for the chosen type set with the fonts embedded. |
| `tailwind.theme.js` | A Tailwind `theme.extend` block that points at those variables. |
| `ui.css` | The UI layer. |
| `ui.js` | Behaviour for tabs, dialogs and tooltips, with no dependencies. |
| `icons.svg` | 48 interface icons in one sprite. |
| `demo.html` | One page showing every UI component, with a variant switch. Open it to check a theme. |

## UI layer
`ui/ui.css` holds type classes (`.t-title-lg`, `.t-subtitle`, `.t-answer`, `.t-lead`, `.t-body`, `.t-credit`, `.t-data`), layout helpers (`.stack`, `.row`, `.grid`) and the components below. Every value is a token, so the file is the same in every colour. Controls come in two sizes: the default, and `.size-sm` on the control or any element around it. Directions are logical, so every component works right to left (`dir="rtl"`). Under reduced motion every transition is cut to 1 ms and loops stop; in forced colours (Windows contrast themes) selection, switches and progress stay visible. `ui/ui.js` adds the behaviour that CSS cannot: tab keys, opening dialogs and dismissing tooltips.

Each component below: its classes, the rule for using it, and the smallest markup that shows it. The same reference is on the playground's design system page.

### Button
`.btn`, `.btn-primary`, `.btn-ghost`, `.btn-icon`. One primary per view, in the core colour; the accent is never a button colour. Secondary actions are plain, quiet ones ghost. Label with a verb and what it acts on. An icon-only button needs an `aria-label`.

```html
<div class="row">
  <button class="btn btn-primary" type="button">Save the shift</button>
  <button class="btn" type="button">Compare</button>
  <button class="btn btn-ghost" type="button">Read the note</button>
  <button class="btn btn-icon" type="button" aria-label="Share"><svg class="icon" aria-hidden="true"><use href="#i-share"/></svg></button>
  <button class="btn" type="button" disabled>Not now</button>
</div>
```

### Sizes
`.size-sm`. Every control comes in two sizes: the default (40 px high) and small (32 px). Put `.size-sm` on a control or on anything around it. Keep 40 px for touch screens.

```html
<div class="row size-sm">
  <button class="btn btn-primary" type="button">Save</button>
  <button class="btn" type="button">Cancel</button>
  <input class="input" placeholder="Station name" aria-label="Station name">
</div>
```

### Card
`.card`. A surface with a hairline border and a 12 px radius. One idea per card; the title says what it is.

```html
<div class="card stack">
  <h3 class="t-label-title">The assembly hall</h3>
  <p class="t-body">Cars move down the line and are checked at every station.</p>
</div>
```

### Field
`.field`, `.input`, `.hint`, `.error`. The label above, the hint or error below, joined to the input with `aria-describedby`. An error says what to do, and the input carries `aria-invalid="true"`. Control edges use `--text-3`, at 3:1 or more against the surface.

```html
<label class="field">Cars per hour
  <input class="input" value="120" aria-invalid="true" aria-describedby="doc-err">
  <span class="error" id="doc-err">That is above the line's capacity. Enter 95 or fewer.</span>
</label>
```

### Select
`select.input`. The browser's own list, with Lantern's edge and arrow. For more than seven choices, or choices people type, use a field with suggestions instead.

```html
<label class="field">Shift
  <select class="input"><option>Day</option><option>Night</option><option>Weekend</option></select>
</label>
```

### Text area
`textarea.input`. For more than one line. It grows downwards only; say in the hint how long an answer can be.

```html
<label class="field">Note for the next shift
  <textarea class="input" rows="3"></textarea>
  <span class="hint">Two or three sentences.</span>
</label>
```

### Checkbox and radio
`.check`, `.choices`. The browser's own controls in the action colour, each inside its label so the words are part of the target. Radios sit in a `fieldset` with a `legend`.

```html
<fieldset class="choices"><legend>Report by</legend>
  <label class="check"><input type="radio" name="doc-by" checked> Station</label>
  <label class="check"><input type="radio" name="doc-by"> Hour</label>
</fieldset>
<label class="check"><input type="checkbox" checked> Send me the night report</label>
```

### Switch
`.switch`. For a setting that takes effect at once. A checkbox with `role="switch"` inside its label; on fills with the action colour. Anything sent with a form is a checkbox instead.

```html
<label class="switch"><input type="checkbox" role="switch" checked> Battery reserve</label>
```

### Tabs
`.tabs`, `.tabpanel`. Views of one thing, side by side. The selected tab is underlined in the action colour. With ui.js the arrow keys, Home and End move between tabs (mirrored right to left). Tabs that change the page are links with `aria-current="page"`.

```html
<div class="tabs" role="tablist" aria-label="Shifts">
  <button role="tab" type="button" id="doc-tab-1" aria-selected="true" aria-controls="doc-panel-1">Day</button>
  <button role="tab" type="button" id="doc-tab-2" aria-selected="false" aria-controls="doc-panel-2" tabindex="-1">Night</button>
</div>
<div class="tabpanel" role="tabpanel" id="doc-panel-1" aria-labelledby="doc-tab-1" tabindex="0"><p class="t-body">Six to two.</p></div>
<div class="tabpanel" role="tabpanel" id="doc-panel-2" aria-labelledby="doc-tab-2" tabindex="0" hidden><p class="t-body">Ten to six.</p></div>
```

### Nav bar
`.navbar`, `.brand`, `.navbar-sticky`. A name and up to six links; the current page carries `aria-current="page"`. Add `.navbar-sticky` to keep it on top while the page scrolls.

```html
<nav class="navbar" aria-label="Plant">
  <a class="brand" href="#">North plant</a>
  <ul><li><a href="#" aria-current="page">Overview</a></li><li><a href="#">Stations</a></li><li><a href="#">Reports</a></li></ul>
</nav>
```

### Breadcrumbs
`.crumbs`. Where this page sits, from the top. The last item is the page itself, with `aria-current="page"` and no link.

```html
<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="#">Plants</a></li><li><a href="#">North plant</a></li><li><span aria-current="page">Line 2</span></li></ol></nav>
```

### Pagination
`.pager`. The current page is outlined, not filled, so the view keeps its one primary. Write Previous and Next as words; their chevrons turn round right to left.

```html
<nav class="pager" aria-label="Pages"><ul>
  <li><a href="#"><svg class="icon icon-dir" aria-hidden="true"><use href="#i-chevron-left"/></svg>Previous</a></li>
  <li><a href="#">1</a></li><li><a href="#" aria-current="page">2</a></li><li><a href="#">3</a></li>
  <li><a href="#">Next<svg class="icon icon-dir" aria-hidden="true"><use href="#i-chevron-right"/></svg></a></li>
</ul></nav>
```

### Alert
`.alert`, `.alert-ok`, `.alert-warn`, `.alert-err`. A word first (Saved. Watch. At risk.), then what to do. The edge carries the status colour, so the word and the colour say it twice. Add `role="alert"` only to one that appears after an action and needs attention now.

```html
<div class="alert alert-warn"><strong>Watch.</strong>The paint shop is 6% behind plan.</div>
```

### Toast
`.toasts`, `.toast`. A short confirmation that floats at the bottom corner and leaves by itself. One sentence and at most one action, never the only way to undo. Put the region (`.toasts`) in the page once, with `role="status"`.

```html
<div class="toast"><span>Report sent to the night shift.</span><button class="btn btn-ghost size-sm" type="button">Undo</button></div>
```

### Tooltip
`.tip`, `.tooltip`. A few words on what a control does, joined with `aria-describedby`. It shows on hover and keyboard focus, stays while the pointer is over it, and Escape hides it. Never the only place for something people need.

```html
<span class="tip">
  <button class="btn btn-icon" type="button" aria-label="Share" aria-describedby="doc-tip"><svg class="icon" aria-hidden="true"><use href="#i-share"/></svg></button>
  <span class="tooltip" role="tooltip" id="doc-tip">This week's share of all parts made</span>
</span>
```

### Dialog
`.modal`. A native `dialog`, opened with `showModal()` or a button with `data-open`. A title that asks the question, the safe action first, and the primary last. Escape closes it.

```html
<button class="btn" type="button" data-open="doc-modal">End the shift</button>
<dialog class="modal" id="doc-modal" aria-labelledby="doc-modal-h">
  <h3 class="t-label-title" id="doc-modal-h">End the day shift?</h3>
  <p class="t-body">Today's figures are locked.</p>
  <div class="row"><button class="btn" type="button" data-close>Keep working</button><button class="btn btn-primary" type="button" data-close>End the shift</button></div>
</dialog>
```

### Progress
`.progress`. A native `progress` inside a label. With a value it shows how far; without one, work of unknown length (still under reduced motion). Say the number in words beside it.

```html
<label class="field">Cars finished today<progress class="progress" max="100" value="64">64 of 100</progress><span class="hint">64 of 100</span></label>
```

### Empty state
`.empty`. What is missing, why, and the one thing to do about it.

```html
<div class="empty"><h3 class="t-label-title">No reports yet</h3><p class="t-body">Reports appear here after the first full shift.</p><button class="btn" type="button">Plan a shift</button></div>
```

### Skeleton
`.skeleton`. Blocks in the shape of what is loading, inside a container with `aria-busy="true"` and words for screen readers (`.sr-only`). The shimmer stops under reduced motion.

```html
<div class="stack" aria-busy="true"><span class="sr-only">Loading the stations</span><span class="skeleton" style="width: 55%; height: 24px"></span><span class="skeleton"></span><span class="skeleton" style="width: 80%"></span></div>
```

### Table
`.table`, `.num`. Numbers in mono and aligned to the end, so digits line up. A wide table scrolls inside its card on a phone.

```html
<div class="card"><table class="table">
  <thead><tr><th>Room</th><th class="num">Parts</th></tr></thead>
  <tbody><tr><td>Assembly hall</td><td class="num">41 200</td></tr><tr><td>Workshop</td><td class="num">1 800</td></tr></tbody>
</table></div>
```

### Tag
`.tag`, `.tag-accent`, `.tag-ok`, `.tag-err`. Status always carries a word, never colour alone; the error dot is square so it does not rest on colour either.

```html
<div class="row"><span class="tag tag-ok">on plan</span><span class="tag">in review</span><span class="tag tag-err">at risk</span></div>
```

### Callout
`.callout`. The one block the accent may mark. One per view.

```html
<aside class="callout"><strong>Every room feeds the next.</strong>When one hall slows down, the batteries keep the others running.</aside>
```

### Stat
`.stat`. A label, a mono value, an optional accent unit and the change in words.

```html
<div class="stat"><div class="label">Battery reserve</div><div class="value">9.5 <em>h</em></div><div class="delta">down 1.2 hours</div></div>
```

### Slide
`.slide`, `.slide-foot`. A 16:9 frame with the system's radial ground, for decks built in HTML.

```html
<section class="slide">
  <h2 class="t-title-lg">How does a factory run?</h2>
  <p class="t-subtitle">A night shift, room by room</p>
  <div class="slide-foot"><span>Section 2</span><span>14</span></div>
</section>
```

### Icon
`.icon`, `.icon-dir`. 48 icons in `icons.svg`, in the text's colour and size. Beside words an icon is decoration (`aria-hidden="true"`). Icons that point a way take `.icon-dir` and turn round right to left.

```html
<p class="row"><svg class="icon" aria-hidden="true"><use href="#i-success"/></svg>Saved <svg class="icon icon-dir" aria-hidden="true"><use href="#i-arrow-right"/></svg>Next</p>
```

## Icons
`ui/icons.svg` holds 48 icons drawn for Lantern: a 24 px grid, 1.5 px strokes with round ends and joins, drawn inside 3 to 21, in `currentColor`, so they take the colour of the text around them and change with the theme.

```html
<svg class="icon" aria-hidden="true"><use href="icons.svg#i-search"/></svg>
```

menu, close, chevron-left, chevron-right, chevron-up, chevron-down, arrow-left, arrow-right, external, search, plus, minus, check, more, filter, sliders, refresh, download, upload, copy, edit, trash, link, share, home, user, bell, mail, calendar, clock, lock, eye, eye-off, info, warning, error, success, help, play, pause, sun, moon, globe, file, folder, chart, image, lantern.

- `.icon` sizes an icon to the text (1.25em); inside a `.btn` it follows the button's size.
- Icons that point a way (the chevrons left and right, both arrows, external) carry `data-mirror` in the sprite; give them `class="icon icon-dir"` and they turn round on right-to-left pages.
- An icon beside words is decoration: `aria-hidden="true"`. An icon-only button (`.btn .btn-icon`) needs an `aria-label`.
- Status icons (info, warning, error, success) differ in shape, not only colour, so they work with the status colours and without them.
- A page opened from disk cannot read another file's symbols: paste the sprite into the page (the demo does) and use `href="#i-search"`. The playground copies any icon as a standalone SVG file.
- New icons keep the grid, the stroke and the 3 to 21 live area; draw with lines and simple arcs, as the scenes are drawn.

The accent keeps its meaning in UI: it marks the one thing to look at (the answer line, one callout, one unit in a stat). The core colour carries actions. Everything else is ground, surface and text.

No logo slot is defined yet; leave the corner clear.
