// Lantern's theme maths in the browser: the same steps as src/scripts/new_theme.py build() and export.py
// variant_css(), so a colour picked on the page gets the theme the Python tools would write.
// Python rounds halves to even and uses x ** (1/3); both are kept here so the hex values match exactly.
const LanternEngine = (() => {
  const STRUCT = ["G600", "G700", "G800", "G900", "G950", "VIGN", "IN900", "IN800", "IN700", "IN600", "IN500", "V500", "V400",
    "V300", "L300", "L200", "L100", "MIST", "INK", "T1", "T2", "T3"];
  const ACCENT = ["W100", "W200", "W300", "W400", "ROSE3", "ROSE5", "COFFEE"];
  const SUPPORT = ["B200", "B400", "B600"];
  const FX_STRUCT = ["LIT", "METALV", "METALH", "COOL", "STAR", "TWINKLE", "HALO", "CABLE", "CABLE_DARK"];
  const FX_ACCENT = ["WARMWIN", "GLOW", "SIGHT"];
  const STEPS = [50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 950];
  const R2D = 180 / Math.PI, D2R = Math.PI / 180;

  const pyRound = (x) => { const f = Math.floor(x), d = x - f; return d > 0.5 ? f + 1 : d < 0.5 ? f : (f % 2 === 0 ? f : f + 1); };
  const lin1 = (v) => (v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4));
  const rgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));

  function toOklch(h) {
    const [r, g, b] = rgb(h).map((v) => lin1(v / 255));
    const l = Math.pow(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b, 1 / 3);
    const m = Math.pow(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b, 1 / 3);
    const s = Math.pow(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b, 1 / 3);
    const A = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s, B = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s;
    const H = Math.atan2(B, A) * R2D;
    return [0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, Math.hypot(A, B), ((H % 360) + 360) % 360];
  }
  function fromOklch(L, C, H) {
    const lin = (c) => {
      const a = c * Math.cos(H * D2R), b = c * Math.sin(H * D2R);
      const l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3, m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3,
        s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3;
      return [4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
        -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s];
    };
    L = Math.max(0, Math.min(1, L));
    while (C > 0 && lin(C).some((v) => v < -1e-4 || v > 1 + 1e-4)) C -= 0.002;
    const enc = (v) => pyRound(255 * (v <= 0.0031308 ? 12.92 * v : 1.055 * Math.pow(v, 1 / 2.4) - 0.055));
    return "#" + lin(Math.max(C, 0)).map((v) => enc(Math.max(0, Math.min(1, v))).toString(16).padStart(2, "0")).join("");
  }
  const hexmix = (a, b, t) => { const x = rgb(a), y = rgb(b); return "#" + x.map((v, k) => pyRound(v + (y[k] - v) * t).toString(16).padStart(2, "0")).join(""); };
  const lum = (h) => { const c = rgb(h).map((v) => lin1(v / 255)); return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]; };
  const contrast = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };
  const rehue = (h, hue, cs = 1, ls = 1) => { const [L, C] = toOklch(h); return fromOklch(L * ls, C * cs, hue); };
  const gap = (a, b) => Math.min(Math.abs(a - b), 360 - Math.abs(a - b));

  function ramp(core) {
    const Ls = [0.97, 0.93, 0.87, 0.79, 0.68, 0.57, 0.47, 0.39, 0.31, 0.24, 0.17], Cp = [0.08, 0.19, 0.34, 0.55, 0.81, 1, 0.92, 0.77, 0.6, 0.45, 0.32];
    const [L, C, H] = toOklch(core);
    const out = Ls.map((l, i) => fromOklch(l, C * Cp[i], H));
    let k = 0; Ls.forEach((l, i) => { if (Math.abs(l - L) < Math.abs(Ls[k] - L)) k = i; });
    out[k] = core.toLowerCase();
    return Object.fromEntries(STEPS.map((s, i) => ["CORE_" + s, out[i]]));
  }
  function fit(fg, grounds, target, lighter) {
    let [L, C, H] = toOklch(fg), c;
    for (let i = 0; i < 400; i++) {
      c = fromOklch(L, C, H);
      if (grounds.every((g) => contrast(c, g) >= target)) return c;
      L += lighter ? 0.004 : -0.004;
    }
    return c;
  }

  // new_theme.build(): REF is reference_theme.json; r is a theme's stored recipe
  function build(REF, core, r = {}) {
    core = core.toLowerCase();
    let harmony = r.harmony || "warm";
    const accent = r.accent || null, gc = r.ground_chroma ?? 1, deep = r.deep ?? 1;
    const [cL, cC, cH] = toOklch(core), rC = toOklch(REF.core)[1], refW = toOklch(REF.variants.dark.colors.W300);
    const kS = Math.min(1.15, cC / rC) * gc;
    let aHue, aC;
    if (accent) { const [, ac, ah] = toOklch(accent === "core" ? core : accent); aHue = ah; aC = Math.min(1.25, ac / refW[1]); harmony = "custom"; }
    else [aHue, aC] = { warm: [refW[2], 1], complementary: [(cH + 180) % 360, 1], analogous: [(cH + 40) % 360, 1],
      monochrome: [cH, 0.3 * Math.min(1, cC / rC)] }[harmony];
    let sHue = gap(cH, 200) < 40 ? 250 : 200, sC = 1;
    if (harmony === "monochrome") { sHue = cH; sC = 0.35 * Math.min(1, cC / rC); }
    const verbatim = harmony === "warm", out = { core, variants: {} };
    for (const variant of ["dark", "light"]) {
      const rc = REF.variants[variant].colors, rf = REF.variants[variant].fx, light = variant === "light", c = {};
      STRUCT.forEach((k, i) => { c[k] = rehue(rc[k], cH, kS, !light && i < 11 ? deep : 1); });
      ACCENT.forEach((k) => { c[k] = verbatim ? rc[k] : rehue(rc[k], aHue, aC); });
      SUPPORT.forEach((k) => { c[k] = rehue(rc[k], sHue, sC); });
      if (light) { c.MIST = "#ffffff"; c.G600 = cC > 0.02 || cL < 0.5 ? "#ffffff" : fromOklch(0.985, cC * 1.5, cH); }
      c.CORE = core; Object.assign(c, ramp(core));
      // a very light core can lift a dark ground so far that even white titles miss 7:1: darken that ground
      if (!light) for (const k of ["G600", "G700", "G800", "G900", "G950"]) if (contrast("#ffffff", c[k]) < 7) c[k] = fit(c[k], ["#ffffff"], 7, false);
      const g = ["G600", "G700", "G800", "G900", "G950"].map((k) => c[k]);
      if (light) for (const [k, t] of [["T1", 7], ["T2", 7], ["T3", 4.5], ["W300", 4.5], ["ROSE3", 4.5], ["L100", 3], ["B200", 3], ["L200", 3]]) c[k] = fit(c[k], g, t, false);
      else {
        c.T1 = fit(c.T1, g, 7, true); c.T2 = fit(c.T2, g, 4.5, true); c.T3 = fit(c.T3, g.slice(1), 4.5, true);
        for (const k of ["ROSE3", "L100", "B200", "W300"]) c[k] = fit(c[k], g, 4.5, true);
      }
      c.WATER = c.B200;
      const room = c.G800;
      Object.assign(c, { ROOM: room, ROOM_COOL: hexmix(room, c.B400, 0.14), ROOM_WARM: hexmix(room, light ? c.W200 : c.ROSE5, light ? 0.3 : 0.16),
        ROOM_DEEP: light ? c.G950 : c.IN700, ROOM_BILGE: light ? c.L300 : c.IN900, OK: rc.OK, WARN: c.W300, ERR: rc.ERR });
      c.SERIES = [c.L100, c.W300, c.B200, c.ROSE3, c.T2];
      c.ON_CORE = contrast(c.INK, core) > contrast("#ffffff", core) ? c.INK : "#ffffff";
      c.CORE_FILL = core;
      if (contrast(c.ON_CORE, core) < 4.5) {
        c.CORE_FILL = STEPS.map((s) => c["CORE_" + s]).find((x) => contrast("#ffffff", x) >= 4.5) || c.CORE_950;
        c.ON_CORE = "#ffffff";
      }
      const fx = {};
      for (const [k, v] of Object.entries(rf)) if (!(Array.isArray(v) || typeof v === "string") || k === "GLOW_BLEND") fx[k] = v;
      const re = (v, h, s) => (Array.isArray(v) ? v.map((x) => rehue(x, h, s)) : rehue(v, h, s));
      FX_STRUCT.forEach((k) => { fx[k] = re(rf[k], cH, kS); });
      FX_ACCENT.forEach((k) => { fx[k] = verbatim ? rf[k] : re(rf[k], aHue, aC); });
      fx.GLOW = [...fx.GLOW]; fx.LIT = [...fx.LIT]; fx.LIT[0] = "#ffffff";
      if (light) { fx.LIT[1] = fx.GLOW[3] = "#ffffff"; fx.SIGHT = c.W300; } else fx.GLOW[3] = c.L300;
      out.variants[variant] = { colors: c, fx };
    }
    return out;
  }

  // export.variant_css(): the CSS custom properties the page and ui.css read
  function variantCss(c, light, NAMES, S) {
    const surface = light ? c.G600 : c.G900;
    let fill = c.CORE_FILL, onFill = c.ON_CORE;
    if (contrast(fill, surface) < 3) { fill = c.T1; onFill = surface; }
    const v = {};
    for (const k of Object.keys(NAMES)) if (k in c) v[NAMES[k]] = c[k];
    Object.assign(v, { ok: c.OK, warn: c.WARN, err: c.ERR, bg: light ? c.G700 : c.G950, surface, "surface-2": c.G800,
      border: light ? c.L300 : c.V500, text: c.T1, "text-2": c.T2, "text-3": c.T3, primary: fill, "on-primary": onFill,
      "primary-hover": hexmix(fill, light || onFill === "#ffffff" ? c.INK : "#ffffff", 0.14), "accent-fg": c.W300,
      "on-accent": contrast("#ffffff", c.W300) > contrast(c.INK, c.W300) ? "#ffffff" : c.INK, link: c.L100, info: c.L100,
      support: c.B200, ring: c.L200 });
    // export.shadows() and the overlay tokens: S is system.json's elevation and opacity
    const alpha = (hex, a) => hex + pyRound(a * 255).toString(16).padStart(2, "0"), px = (n) => n === 0 ? "0" : n + "px";
    const vk = light ? "light" : "dark";
    Object.assign(v, { "surface-overlay": light ? c.G600 : c.G800, scrim: alpha(light ? c.INK : c.VIGN, S.opacity.scrim[vk]),
      "state-hover": alpha(c.T1, S.opacity.hover), "state-press": alpha(c.T1, S.opacity.press) });
    S.elevation.layers[vk].forEach((level, i) => {
      const parts = level.map(([x, y, b, sp, a]) => `${px(x)} ${px(y)} ${px(b)}${sp ? " " + px(sp) : ""} ${alpha(c.INK, a)}`);
      if (!light) parts.unshift(`inset 0 1px 0 ${alpha(c.T1, S.elevation.highlight)}`);
      v[`shadow-${i + 1}`] = parts.join(", ");
    });
    return v;
  }

  // brand.recipe_for(): the installed colour whose recipe suits a core (nearest chromatic hue within 30 degrees)
  function recipeFor(core, colors) {
    const [L, C, H] = toOklch(core);
    if (C < 0.045) return L < 0.6 ? "black" : "white";
    const near = Object.keys(colors).filter((k) => toOklch(colors[k].core)[1] >= 0.045)
      .map((k) => [k, gap(toOklch(colors[k].core)[2], H)]).sort((a, b) => a[1] - b[1])[0];
    return near[1] <= 30 ? near[0] : null;
  }

  // every hex token of a variant by name, list entries as NAME.i (as build/site.py flat())
  function flat(v) {
    const out = {};
    for (const d of [v.colors, v.fx]) for (const [k, x] of Object.entries(d)) {
      if (Array.isArray(x)) x.forEach((y, i) => { if (/^#[0-9a-f]{6}$/i.test(y)) out[k + "." + i] = y.toLowerCase(); });
      else if (typeof x === "string" && /^#[0-9a-f]{6}$/i.test(x)) out[k] = x.toLowerCase();
    }
    return out;
  }

  // kit.check_tokens(): the WCAG rules every theme is built to pass, for one variant's colours (c needs the grounds,
  // the text and flow colours, CORE_FILL and ON_CORE). Returns [name, foreground, ground, ratio, needed] rows.
  function checkTokens(c, light) {
    const g = ["G600", "G700", "G800", "G900", "G950"].map((k) => c[k]);
    const rules = [["T1", g, 7], ["T2", g, 4.5], ["T3", light ? g : g.slice(1), 4.5], ["W300", g, 4.5], ["ROSE3", g, 4.5],
      ["L100", g, 3], ["B200", g, 3], ["ON_CORE", [c.CORE_FILL || c.CORE], 4.5]];
    const out = [];
    for (const [k, gs, need] of rules) for (const b of gs) out.push([k, c[k], b, contrast(c[k], b), need]);
    return out;
  }

  // ---------- the words on a scene: kit.text(), title_block(), callout() and credit(), output for output ----------
  const f2 = (v) => {  // Python's f"{v:.2f}": exact ties (k/8) round half to even, everything else as toFixed
    if (Number.isInteger(v * 8) && !Number.isInteger(v * 4)) {
      const n = v * 100, lo = Math.floor(n), r = (lo % 2 === 0 ? lo : lo + 1) / 100;
      return r.toFixed(2);
    }
    return v.toFixed(2);
  };
  const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#x27;");
  const RTL = /[֐-ࣿיִ-﷿ﹰ-ﻼ]/;
  const isRtl = (s) => RTL.test(s);
  const SIZE = { "title-lg": 44, "answer-sm": 19, "label-title": 30, body: 16.5, credit: 13 };
  // ponytail: average advance per em, as kit.text_width; good to about 5%, the same estimate the Python layout uses
  function textWidth(s, size, family, ADV) {
    const chars = [...s];
    let adv = isRtl(s) ? ADV.Vazirmatn : ADV[family];
    if (!isRtl(s) && chars.some((ch) => ch.codePointAt(0) > 0x24f)) adv *= 1.12;
    return chars.length * size * adv;
  }
  function text(x, y, s, size, fill, family, extra = "", right = null, ADV = null) {
    if (isRtl(s)) {
      if (!extra.includes("text-anchor")) x = right !== null ? right : x + textWidth(s, size, family, ADV);
      else extra = extra.replace(/"end"/g, '"__s"').replace(/"start"/g, '"end"').replace(/"__s"/g, '"start"');
      extra += ' direction="rtl"';
    }
    return `<text x="${f2(x)}" y="${f2(y)}" font-family="${family}" font-size="${size}" fill="${fill}" ${extra}>${esc(s)}</text>`;
  }
  // w: {title: [lines], answer, labels: [[title, [lines]]], credit}; at: [[x, y, anchorX, anchorY]] per label;
  // c: the theme's T1 T2 T3 W100 W300 VIGN G600; ty: {D, S} font stacks; ADV: advance per stack (and Vazirmatn)
  function words(w, at, c, ty, ADV, light, W = 1920, H = 1080) {
    const out = [];
    const edge = isRtl(w.title.join("")) ? W - 72 : null;
    w.title.forEach((t, i) => out.push(text(72, 96 + i * 50, t, SIZE["title-lg"], c.T1, ty.D, "", edge, ADV)));
    const yy = 96 + (w.title.length - 1) * 50 + 38;
    if (w.answer) out.push(text(74, yy, w.answer, SIZE["answer-sm"], c.W300, ty.S, 'font-weight="500"', edge, ADV));
    w.labels.forEach(([title, lines], i) => {
      const [x, y, ax, ay] = at[i], side = x < 960 ? "left" : "right";
      const wid = Math.max(textWidth(title, SIZE["label-title"], ty.D, ADV), ...lines.map((ln) => textWidth(ln, SIZE.body, ty.S, ADV)));
      const s = [text(x, y, title, SIZE["label-title"], c.T1, ty.D, "", x + wid, ADV)];
      lines.forEach((ln, k) => s.push(text(x, y + 32 + k * 24, ln, SIZE.body, c.T2, ty.S, "", x + wid, ADV)));
      const [sx, sy] = side === "left" ? [x + wid + 24, y - 10] : [x - 20, y - 10], ex = side === "left" ? sx + 22 : sx - 22;
      s.push(`<path d="M${f2(sx)},${f2(sy)} L${f2(ex)},${f2(sy)} L${f2(ax)},${f2(ay)}" stroke="${c.W300}" stroke-opacity="0.7" stroke-width="1.3" fill="none"/>`);
      s.push(`<circle cx="${f2(sx)}" cy="${f2(sy)}" r="${f2(2.6)}" fill="${c.W300}" />`);
      s.push(`<circle cx="${f2(ax)}" cy="${f2(ay)}" r="${f2(9)}" fill="none" stroke="${light ? c.G600 : c.VIGN}" stroke-opacity="0.6" stroke-width="3.4"/>`);
      s.push(`<circle cx="${f2(ax)}" cy="${f2(ay)}" r="${f2(9)}" fill="none" stroke="${c.W300}" stroke-opacity="0.9" stroke-width="1.4"/>`);
      s.push(`<circle cx="${f2(ax)}" cy="${f2(ay)}" r="${f2(2.8)}" fill="${light ? c.W300 : c.W100}" />`);
      out.push(`<g class="part">${s.join("")}</g>`);
    });
    if (w.credit) out.push(text(W - 72, H - 36, w.credit, SIZE.credit, c.T3, ty.S, 'text-anchor="end"', null, ADV));
    return out.join("");
  }
  // a scene template (clean art with numbered colour slots, @D@ @S@ @M@ fonts, @I@ subtitle style, @P@ id prefix and
  // @A@ alt text) filled in, with the words layer laid over it
  function scene(tpl, pal, ty, prefix, alt, layer = "") {
    // a slot is a number (compare as a number: as text, "90" sorts after "9"); a letter is a font, style, prefix or the alt
    const svg = tpl.replace(/@(\d+|[A-Z])@/g, (m, k) => /^\d/.test(k) ? pal[+k] : k === "P" ? prefix : k === "A" ? esc(alt) : ty[k]);
    // a function, not a string: a replacement string would expand $` $& $' typed in the words
    return layer ? svg.replace(/<\/svg>$/, () => layer + "</svg>") : svg;
  }
  // textwrap.wrap() for words typed on the page (the scenes' own words come pre-wrapped by Python)
  // Python's textwrap.wrap(text, width) with its defaults, chunk for chunk: the same word-splitting pattern (hyphens
  // and em-dashes included), long words cut to fill the line, whitespace dropped at line ends. Lengths count code
  // points, as Python does.
  const WP = String.raw`[\p{L}\p{N}_!"'&.,?]`, LT = String.raw`(?:(?!\p{Nd})[\p{L}\p{N}_])`, NWS = String.raw`[^ \t\n\v\f\r]`;
  const WORDSEP = new RegExp(String.raw`( +|(?<=${WP})-{2,}(?=[\p{L}\p{N}_])|${NWS}+?(?:-(?:(?<=${LT}{2}-)|(?<=${LT}-${LT}-))(?=${LT}-?${LT})|(?=[ \t\n\v\f\r]|$)|(?<=${WP})(?=-{2,}[\p{L}\p{N}_])))`, "gu");
  const len = (s) => [...s].length;
  function wrap(s, width) {
    const text = s.replace(/\t/g, "        ").replace(/[\n\v\f\r]/g, " ");  // expandtabs is close enough: tabs never reach here
    const chunks = text.split(WORDSEP).filter(Boolean).reverse(), lines = [];
    while (chunks.length) {
      let cur = [], n = 0;
      if (chunks[chunks.length - 1].trim() === "" && lines.length) chunks.pop();
      while (chunks.length && n + len(chunks[chunks.length - 1]) <= width) { const c = chunks.pop(); cur.push(c); n += len(c); }
      if (chunks.length && len(chunks[chunks.length - 1]) > width && (width < 1 || width > n)) {  // _handle_long_word, when there is room left
        const chunk = [...chunks[chunks.length - 1]], left = width < 1 ? 1 : width - n;
        let end = left;
        if (chunk.length > left) {
          const hy = chunk.slice(0, left).lastIndexOf("-");
          if (hy > 0 && chunk.slice(0, hy).some((ch) => ch !== "-")) end = hy + 1;
        }
        cur.push(chunk.slice(0, end).join("")); chunks[chunks.length - 1] = chunk.slice(end).join("");
      }
      if (cur.length && cur[cur.length - 1].trim() === "") cur.pop();
      if (cur.length) lines.push(cur.join(""));
    }
    return lines;
  }

  // ---------- social cards: social.card(), output for output ----------
  // Python's random.Random(seed) for a small whole seed: MT19937 seeded by init_by_array([seed]), and the random(),
  // uniform() and choice() built on it, so the card's stars fall exactly where the Python tools put them
  function pyRandom(seed) {
    const N = 624, M = 397, mt = new Uint32Array(N);
    let mti = N;
    const mix = (prev, m) => { const p = (prev ^ (prev >>> 30)) >>> 0; return (Math.imul(p & 0xffff, m) + Math.imul(p >>> 16, m) * 65536) >>> 0; };
    mt[0] = 19650218;
    for (let j = 1; j < N; j++) mt[j] = (mix(mt[j - 1], 1812433253) + j) >>> 0;
    let i = 1;
    for (let k = N; k; k--) { mt[i] = ((mt[i] ^ mix(mt[i - 1], 1664525)) + seed) >>> 0; if (++i >= N) { mt[0] = mt[N - 1]; i = 1; } }
    for (let k = N - 1; k; k--) { mt[i] = ((mt[i] ^ mix(mt[i - 1], 1566083941)) - i) >>> 0; if (++i >= N) { mt[0] = mt[N - 1]; i = 1; } }
    mt[0] = 0x80000000;
    function u32() {
      if (mti >= N) {
        for (let kk = 0; kk < N; kk++) {
          const y = (mt[kk] & 0x80000000) | (mt[(kk + 1) % N] & 0x7fffffff);
          mt[kk] = (mt[(kk + M) % N] ^ (y >>> 1) ^ (y & 1 ? 0x9908b0df : 0)) >>> 0;
        }
        mti = 0;
      }
      let y = mt[mti++];
      y ^= y >>> 11; y ^= (y << 7) & 0x9d2c5680; y ^= (y << 15) & 0xefc60000; y ^= y >>> 18;
      return y >>> 0;
    }
    const random = () => ((u32() >>> 5) * 67108864 + (u32() >>> 6)) / 9007199254740992;
    const below = (n) => { const k = 32 - Math.clz32(n); let r; do r = u32() >>> (32 - k); while (r >= n); return r; };
    return { random, uniform: (a, b) => a + (b - a) * random(), choice: (seq) => seq[below(seq.length)] };
  }
  const pyFloat = (x) => Number.isInteger(x) ? x.toFixed(1) : String(x);  // str() of a Python float
  const stops = (cols, offs, ops) => cols.map((c, i) => `<stop offset="${offs[i]}" stop-color="${c}" stop-opacity="${ops ? ops[i] : 1}"/>`).join("");
  // kit.std_defs(): T holds the theme's colours and effects by their Python names, and light
  function stdDefs(T, W, H, cx, cy) {
    const R = 0.625 * Math.max(W, H * 16 / 9), gOps = T.light ? [0.9, 0.5, 0.2, 0] : [0.85, 0.4, 0.1, 0];
    const beam = stops([T.W100, T.W200, T.W200], [0, 0.45, 1], T.light ? [0.95, 0.6, "0.0"] : [0.95, 0.5, "0.0"]);
    return ["",
      `<radialGradient id="bg" cx="${pyFloat(cx)}" cy="${pyFloat(cy)}" r="${R.toFixed(0)}" gradientUnits="userSpaceOnUse">${stops(["G600", "G700", "G800", "G900", "G950"].map((k) => T[k]), [0, 0.25, 0.5, 0.78, 1])}</radialGradient>`,
      `<radialGradient id="vign" cx="${pyFloat(cx)}" cy="${pyFloat(cy)}" r="${(R * 0.98).toFixed(0)}" gradientUnits="userSpaceOnUse">${stops([T.VIGN, T.VIGN], [0.45, 1], [0, T.VIGN_MAX])}</radialGradient>`,
      `<radialGradient id="litmask" cx="0" cy="-40" r="460" gradientUnits="userSpaceOnUse">${stops(T.LIT, [0, 0.5, 0.82, 1])}</radialGradient>`,
      `<radialGradient id="warmglow" cx="0.5" cy="0.5" r="0.5">${stops(T.GLOW, [0, 0.3, 0.65, 1], gOps)}</radialGradient>`,
      `<radialGradient id="cool" cx="0.5" cy="0.5" r="0.5">${stops(T.COOL, [0, 0.5, 1], [0.5, 0.15, 0])}</radialGradient>`,
      `<radialGradient id="halo" cx="0.5" cy="0.5" r="0.5">${stops([T.HALO, T.HALO, T.HALO], [0, 0.55, 1], [T.HALO_OP, T.HALO_OP * 0.45, 0])}</radialGradient>`,
      `<linearGradient id="metalv" x1="0" y1="0" x2="1" y2="0">${stops(T.METALV, [0, 0.3, 0.55, 1])}</linearGradient>`,
      `<linearGradient id="metalh" x1="0" y1="0" x2="0" y2="1">${stops(T.METALH, [0, 0.35, 1])}</linearGradient>`,
      `<linearGradient id="warmwin" x1="0" y1="0" x2="0" y2="1">${stops(T.WARMWIN, [0, 0.55, 1])}</linearGradient>`,
      `<linearGradient id="beam" x1="0" y1="0" x2="1" y2="0">${beam}</linearGradient>`,
      `<linearGradient id="beamr" x1="1" y1="0" x2="0" y2="0">${beam}</linearGradient>`,
      `<linearGradient id="beamv" x1="0" y1="0" x2="0" y2="1">${stops([T.W100, T.W200, T.W200], [0, 0.45, 1], [0.8, 0.35, "0.0"])}</linearGradient>`,
      `<linearGradient id="skin" x1="1" y1="0" x2="0" y2="0.3">${stops([hexmix(T.W200, T.W400, 0.5), hexmix(T.W400, T.L300, 0.55), T.V300], [0, 0.45, 1])}</linearGradient>`,
      `<linearGradient id="cloth" x1="0" y1="0" x2="1" y2="1">${stops([T.IN700, T.light ? T.IN600 : T.IN800, T.IN900], [0, 0.5, 1])}</linearGradient>`,
      `<linearGradient id="chrome" x1="0" y1="0" x2="1" y2="0.25">${stops([T.V400, T.V300, T.L300, hexmix(T.light ? T.L300 : T.L200, T.W200, 0.45)], [0, 0.45, 0.82, 1])}</linearGradient>`,
      '<filter id="blur3" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="3"/></filter>',
      '<filter id="blur8" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="8"/></filter>',
      '<filter id="blur18" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="18"/></filter>',
      '<filter id="dotglow" x="-200%" y="-200%" width="500%" height="500%">',
      '  <feGaussianBlur stdDeviation="1.7" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>', ""].join("\n");
  }
  const circ = (x, y, r, fill, extra = "") => `<circle cx="${f2(x)}" cy="${f2(y)}" r="${f2(r)}" fill="${fill}" ${extra}/>`;
  // kit.background(): the ground, its stars (dust on light) and the halo; twinkles keep out of the avoid boxes
  function background(T, W, H, cx, cy, seed, p, avoid) {
    const rnd = pyRandom(seed), out = [`<rect width="${W}" height="${H}" fill="url(#bg)"/>`];
    for (let n = Math.trunc(460 * W * H / (1920 * 1080)); n > 0; n--) {
      const x = rnd.uniform(0, W), y = rnd.uniform(0, H), d = Math.hypot((x - cx) / 1.4, y - cy) / 900;
      if (rnd.random() < d * 0.55) continue;
      const r = rnd.choice([0.6, 0.7, 0.8, 1.0, 1.3]);
      out.push(circ(x, y, r, T.STAR, `opacity="${f2(rnd.uniform(0.15, 0.7) * (1.1 - Math.min(d, 1)) * T.STAR_OP)}"`));
    }
    for (let k = 0; k < 26; k++) {
      const x = rnd.uniform(40, W - 40), y = rnd.uniform(30, H - 30), n = rnd.choice([1, 2, 3, 5]), ph = rnd.random(), r = rnd.choice([1.4, 1.7, 2.0]);
      if (avoid.some(([x0, y0, x1, y1]) => x0 < x && x < x1 && y0 < y && y < y1)) continue;
      const o = (0.25 + 0.6 * (0.5 + 0.5 * Math.sin(2 * Math.PI * (n * p + ph)))) * T.STAR_OP;
      out.push(circ(x, y, r, T.TWINKLE, `opacity="${f2(o)}" filter="url(#dotglow)"`));
      out.push(`<path d="M${f2(x - 5 * r)},${f2(y)} L${f2(x + 5 * r)},${f2(y)} M${f2(x)},${f2(y - 5 * r)} L${f2(x)},${f2(y + 5 * r)}" stroke="${T.TWINKLE}" stroke-width="0.7" opacity="${f2(o * 0.55)}"/>`);
    }
    out.push(`<ellipse cx="${f2(cx)}" cy="${f2(cy)}" rx="${f2(820)}" ry="${f2(600)}" fill="url(#halo)" />`);
    return out.join("");
  }
  const FORMATS = { square: [1080, 1080], portrait: [1080, 1350], story: [1080, 1920] };
  // social.card(name, fmt): art is the scene drawn without words (scene() with no layer), w its words, focus the
  // area the card crops to (the page's layout data), T the theme as for stdDefs, ty the type set, ADV the advances
  function card(art, w, fmt, focus, T, ty, ADV) {
    const [W, H] = FORMATS[fmt], [x0, y0, x1, y1] = focus, pad = 40, keep = { square: 1.0, portrait: 0.96, story: 0.92 }[fmt];
    const vw = (x1 - x0 + 2 * pad) * keep, view = [(x0 + x1) / 2 - vw / 2, y0 - pad, vw, y1 - y0 + 2 * pad], aw = W, ah = aw * view[3] / view[2];
    let size = { square: 62, portrait: 66, story: 76 }[fmt];
    const widest = Math.max(...w.title.map((ln) => textWidth(ln, size, ty.D, ADV)));
    size = pyRound(Math.min(size, size * (W - 140) / widest));
    const lead = size * 1.12, ty0 = { square: 120, portrait: 170, story: 330 }[fmt], ay = ty0 + lead * (w.title.length - 1) + size * 0.95;
    const ans = wrap(w.answer, fmt !== "story" ? 34 : 32), asz = fmt === "story" ? 36 : 30, end = ay + 8 + ans.length * asz * 1.33;
    const top = fmt === "story" ? end + (H - 140 - end - ah) / 2 - ah * 0.08 : H - ah - { square: 40, portrait: 110 }[fmt];
    const fade = `<linearGradient id="fadeg" x1="0" y1="${f2(top)}" x2="0" y2="${f2(top + ah)}" gradientUnits="userSpaceOnUse">`
      + '<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.14" stop-color="#fff"/>'
      + '<stop offset="0.9" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
      + `<mask id="fade" maskUnits="userSpaceOnUse" x="0" y="0" width="${W}" height="${H}">`
      + `<rect x="0" y="${f2(top)}" width="${W}" height="${f2(ah)}" fill="url(#fadeg)"/></mask>`;
    const cx = W / 2, cy = top + ah * 0.55;
    const inner = art.replace(/^<svg[^>]*>/, "").replace(/<\/svg>$/, "").replace(/<title>.*?<\/title>/g, "")
      .replace(/id="([^"]+)"/g, 'id="s-$1"').replace(/url\(#([^)]+)\)/g, "url(#s-$1)");
    const body = [background(T, W, H, cx, cy, 5, (3.0 % 25) / 25, [[0, 0, W, ay + 60]]),  // the still social.py makes, at t = 3.0 of the 25 s loop
      `<g mask="url(#fade)"><svg x="${f2(0)}" y="${f2(top)}" width="${f2(aw)}" height="${f2(ah)}" viewBox="${view.map(f2).join(" ")}" preserveAspectRatio="xMidYMid meet">${inner}</svg></g>`,
      `<rect width="${W}" height="${H}" fill="url(#vign)"/>`,
      ...w.title.map((ln, i) => text(W / 2, ty0 + i * lead, ln, size, T.T1, ty.D, 'text-anchor="middle"', null, ADV)),
      ...ans.map((ln, i) => text(W / 2, ay + 8 + i * asz * 1.33, ln, asz, T.W300, ty.S, 'text-anchor="middle" font-weight="500"', null, ADV))];
    const t = w.alt ? `<title>${esc(w.alt)}</title>` : "";
    return `<svg xmlns="http://www.w3.org/2000/svg" role="img" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}">${t}<defs>${stdDefs(T, W, H, cx, cy) + fade}</defs>${body.join("")}</svg>`;
  }

  return { build, variantCss, recipeFor, flat, hexmix, contrast, toOklch, ramp, checkTokens, words, scene, text, wrap, card, isRtl, textWidth, esc, f2, STEPS };
})();
if (typeof module !== "undefined") module.exports = LanternEngine;
