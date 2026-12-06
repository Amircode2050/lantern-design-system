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
  function variantCss(c, light, NAMES) {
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

  return { build, variantCss, recipeFor, flat, hexmix, contrast, toOklch, ramp, STEPS };
})();
if (typeof module !== "undefined") module.exports = LanternEngine;
