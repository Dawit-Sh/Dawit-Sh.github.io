// Enkutatash, Ethiopian New Year: the rains end and adey abeba, the yellow daisies, open all over the page
export default function enkutatash(k) {
  const { add, fit, gap, sky, garland, reveal, run, grow, hangLine, hangers, hills, seeded, rnd, seg, soft, back, lerp, clamp, isDark, small, strip, wear } = k;
  add(document.body, 'sn-mood');
  const tricolor = ['#1d8a3f', '#ffc400', '#d9230c'];

  // ---------- Adey abeba ----------
  const daisy = (r = 10, n = 8) => `${Array.from({ length: n }, (_, i) => `<path d="M0 ${-r * 0.2}C${-r * 0.42} ${-r * 0.45} ${-r * 0.36} ${-r} 0 ${-r} ${r * 0.36} ${-r} ${r * 0.42} ${-r * 0.45} 0 ${-r * 0.2}Z" transform="rotate(${(i * 360) / n})" fill="${i % 2 ? 'var(--petal)' : 'var(--petal-2)'}"/>`).join('')}<circle r="${r * 0.3}" fill="var(--heart)"/><circle cx="${-r * 0.08}" cy="${-r * 0.08}" r="${r * 0.14}" fill="#e8942a"/>`;
  const leaf = (x, y, a, s = 1) => `<path d="M0 0C4-5 11-5 14 0 11 4 4 4 0 0Z" transform="translate(${x} ${y}) rotate(${a}) scale(${s})" fill="var(--grass)"/>`;
  garland((i) => (i % 2
    ? `${leaf(-3, 0, 150)}${leaf(3, 0, 30)}<circle cy="6" r="3.600" fill="${tricolor[((i - 1) / 2) % 3]}"/>`
    : `<g transform="translate(0 7)">${leaf(-6, -3, 200, 0.8)}${leaf(6, -3, -20, 0.8)}${daisy(12)}</g>`), { per: 6, span: 190, sag: 18, h: 60 });

  const bee = '<g class="sn-bob"><ellipse cx="-2" cy="-7" rx="4" ry="6" fill="#fff" opacity=".75" transform="rotate(-24 -2 -7)"/><ellipse cx="4" cy="-7" rx="4" ry="6" fill="#fff" opacity=".75" transform="rotate(18 4 -7)"/><ellipse rx="9" ry="6" fill="#ffc400"/><path d="M-3-5.600v11.200M2-5.900v11.800" stroke="#2a1d10" stroke-width="2.600"/><circle cx="8" cy="-1" r="3.600" fill="#2a1d10"/></g>';
  const spray = (s) => `<g transform="scale(${s})">${leaf(0, 4, 60)}${leaf(0, 4, 120)}<g transform="translate(0 9)">${daisy(13)}</g></g>`;
  hangers([[spray(1.1), 0.36], [spray(0.8), 0.04], [`<g transform="translate(0 7)">${bee}</g>`, 0.66], [spray(0.7), 0.2]]);

  // flowers by the ear, the way they're worn that morning
  const posy = `<svg viewBox="0 0 120 120">${leaf(30, 86, 120, 2.2)}${leaf(84, 40, -30, 2.2)}${leaf(20, 50, 190, 2)}<g transform="translate(74 34)">${daisy(27)}</g><g transform="translate(34 58) rotate(20)">${daisy(30)}</g><g transform="translate(66 78) rotate(8)">${daisy(23)}</g></svg>`;
  wear(`<svg viewBox="-13 -13 26 26">${daisy(12.5)}</svg>`, posy, { w: 34, x: 11, y: 4 });

  // ---------- A meadow along the top of the film strip ----------
  const meadow = (seed, thick, tall, limit = () => 1) => (w) => {
    const r = seeded(seed);
    const h = Math.ceil(tall + 14);
    let blades = '';
    let blades2 = '';
    let heads = '';
    for (let x = 2; x < w; x += 3.4 + r() * 4) {
      const y = (5 + r() * 11) * Math.min(1, limit(x) * 1.2);
      const d = `M${x.toFixed(1)} ${h}q${((r() - 0.5) * 3).toFixed(1)} ${(-y * 0.6).toFixed(1)} ${((r() - 0.5) * 8).toFixed(1)} ${(-y).toFixed(1)}`;
      if (r() < 0.5) blades += d; else blades2 += d;
    }
    for (let x = 6; x < w - 4; x += thick * (0.5 + r())) {
      const y = (12 + r() * (tall - 12)) * limit(x);
      const lean = (r() - 0.5) * 10;
      const size = (5 + r() * 5) * (0.7 + 0.3 * limit(x));
      heads += `<g class="sn-swing" style="transform-origin:${x.toFixed(1)}px ${h}px;animation-delay:${(-r() * 4).toFixed(2)}s"><path d="M${x.toFixed(1)} ${h}q0 ${(-y * 0.5).toFixed(1)} ${lean.toFixed(1)} ${(-y).toFixed(1)}" stroke="var(--grass-2)" stroke-width="1.500" fill="none"/><g transform="translate(${(x + lean).toFixed(1)} ${(h - y).toFixed(1)}) rotate(${(r() * 60).toFixed(0)}) scale(1 ${(0.72 + r() * 0.28).toFixed(2)})">${daisy(size, 7)}</g></g>`;
    }
    return `<svg width="${w}" height="${h}"><path d="${blades}" stroke="var(--grass-2)" stroke-width="1.600" stroke-linecap="round" fill="none"/>${heads}<path d="${blades2}" stroke="var(--grass)" stroke-width="1.700" stroke-linecap="round" fill="none"/></svg>`;
  };
  // the strip's frame cuts off whatever is too tall, and it's tilted: the room above it shrinks towards the right
  fit(add(strip, 'sn-field'), (w) => {
    const tall = small.matches ? 26 : 38;
    const over = parseFloat(getComputedStyle(strip.parentElement).paddingTop) || 30;
    const tilt = Math.tan(((small.matches ? 3 : 2) * Math.PI) / 180);
    return meadow(11, small.matches ? 24 : 21, tall, (x) => clamp((over + (w / 2 - x) * tilt - 9) / tall, 0.2, 1))(w);
  });
  // and a little on top of the videos and the form
  const beds = [...document.querySelectorAll('.card, .film-box, .intro-vid, form.brief')].map((el, i) => {
    el.classList.add('sn-rel');
    const f = add(el, 'sn-field sn-bed');
    f.style.cssText = 'left:12px;right:12px';
    fit(f, meadow(37 + i * 13, 34, 20));
    return f;
  });
  reveal(beds);

  // ---------- The blue and white minibus, flowers on its roof ----------
  const wheel = (x) => `<g transform="translate(${x} 62)"><circle r="10.500" fill="#23262d"/><g class="sn-wheel sn-run"><circle r="5" fill="#c9cfd9"/><path d="M-5 0h10M0-5v10" stroke="#8d95a3" stroke-width="1.500"/></g></g>`;
  const bus = `<svg viewBox="0 0 150 74"><g class="sn-bob sn-run" style="animation-duration:.35s"><path d="M30 17h72" stroke="#8d95a3" stroke-width="2.500"/>${[[38, 11, 8], [50, 7, 10], [64, 10, 9], [77, 6, 10], [90, 11, 8]].map(([x, y, r]) => `<g transform="translate(${x} ${y})">${leaf(-5, 5, 160, 0.7)}${daisy(r, 7)}</g>`).join('')}
    <path d="M8 60V27c0-6 3-9 9-9h88c8 0 13 4 17 12l5 11c10 1 16 4 16 11v8Z" fill="#fff" stroke="#c4cad4" stroke-width="1"/><path d="M8 42h119c10 1 16 3 16 10v8H8Z" fill="#1f62b4"/><path d="M8 42h119" stroke="#ffc400" stroke-width="2.200"/>
    <g fill="#33507a"><path d="M15 24h20v14H15ZM39 24h20v14H39ZM63 24h20v14H63ZM87 24h18c5 0 8 3 11 9l2 5H87Z"/></g><path d="M19 38l7-14M43 38l7-14M67 38l7-14M92 38l7-14" stroke="#fff" stroke-opacity=".35" stroke-width="3"/><path d="M85 24v34" stroke="#c4cad4" stroke-width="1"/><path d="M137 47h6v6h-6Z" fill="#ffe08a"/><path d="M8 47h3v7H8Z" fill="#ff3b1f"/></g>${wheel(36)}${wheel(114)}</svg>`;
  run(bus, { ratio: 74 / 150, w: 138, phone: 100, feet: 0.97, sink: 2, fly: 0, ms: 11000, rest: 7000 });

  // ---------- The scenes ----------
  // flowers coming up along a line, left to right, as you scroll
  const bloom = (g, seed, every, tall, skip = () => false) => {
    const r = seeded(seed);
    const wide = g.R - g.L;
    const turf = g.put('', { x: g.L, y: 0, w: wide / g.s });
    turf.innerHTML = meadow(seed + 1, 9999, 16)(Math.round(wide));
    turf.style.transformOrigin = '50% 100%';
    g.on((p) => { turf.style.clipPath = `inset(-20px ${(100 - 100 * soft(seg(p, 0, 0.42))).toFixed(1)}% -4px 0)`; });
    for (let q = every / 2; q < wide / g.s; q += every * (0.6 + r() * 0.8)) {
      const h = tall * (0.45 + r() * 0.55);
      const head = 9 + r() * 7;
      const lean = (r() - 0.5) * 16;
      const spin = (r() * 50).toFixed(0);
      if (skip(q / (wide / g.s))) continue;
      const it = g.put(`<svg viewBox="-20 ${(-h - 18).toFixed(0)} 40 ${(h + 18).toFixed(0)}"><g class="sn-swing" style="transform-origin:0 0;animation-delay:${(-r() * 4).toFixed(2)}s"><path pathLength="1" class="sn-w" d="M0 0q0 ${(-h * 0.5).toFixed(1)} ${lean.toFixed(1)} ${(-h).toFixed(1)}" stroke="var(--grass-2)" stroke-width="2" fill="none" stroke-linecap="round"/>${leaf(1, -h * 0.35, -40, 0.8)}${leaf(-1, -h * 0.5, 215, 0.7)}<g transform="translate(${lean.toFixed(1)} ${(-h).toFixed(1)}) rotate(${spin})"><g class="sn-f">${daisy(head)}</g></g></g></svg>`, { x: g.L + q * g.s - 20 * g.s, y: 0, w: 40 });
      const f = it.querySelector('.sn-f');
      const a = 0.04 + (q / (wide / g.s)) * 0.3;
      it.style.transformOrigin = '50% 100%';
      g.on((p) => {
        it.style.transform = `scaleY(${soft(seg(p, a, a + 0.12)).toFixed(3)})`;
        f.setAttribute('transform', `scale(${back(seg(p, a + 0.08, a + 0.22)).toFixed(3)})`);
      });
    }
  };
  // Results to Work: the field opens, bees over it
  gap(0, (g) => {
    bloom(g, 51, 34, 58);
    [[0, 0, 26], [0.12, 14, 20]].forEach(([late, up, w], i) => g.ride(`<svg viewBox="-14 -16 28 26">${bee}</svg>`, { w, from: 0.1 + late, to: 0.95 + late, y: (t) => 62 + up + Math.sin(t * 22 + i) * 11, tilt: (t) => -Math.cos(t * 22 + i) * 14 }));
  });

  // Work to How I work: coffee. The jebena leans over and fills the cups
  const jebena = '<svg viewBox="0 0 90 96"><path d="M36 10c0-6 12-6 12 0l2 6-2 20c18 6 28 18 28 34 0 14-12 22-34 22S8 84 8 70c0-16 10-28 28-34L34 16Z" fill="var(--pot)"/><path d="M48 40C62 38 72 26 82 18l5 5C78 34 70 46 58 52Z" fill="var(--pot)"/><path d="M34 22C18 18 8 28 10 42c1 8 6 12 10 10" stroke="var(--pot)" stroke-width="6" stroke-linecap="round" fill="none"/><path d="M20 58c4-8 10-12 18-14" stroke="#fff" stroke-opacity=".2" stroke-width="4" stroke-linecap="round" fill="none"/><path d="M34 14h16" stroke="#d9a520" stroke-width="3"/><path d="M34 8c2-6 12-6 14 0Z" fill="#c98a45"/><path d="M14 74c18 6 38 6 56 0" stroke="#6b4a34" stroke-width="2" stroke-dasharray="4 4" fill="none"/></svg>';
  const sini = '<svg viewBox="0 0 40 34"><g class="sn-steam" stroke="var(--muted, #8a8f98)" stroke-width="2" stroke-linecap="round" fill="none" opacity="0"><path class="sn-smoke" d="M15 2c-4-5 4-7 0-12M24 2c-4-5 4-7 0-12"/></g><ellipse cx="20" cy="31" rx="16" ry="3" fill="#fff" stroke="#c4cad4"/><path d="M8 8h24c0 12-5 21-12 21S8 20 8 8Z" fill="#fff" stroke="#c4cad4" stroke-width="1"/><ellipse class="sn-brew" cx="20" cy="9" rx="10.500" ry="2.600" fill="#4a2a18" opacity="0"/><path d="M10 15c6 3 14 3 20 0" stroke="#1d8a3f" stroke-width="2" fill="none"/><path d="M11 18.500c6 3 12 3 18 0" stroke="#d9230c" stroke-width="1.500" fill="none"/></svg>';
  gap(1, (g) => {
    const wide = g.R - g.L;
    const n = g.s < 1 ? 3 : 5;
    const step = 58 * g.s;
    const x0 = g.L + wide * (g.s < 1 ? 0.42 : 0.5);
    const tray = grow(g, `<svg viewBox="0 0 ${n * 58 + 30} 20"><path d="M0 0h${n * 58 + 30}v7H0Z" fill="#a5673a"/><path d="M4 7h${n * 58 + 22}v4H4Z" fill="#7d4a26"/><path d="M12 11h7v9h-7ZM${n * 58 + 11} 11h7v9h-7Z" fill="#7d4a26"/></svg>`, { x: x0 - 14 * g.s, y: 0, w: n * 58 + 30 }, 0.02, 0.2);
    tray.style.transformOrigin = '50% 100%';
    const from = 0.24;
    const each = (0.8 - from) / n;
    for (let i = 0; i < n; i += 1) {
      const it = grow(g, sini, { x: x0 + i * step + 8 * g.s, y: 20, w: 40 }, 0.06 + i * 0.015, 0.22 + i * 0.015);
      const brew = it.querySelector('.sn-brew');
      const steam = it.querySelector('.sn-steam');
      g.on((p) => { const t = seg(p, from + i * each + each * 0.35, from + (i + 1) * each); brew.style.opacity = t; steam.style.opacity = seg(p, from + (i + 1) * each, from + (i + 1.4) * each) * 0.7; });
    }
    const pot = g.put(jebena, { x: 0, y: g.s < 1 ? 44 : 48, w: g.s < 1 ? 62 : 74 });
    pot.style.transformOrigin = '50% 60%';
    const stream = g.put('<svg viewBox="0 0 6 40"><path d="M3 0v40" stroke="#4a2a18" stroke-width="3" stroke-linecap="round"/></svg>', { x: 0, y: 50, w: 6 });
    g.on((p) => {
      const t = clamp((p - from) / each, 0, n - 0.001);
      const i = Math.floor(t);
      const f = t - i;
      const at = i + soft(seg(f, 0, 0.28)) - 1;
      const rest = soft(seg(p, 0.06, from));
      const over = p > 0.8 ? soft(seg(p, 0.8, 0.94)) : 0;
      const spot = p < from ? lerp(-1.4, -1, rest) : at;
      const cup = x0 + spot * step + 28 * g.s;
      const tilt = p > from && !over ? soft(seg(f, 0.22, 0.4)) * (1 - soft(seg(f, 0.86, 1))) : 0;
      pot.style.opacity = soft(seg(p, 0.04, 0.16));
      pot.style.transform = `translate(${(cup - (g.s < 1 ? 64 : 76) * g.s).toFixed(1)}px, ${(-tilt * 4 * g.s + over * 6).toFixed(1)}px) rotate(${(tilt * 24).toFixed(1)}deg)`;
      stream.style.opacity = tilt > 0.8 ? 0.95 : 0;
      stream.style.transform = `translateX(${(cup - 3 * g.s).toFixed(1)}px)`;
    });
    const popcorn = '<svg viewBox="0 0 90 46"><path d="M8 26c14 5 60 5 74 0-3 12-14 19-37 19S11 38 8 26Z" fill="#d98a3a"/><path d="M12 32c20 5 46 5 66 0M18 38c16 4 38 4 54 0" stroke="#1d8a3f" stroke-width="2.500" fill="none" stroke-dasharray="6 4"/><g fill="#fff8e6" stroke="#e4d6b4">' + Array.from({ length: 17 }, (_, i) => `<circle cx="${14 + (i * 23) % 63}" cy="${24 - ((i * 7) % 15)}" r="${4 + (i % 3)}"/>`).join('') + '</g></svg>';
    if (g.s === 1) grow(g, popcorn, { x: g.L + wide * 0.16, w: 78 }, 0.06, 0.28);
  });

  // How I work to What I make: a woven border runs along the line, with the greeting
  const tibeb = (w) => {
    const u = 32;
    let d = '';
    for (let x = 0; x < w; x += u) {
      const c = tricolor[(x / u) % 3];
      d += `<path d="M${x + 16} 2 ${x + 29} 13 ${x + 16} 24 ${x + 3} 13Z" fill="${c}"/><path d="M${x + 16} 7 ${x + 23} 13 ${x + 16} 19 ${x + 9} 13Z" fill="var(--bg)"/><path d="M${x + 16} 10.500 ${x + 19} 13 ${x + 16} 15.500 ${x + 13} 13Z" fill="${c}"/><path d="M${x} 6l5 7-5 7-5-7Z" fill="${tricolor[((x / u) + 1) % 3]}"/>`;
    }
    return `<svg viewBox="0 0 ${w} 26"><path d="M0 0h${w}M0 26h${w}" stroke="#d9a520" stroke-width="2"/>${d}</svg>`;
  };
  gap(2, (g) => {
    k.lines[2].style.borderTopColor = 'transparent';
    const wide = Math.floor((g.R - g.L) / g.s / 32) * 32;
    const band = g.put(tibeb(wide), { x: g.L + (g.R - g.L - wide * g.s) / 2, y: -13, w: wide });
    g.on((p) => { const t = soft(seg(p, 0.02, 0.46)) * 50; band.style.clipPath = `inset(-2px ${(50 - t).toFixed(2)}%)`; });
    const words = g.put('<svg viewBox="0 0 330 48"><text class="sn-ge" x="165" y="24" font-size="25" text-anchor="middle" fill="var(--hi)">መልካም አዲስ ዓመት</text><text x="165" y="43" font-size="12.500" text-anchor="middle" fill="var(--muted, #6b7078)">Happy Ethiopian New Year</text></svg>', { x: (g.L + g.R) / 2 - 165 * g.s, y: 22, w: 330 });
    if (g.s < 1) { words.style.width = '290px'; words.style.left = `${(g.W - 290) / 2}px`; }
    g.on((p) => { const t = soft(seg(p, 0.2, 0.42)); words.style.opacity = t; words.style.transform = `translateY(${((1 - t) * 14).toFixed(1)}px)`; });
  });

  // What I make to About
  gap(3, (g) => hangLine(g, (i) => (i % 2 ? `${leaf(-3, 0, 140, 0.9 * g.s)}${leaf(3, 0, 40, 0.9 * g.s)}` : `<g transform="translate(0 6)">${daisy(12.5 * g.s)}</g>`), { span: g.s < 1 ? 342 : 290, sag: 13, per: g.s < 1 ? 7 : 6, h: 60, skip: (x) => g.s === 1 && x > g.R - g.L - 292 && x < g.R - g.L - 140 }));

  // About to Contact: the minibus, through the flowers
  gap(4, (g) => { g.ride(bus, { w: 150, dir: -1, y: () => 1 }); bloom(g, 77, g.s < 1 ? 46 : 62, 34); });

  // Above the footer: the highlands, round houses, the sun coming up
  gap(5, (g) => {
    const wide = g.R - g.L;
    const W = wide / g.s;
    const sun = g.put(`<svg viewBox="-60 -60 120 120"><g fill="var(--petal)">${Array.from({ length: 16 }, (_, i) => `<path d="M-3-38 0-56 3-38Z" transform="rotate(${i * 22.5})"/>`).join('')}<circle r="33"/></g><circle r="27" fill="#ffdd66"/></svg>`, { x: g.L + wide * (g.s < 1 ? 0.62 : 0.255), y: 0, w: g.s < 1 ? 92 : 124 });
    g.on((p) => { const t = soft(seg(p, 0.1, 0.9)); sun.style.opacity = seg(p, 0.05, 0.25); sun.style.transform = `translateY(${((1 - t) * 74 * g.s - 18 * g.s).toFixed(1)}px) rotate(${(p * 40).toFixed(1)}deg)`; });
    // flat-topped mountains, like the Simien
    const r = seeded(59);
    let amba = `M0 110V96`;
    for (let x = 0; x < W;) {
      const a = 46 + r() * 60;
      const h = 34 + r() * 44;
      amba += `L${(x + a * 0.22).toFixed(0)} ${(110 - h).toFixed(0)}l${(a * 0.4).toFixed(0)} ${(-3 + r() * 6).toFixed(0)}L${Math.min(W, x + a).toFixed(0)} ${(110 - 12 - r() * 12).toFixed(0)}`;
      x += a;
    }
    const land = g.put(`<svg viewBox="0 0 ${W.toFixed(0)} 110"><defs><clipPath id="sn-land"><path d="M0 0h${W.toFixed(0)}v110H0Z"/></clipPath></defs><g clip-path="url(#sn-land)"><path d="${amba}L${W.toFixed(0)} 110Z" fill="var(--hill)"/><path d="${hills(71, W, 110, 10, 34, 120)}" fill="var(--hill-2)"/></g></svg>`, { x: g.L, w: W });
    land.style.transformOrigin = '50% 100%';
    g.on((p) => { land.style.transform = `scaleY(${soft(seg(p, 0, 0.3)).toFixed(3)})`; });
    const tukul = '<svg viewBox="0 0 80 66"><path d="M16 34h48v30H16Z" fill="#c98f5e"/><path d="M22 36v28M30 36v28M50 36v28M58 36v28" stroke="#a06a3e" stroke-width="2"/><path d="M34 64V46a6 6 0 0 1 12 0v18Z" fill="#4a2a18"/><path d="M40 4 4 38c10 5 62 5 72 0Z" fill="#b98a3a"/><path d="M40 4 20 40M40 4 32 41M40 4l8 37M40 4l20 36" stroke="#8f6724" stroke-width="1.800"/><path d="M36 6h8l-4-8Z" fill="#8f6724"/></svg>';
    const acacia = '<svg viewBox="0 0 100 80"><path d="M48 80c2-20 0-32-14-46M50 60c6-12 14-18 26-26M49 50c0-10 2-18 4-24" stroke="#6b4a30" stroke-width="4" stroke-linecap="round" fill="none"/><path d="M4 32C10 16 30 22 40 12c14-10 34-6 40 4 14-2 20 8 16 16-10 6-26 2-38 4-18 4-40 4-54-4Z" fill="var(--grass-2)"/><path d="M14 26c10-8 22-4 32-10 10-6 24-4 30 2" stroke="var(--grass)" stroke-width="4" stroke-linecap="round" fill="none"/></svg>';
    (g.s < 1 ? [[acacia, 0.02, 84], [tukul, 0.34, 58], [tukul, 0.86, 46]] : [[acacia, 0.02, 92], [tukul, 0.13, 66], [tukul, 0.19, 48], [acacia, 0.38, 70], [tukul, 0.66, 52], [acacia, 0.72, 86], [tukul, 0.83, 64], [acacia, 0.92, 70]]).forEach(([art, q, w], i) => grow(g, art, { x: g.L + wide * q, w }, 0.12 + i * 0.03, 0.4 + i * 0.03));
    const front = g.put('', { x: g.L, y: 0, w: W });
    front.innerHTML = meadow(83, g.s < 1 ? 26 : 30, 24)(Math.round(wide));
    front.style.transformOrigin = '50% 100%';
    g.on((p) => { front.style.transform = `scaleY(${soft(seg(p, 0.3, 0.75)).toFixed(3)})`; });
  });

  // ---------- The sky: petals and butterflies by day, sparks from the chibo fire at night ----------
  sky((s) => {
    const petal = (y) => ({ x: rnd(0, s.w), y, r: rnd(4, 7.5), v: rnd(16, 36), sway: rnd(18, 46), ph: rnd(0, 6.3), a: rnd(0, 6.3), sp: rnd(-1.2, 1.2), px: 0, see: undefined });
    const petals = Array.from({ length: small.matches ? 12 : 26 }, () => petal(rnd(-40, s.h)));
    const ember = (y) => ({ x: rnd(0, s.w), y, r: rnd(0.8, 2.2), v: rnd(26, 70), ph: rnd(0, 6.3), see: undefined });
    const embers = Array.from({ length: small.matches ? 22 : 56 }, () => ember(rnd(0, s.h)));
    const flies = Array.from({ length: small.matches ? 2 : 5 }, (_, i) => ({ x: rnd(0, s.w), y: rnd(0.15, 0.85) * s.h, vx: 0, vy: 0, tx: 0, ty: 0, wait: 0, c: ['#ffc400', '#ff8a1f', '#ffe08a', '#e8503a', '#ffc400'][i], ph: i, see: undefined }));
    let top = scrollY;
    return (dt) => {
      const { c } = s;
      const dark = isDark();
      const slid = clamp(s.top - top, -200, 200);
      top = s.top;
      if (dark) {
        for (const e of embers) {
          e.y -= e.v * dt + slid * 0.12;
          if (e.y < -10) Object.assign(e, ember(s.h + 8)); else if (e.y > s.h + 20) e.y = -5;
          const x = e.x + Math.sin(s.t * 1.1 + e.ph) * 14;
          c.globalAlpha = s.see(e, x, e.y, dt) * clamp(e.y / s.h + 0.12) * (0.6 + 0.4 * Math.sin(s.t * 7 + e.ph));
          c.fillStyle = '#ffb03a'; c.beginPath(); c.arc(x, e.y, e.r, 0, 6.3); c.fill();
          c.globalAlpha *= 0.25; c.beginPath(); c.arc(x, e.y, e.r * 3.4, 0, 6.3); c.fill();
        }
      }
      const n = dark ? petals.length / 2 : petals.length;
      for (let i = 0; i < n; i += 1) {
        const f = petals[i];
        f.y += f.v * dt - slid * 0.2;
        f.a += f.sp * dt;
        const x = f.x + Math.sin(s.t * 0.7 + f.ph) * f.sway + f.px;
        const dx = x - s.mx;
        const d = Math.hypot(dx, f.y - s.my);
        f.px += ((d < 130 ? (1 - d / 130) * Math.sign(dx || 1) * 80 : 0) - f.px) * Math.min(1, dt * 3);
        if (f.y > s.h + 12) Object.assign(f, petal(-12)); else if (f.y < -60) Object.assign(f, petal(s.h + 8));
        c.globalAlpha = s.see(f, x, f.y, dt) * 0.9;
        c.fillStyle = i % 2 ? '#ffc400' : '#f2ab00';
        c.save(); c.translate(x, f.y); c.rotate(f.a); c.scale(0.5 + 0.2 * Math.cos(f.a * 1.7), 1);
        c.beginPath(); c.moveTo(0, f.r); c.bezierCurveTo(-f.r, f.r * 0.2, -f.r * 0.8, -f.r, 0, -f.r); c.bezierCurveTo(f.r * 0.8, -f.r, f.r, f.r * 0.2, 0, f.r); c.fill(); c.restore();
      }
      for (const b of flies) {
        b.wait -= dt;
        const scare = Math.hypot(b.x - s.mx, b.y - s.my) < 110;
        if (b.wait < 0 || scare) { b.wait = rnd(1.5, 4); b.tx = clamp(b.x + rnd(-260, 260), 20, s.w - 20); b.ty = clamp(b.y + rnd(-160, 160), 80, s.h - 40); }
        b.vx += ((b.tx - b.x) * 0.9 - b.vx) * Math.min(1, dt * 1.6);
        b.vy += ((b.ty - b.y) * 0.9 - b.vy) * Math.min(1, dt * 1.6);
        b.x += b.vx * dt; b.y += b.vy * dt - slid * 0.35;
        if (b.y < -40) b.y = s.h + 20; else if (b.y > s.h + 40) b.y = -20;
        const flap = Math.abs(Math.sin(s.t * 9 + b.ph));
        const y = b.y + Math.sin(s.t * 3 + b.ph) * 6;
        c.globalAlpha = s.see(b, b.x, b.y, dt);
        c.save(); c.translate(b.x, y); c.rotate(clamp(b.vx / 160, -0.6, 0.6));
        c.fillStyle = b.c;
        for (const q of [-1, 1]) {
          c.save(); c.scale(q * (0.25 + 0.75 * flap), 1);
          c.beginPath(); c.moveTo(0, 0); c.bezierCurveTo(3, -11, 14, -12, 13, -4); c.bezierCurveTo(13, 0, 6, 2, 0, 1); c.bezierCurveTo(6, 2, 11, 5, 8, 9); c.bezierCurveTo(5, 12, 1, 7, 0, 2); c.fill();
          c.restore();
        }
        c.fillStyle = dark ? '#d8c9a8' : '#3a2a18'; c.fillRect(-0.9, -5, 1.8, 12);
        c.restore();
      }
    };
  });
}
