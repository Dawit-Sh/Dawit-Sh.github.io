// Halloween: the film strip bleeds, webs spin themselves in the corners, and the further down you go the darker it gets
export default function halloween(k) {
  const { add, fit, gap, margin, sky, garland, bulb, wear, reveal, corner, run, grow, hangLine, underHat, hangers, seeded, rnd, seg, soft, clamp, isDark, small, hero, strip, reel, root, scenes } = k;
  const mood = add(document.body, 'sn-mood');
  mood.style.animation = 'none';
  const dim = () => { mood.style.opacity = (0.45 + 0.55 * clamp(scrollY / Math.max(1, root.scrollHeight - innerHeight))).toFixed(3); };
  dim();
  scenes.push(dim);

  // ---------- The wire: pumpkins and bulbs ----------
  const face = '<path d="m-6.200 11.600 2.300-3.200 2 3.200ZM6.200 11.600 3.900 8.400l-2 3.200ZM-6.600 14.200c2 1 3.200 1 4.400.6l.9 1.500 1.300-1.200 1.300 1.200.9-1.500c1.200.4 2.400.4 4.400-.6-1 4-3.800 5.400-6.600 5.400s-5.600-1.400-6.600-5.400Z"';
  const pumpkin = (i, s = 1.12) => `<g transform="scale(${s})"><circle class="sn-glow" cy="13" r="19" fill="#ff8a1f" style="animation-delay:${(-(i * 1.31) % 3.2).toFixed(2)}s"/><path d="M0 0v5" stroke="#3f7d3a" stroke-width="2.600" stroke-linecap="round"/><ellipse cx="-5" cy="13" rx="6" ry="7.800" fill="#e8650d"/><ellipse cx="5" cy="13" rx="6" ry="7.800" fill="#e8650d"/><ellipse cy="13" rx="5.600" ry="8.400" fill="#f77f1b"/>${face} fill="#ffe27a"/></g>`;
  garland((i) => (i % 3 === 1 ? pumpkin(i) : bulb(i % 3 ? '#8b46d8' : '#ff8a1f', i, 0.82)), { per: 3, span: 170, sag: 17 });

  // ---------- Witch hats ----------
  wear(
    '<svg viewBox="0 0 64 54"><path d="M17 42C21 30 25 13 41 3c-2 9 3 25 8 39Z" fill="#6b3fa0"/><ellipse cx="33" cy="43.500" rx="29" ry="6" fill="#55308a"/><path d="M17 42c10 4 22 4 32 0l-2.300-7c-9.200 3.500-18.200 3.500-27.200 0Z" fill="#ff8a1f"/><rect x="29.500" y="36.500" width="7.500" height="6.500" rx="1" fill="none" stroke="#ffe27a" stroke-width="1.800"/></svg>',
    `<svg viewBox="0 0 240 190"><defs><linearGradient id="sn-felt" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7d4fc0"/><stop offset=".6" stop-color="#55308a"/><stop offset="1" stop-color="#371c5e"/></linearGradient></defs>
      <ellipse cx="120" cy="158" rx="118" ry="25" fill="#3b2063"/><ellipse cx="120" cy="153" rx="118" ry="24" fill="#55308a"/>
      <path d="M56 152C74 112 78 62 104 34c12-13 34-24 58-26-16 10-18 22-10 36 14 26 22 72 34 108-36 16-96 16-130 0Z" fill="url(#sn-felt)"/>
      <path d="M152 44c-12 4-26 4-38-2M138 80c-14 6-34 6-46 0" stroke="#371c5e" stroke-width="3" stroke-linecap="round" fill="none" opacity=".6"/>
      <path d="M56 152c34 16 94 16 130 0l-7-27c-34 13-80 13-112 0Z" fill="#ff8a1f"/><path d="M56 152c34 16 94 16 130 0l-2-7c-36 15-92 15-125 0Z" fill="#d5640a"/>
      <rect x="104" y="131" width="34" height="28" rx="4" fill="none" stroke="#ffe27a" stroke-width="7"/></svg>`,
    { w: 78, x: 11, y: -39 },
  );

  // ---------- Blood: the strip's own red runs down from its lower edge, and the main button bleeds a little too ----------
  const drip = (seed, apart, wide0, long0, tall, drops) => (w) => {
    const r = seeded(seed);
    let d = `M0 -2H${w}V3`;
    let more = '';
    let x = w;
    let n = 0;
    while (x > 0) {
      const off = apart * (0.36 + r());
      const wide = wide0 * (0.5 + r() * 0.55);
      const long = long0 * (0.18 + r() ** 2 * 0.95);
      const a = Math.max(0, x - off);
      const b = Math.max(0, a - wide);
      d += `C${x - off * 0.4} 3 ${a + off * 0.3} 3 ${a} ${Math.min(9, long)}V${long.toFixed(1)}A${((a - b) / 2).toFixed(1)} ${((a - b) / 2).toFixed(1)} 0 0 1 ${b} ${long.toFixed(1)}V${Math.min(9, long)}`;
      if (drops && n % 4 === 1 && a - b > 5) more += `<path class="sn-drop" d="M${((a + b) / 2).toFixed(1)} ${(long + 2).toFixed(1)}c3 5 4 6.500 4 9a4 4 0 0 1-8 0c0-2.500 1-4 4-9Z" style="animation-delay:${(8 + (n * 1.7) % 6).toFixed(1)}s"/>`;
      x = b;
      n += 1;
    }
    return `<svg width="${w}" height="${tall}" viewBox="0 -2 ${w} ${tall}"><path d="${d}V-2Z"/>${more}</svg>`;
  };
  fit(add(strip, 'sn-drip'), drip(7, 44, 15, 46, 68, true));
  document.querySelectorAll('.cta .btn:not(.ghost), form.brief .btn').forEach((b, i) => {
    b.classList.add('sn-rel');
    const el = add(b, 'sn-drip on-btn');
    el.style.cssText = 'left:20px;right:20px;height:20px';
    fit(el, drip(13 + i * 8, 16, 7, 15, 22, false));
  });

  // ---------- Webs ----------
  const web = (size, seed = 3, rings = [0.24, 0.42, 0.6, 0.78, 0.94]) => {
    const r = seeded(seed);
    const rays = [0, 17, 35, 54, 73, 90].map((a, i) => ((a + (i && i < 5 ? (r() - 0.5) * 8 : 0)) * Math.PI) / 180);
    const len = rays.map(() => size * (0.78 + r() * 0.22));
    const at = (i, q) => `${(Math.cos(rays[i]) * len[i] * q).toFixed(1)} ${(Math.sin(rays[i]) * len[i] * q).toFixed(1)}`;
    const path = (d) => `<path pathLength="1" d="${d}"/>`;
    return `<svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}">${rays.map((_, i) => path(`M0 0L${at(i, 1)}`)).join('')}${rings.map((q) => path(rays.slice(1).map((_, i) => {
      const m = (rays[i] + rays[i + 1]) / 2;
      const c = ((len[i] + len[i + 1]) / 2) * q * 0.8;
      return `${i ? '' : `M${at(i, q)}`}Q${(Math.cos(m) * c).toFixed(1)} ${(Math.sin(m) * c).toFixed(1)} ${at(i + 1, q)}`;
    }).join(''))).join('')}</svg>`;
  };
  // on the videos, the photo and the form
  const spun = [add(reel, 'sn-web on-video', web(104, 5))];
  document.querySelectorAll('.card').forEach((c, i) => {
    const box = c.querySelector('video')?.parentElement || c;
    box.classList.add('sn-rel');
    spun.push(add(box, `sn-web ${c.querySelector('video') ? 'on-video' : ''} ${i % 2 ? 'r' : ''}`, web(66 + (i % 3) * 12, 11 + i * 7)));
  });
  spun.push(...corner('.film-box', 'sn-web on-video r', web(96, 41)), ...corner('.intro-vid', 'sn-web on-video', web(150, 53)), ...corner('form.brief', 'sn-web r', web(120, 61)));
  reveal(spun);
  // big faint ones in the corners of the first screen, behind everything
  const big = (side, size, seed, style) => {
    const el = add(hero, 'sn-bigweb', web(size, seed, [0.18, 0.32, 0.46, 0.6, 0.74, 0.87, 0.98]));
    el.style.cssText = `top:0;${side}:calc(50% - 50vw);${side === 'right' ? 'transform:scaleX(-1);' : ''}${style || ''}`;
  };
  big('left', small.matches ? 130 : 250, 71);
  if (!small.matches) big('right', 210, 83);

  // ---------- Spiders ----------
  const spider = (s = 1) => `<g transform="scale(${s})"><path d="M-4 5C-9-1-13 0-15 5M-5 8c-5-3-9-1-11 4M-5 10c-4 0-7 3-8 8M-3 12c-3 2-4 5-4 8M4 5C9-1 13 0 15 5M5 8c5-3 9-1 11 4M5 10c4 0 7 3 8 8M3 12c3 2 4 5 4 8" fill="none" stroke="currentColor" stroke-width="1.500" stroke-linecap="round"/><ellipse cy="9" rx="6.200" ry="7" fill="currentColor"/><circle cy="1" r="4" fill="currentColor"/><circle cx="-1.500" cy=".500" r="1" fill="#ff3b1f"/><circle cx="1.500" cy=".500" r="1" fill="#ff3b1f"/></g>`;
  const batSit = '<path d="M0 2c-3-4-9-4-13 1 4 0 5 3 6 7 2-2 4-1 7 6 3-7 5-8 7-6 1-4 2-7 6-7-4-5-10-5-13-1l-1.500-3L0 1l-1-2Z" fill="var(--dusk)"/>';
  hangers([[`<g class="sn-spider" id="sn-shy">${spider(1.05)}</g>`, 0.3], [batSit, 0.02], [pumpkin(3, 1.3), 0.62], [`<g class="sn-spider">${spider(0.7)}</g>`, 0.18]]);
  // the first one climbs away when the mouse comes close
  hero.addEventListener('pointermove', (e) => {
    const s = document.getElementById('sn-shy');
    if (!s) return;
    const r = s.getBoundingClientRect();
    s.classList.toggle('shy', Math.abs(e.clientX - r.left - r.width / 2) < 120 && e.clientY < r.bottom + 110);
  });
  // another comes down the margin with you, all the way
  margin((el, w, h) => {
    el.innerHTML = `<svg width="${w}" height="${h}" class="sn-spider"><path stroke="currentColor" stroke-opacity=".45" d=""/><g></g></svg>`;
    const line = el.querySelector('path');
    const body = el.querySelector('g');
    body.innerHTML = `<g class="sn-sway" style="transform-origin:0 0">${spider(1.5)}</g>`;
    const x = w * 0.52;
    return (p) => {
      const y = 30 + p * (h - 120);
      line.setAttribute('d', `M${x} 0V${y.toFixed(1)}`);
      body.setAttribute('transform', `translate(${x} ${(y + 4).toFixed(1)})`);
    };
  });

  // ---------- A black cat walks along the film strip ----------
  const leg = (x, i, far) => `<g transform="translate(${x} 46)"><g class="sn-walk sn-run" style="animation-delay:${(-i * 0.25).toFixed(2)}s"><path d="M0-6c-1 9 1 14 0 25h5" stroke="var(--dusk${far ? '-2' : ''})" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" fill="none"/></g></g>`;
  const cat = `<svg viewBox="0 0 122 70">${leg(39, 1, true)}${leg(84, 2, true)}<g transform="translate(30 36)"><g class="sn-sway"><path d="M2 0C-14-2-22-12-19-24c1-6 6-8 9-5" stroke="var(--dusk)" stroke-width="6" stroke-linecap="round" fill="none"/></g></g><path d="M26 40c0-12 14-13 28-11 12 2 22 0 32-3l10 14c-3 12-14 13-26 12-12 0-20 3-32 2-8-1-12-6-12-14Z" fill="var(--dusk)"/><path d="M84 27c-1-6 0-14 1-18l8 5c4-1 8-1 11 0l8-5c1 5 2 11 1 17-1 8-7 12-14 12-8 0-14-4-15-11Z" fill="var(--dusk)"/><g class="sn-blink" style="transform-origin:0 23px"><ellipse cx="94" cy="23" rx="3" ry="3.600" fill="#ffd84a"/><ellipse cx="106" cy="23" rx="3" ry="3.600" fill="#ffd84a"/><ellipse cx="94.600" cy="23" rx="1" ry="3" fill="#1a1322"/><ellipse cx="106.600" cy="23" rx="1" ry="3" fill="#1a1322"/></g>${leg(34, 0)}${leg(80, 3)}</svg>`;
  run(cat, { ratio: 70 / 122, w: 116, phone: 78, feet: 0.95, sink: 1, fly: 0, ms: 17000, rest: 6000 });

  // ---------- The scenes ----------
  const moon = (r = 38) => `<svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="49" fill="#ffb347" opacity=".22"/><circle cx="50" cy="50" r="${r}" fill="#ffc76b"/><g fill="#eda243"><circle cx="38" cy="42" r="7"/><circle cx="60" cy="60" r="9"/><circle cx="62" cy="34" r="4"/></g></svg>`;
  const witch = `<svg viewBox="0 0 200 118"><path d="M18 86 188 66" stroke="#8a5a34" stroke-width="5" stroke-linecap="round"/><path d="M44 82C28 76 12 76 0 72c4 6 2 8-2 11 5 1 5 4 0 8 6 0 6 3 4 8 12-6 28-8 44-10Z" fill="#c98a45"/><path d="M42 79l3 12" stroke="#6b3fa0" stroke-width="5"/>
    <path d="M92 84C70 88 50 70 28 72c12-8 20-6 26-12-8 0-14-2-22-6 18 0 38-10 58-16Z" fill="var(--dusk-2)"/><path d="M84 36c14-6 28 0 32 14 3 12 4 20 14 26l-6 6c-14 2-28 6-44 4-4-16-4-34 4-50Z" fill="var(--dusk)"/><path d="M124 78c6 2 12 8 14 18h10" stroke="var(--dusk)" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
    <path d="M106 48c10 8 18 16 30 20" stroke="var(--dusk-2)" stroke-width="7" stroke-linecap="round" fill="none"/><circle cx="138" cy="69" r="4.500" fill="#9fcf7a"/>
    <path d="M90 26c-8 6-14 16-24 18 8 2 18 2 26-6Z" fill="#e8650d"/><circle cx="102" cy="28" r="12" fill="#9fcf7a"/><path d="M112 26l9 5-9 3Z" fill="#9fcf7a"/><circle cx="107" cy="25" r="1.500" fill="#1a1322"/><path d="M104 34c3 1 5 0 7-1" stroke="#1a1322" stroke-width="1.500" stroke-linecap="round" fill="none"/>
    <path d="M82 22c8-3 28-6 40-4l-1 4c-12-1-28 1-38 4Z" fill="var(--dusk)"/><path d="M88 21C86 10 78 2 66 0c18-4 36 4 46 18Z" fill="var(--dusk)"/><path d="M88 21l24-3-3-4-22 2Z" fill="#ff8a1f"/></svg>`;
  const stone = (text, kind) => `<svg viewBox="0 0 60 70"><path d="${kind ? 'M22 0h16v14h14v14H38v42H22V28H8V14h14Z' : 'M6 70V28C6 8 18 2 30 2s24 6 24 26v42Z'}" fill="var(--dusk-2)"/><path d="${kind ? 'M22 0h5v70h-5ZM8 14h14v4H8Z' : 'M6 70V28C6 8 18 2 30 2c-12 2-18 10-18 26v42Z'}" fill="var(--dusk)" opacity=".6"/>${text ? `<g fill="#f4effc" font-family="Georgia, serif" text-anchor="middle"><text x="30" y="28" font-size="12" font-weight="700">RIP</text>${text.map((t, i) => `<text x="30" y="${42 + i * 10}" font-size="8.500">${t}</text>`).join('')}</g>` : ''}<path d="M0 70c6-6 10-2 14-4 5-3 8 2 14 0 6-3 10 1 16 0 6-2 10 0 16 4Z" fill="#5d8a4a"/></svg>`;
  const tree = '<svg viewBox="0 0 90 110"><path d="M38 110c4-22 4-34 0-46C32 52 18 50 8 36c10 8 18 9 24 14-2-14-10-20-10-36 6 14 12 18 17 30 2-14-1-24 5-42 1 14-1 26 3 40 6-10 16-12 20-28 3 14-6 22-15 34 10-4 18-4 28-14-6 16-22 18-30 28-5 10-4 26 2 48Z" fill="var(--dusk)"/></svg>';
  const ghost = `<svg viewBox="0 0 60 74"><path d="M30 2C14 2 7 14 7 30v36c4 6 7 0 11 2 4 3 8 5 12 0 4 5 8 3 12 0 4-2 7 4 11-2V30C53 14 46 2 30 2Z" fill="var(--ghost)" stroke="var(--ghost-2)" stroke-width="1.500"/><path d="M7 34C0 34-3 40-2 46c4-2 6-2 9-2M53 34c7 0 10 6 9 12-4-2-6-2-9-2" fill="var(--ghost)" stroke="var(--ghost-2)" stroke-width="1.500"/><g fill="#2a2036"><ellipse cx="22" cy="26" rx="4" ry="5.500"/><ellipse cx="38" cy="26" rx="4" ry="5.500"/><ellipse cx="30" cy="40" rx="5" ry="6.500"/></g><g fill="#f58a1f" opacity=".45"><circle cx="15" cy="35" r="3.500"/><circle cx="45" cy="35" r="3.500"/></g></svg>`;
  const jack = (lit = true) => `<svg viewBox="-20 0 40 36"><g class="${lit ? 'sn-jack' : ''}"><path d="M0 6C0 2 2 0 6 0" stroke="#3f7d3a" stroke-width="3.500" stroke-linecap="round" fill="none"/><ellipse cx="-9" cy="21" rx="10" ry="13" fill="#d5590a"/><ellipse cx="9" cy="21" rx="10" ry="13" fill="#d5590a"/><ellipse cx="-4" cy="21" rx="9" ry="14.500" fill="#ec6f12"/><ellipse cx="4" cy="21" rx="9" ry="14.500" fill="#ec6f12"/><ellipse cy="21" rx="6" ry="15" fill="#fa8a26"/><g transform="translate(0 1) scale(1.500)">${face} fill="#5a2207"/><g class="sn-lit">${face} class="sn-flicker" fill="#ffe27a"/></g></g></g></svg>`;
  const house = '<svg viewBox="0 0 170 130"><g fill="var(--dusk)"><path d="M20 130V62h36v68ZM52 130V46h58v84ZM106 130V72h42v58Z"/><path d="M12 66 38 30l26 36ZM44 50 81 12l37 38ZM100 76l28-28 28 28Z"/><path d="M60 46V6h10v26M36 34V20h4v14ZM126 52V40h4v12Z"/><path d="M38 20l12 4-12 4Z" fill="#ff8a1f"/></g><g class="sn-flicker" fill="#ffb52e"><path d="M31 80a7 7 0 0 1 14 0v14H31ZM62 62a7 7 0 0 1 14 0v14H62ZM86 62a7 7 0 0 1 14 0v14H86Z"/></g><g class="sn-flicker" style="animation-delay:-1.300s" fill="#ffb52e"><path d="M120 88a7 7 0 0 1 14 0v14h-14Z"/><circle cx="81" cy="36" r="5"/></g><path d="M38 73v21M31 84h14M69 55v21M62 66h14M93 55v21M86 66h14M127 81v21M120 92h14" stroke="var(--dusk)" stroke-width="1.800"/><path d="M71 130v-24a10 10 0 0 1 20 0v24Z" fill="#1a1322"/><circle cx="87" cy="118" r="1.500" fill="#ffb52e"/></svg>';
  const fence = '<svg viewBox="0 0 120 34"><path d="M6 34V8l4-6 4 6v26ZM30 34V8l4-6 4 6v26ZM54 34V8l4-6 4 6v26ZM78 34V8l4-6 4 6v26ZM102 34V8l4-6 4 6v26ZM0 14h120v4H0ZM0 25h120v4H0Z" fill="var(--dusk-2)"/></svg>';
  // a web in the corner where a dividing line meets the side of the screen
  const sideWeb = (g, left, size, seed) => {
    const it = g.put(web(size, seed, [0.2, 0.36, 0.52, 0.68, 0.84, 0.97]), { x: left ? 0 : g.W - size * g.s, y: 0, w: size, cls: 'sn-bigweb' });
    it.innerHTML = it.innerHTML.replace(/ width="\d+" height="\d+"/, '');
    it.style.transform = `translateY(100%)${left ? '' : ' scaleX(-1)'}`;
    const lines = [...it.querySelectorAll('path')];
    lines.forEach((l) => { l.style.strokeDasharray = 1; });
    g.on((p) => lines.forEach((l, i) => { l.style.strokeDashoffset = (1 - soft(seg(p, 0.02 + i * 0.02, 0.24 + i * 0.03))).toFixed(3); }));
  };

  // Results to Work: a witch across the moon
  gap(0, (g) => {
    sideWeb(g, false, 230, 91);
    const m = g.put(moon(), { x: g.L + (g.R - g.L) * 0.68, y: -34, w: 124 });
    g.on((p) => { m.style.opacity = soft(seg(p, 0, 0.25)); m.style.transform = `translateY(${(30 - 36 * p).toFixed(1)}px)`; });
    g.ride(witch, { w: 168, y: (t) => 2 + Math.sin(t * 8) * 9, tilt: (t) => -Math.cos(t * 8) * 5 });
  });

  // Work to How I work: a graveyard for the wrong kind of ad, and somebody rising
  gap(1, (g) => {
    sideWeb(g, true, 230, 103);
    const wide = g.R - g.L;
    const spook = g.put(ghost, { x: g.L + wide * (g.s < 1 ? 0.66 : 0.79), y: 0, w: 44 });
    g.on((p) => {
      const t = soft(seg(p, 0.3, 0.6));
      spook.style.opacity = (seg(p, 0.28, 0.4) * 0.95).toFixed(3);
      spook.style.transform = `translate(${(Math.sin(p * 14) * 7).toFixed(1)}px, ${(-t * 58 * g.s + 20 * g.s).toFixed(1)}px)`;
    });
    const row = g.s < 1
      ? [[tree, 0, 62], [stone(['slow', 'intros']), 0.26, 46], [stone(null, 1), 0.47, 34], [stone(['weak', 'hooks']), 0.65, 46], [jack(), 0.86, 30]]
      : [[tree, 0, 82], [stone(['slow', 'intros']), 0.1, 52], [stone(null, 1), 0.17, 38], [jack(), 0.22, 30], [stone(null), 0.7, 42], [stone(['weak', 'hooks']), 0.785, 54], [stone(null, 1), 0.86, 36], [tree, 0.93, 78]];
    row.forEach(([art, x, w], i) => grow(g, art, { x: g.L + x * wide, w }, 0.05 + i * 0.02, 0.26 + i * 0.02));
  });

  // How I work to What I make: pumpkins roll in and light up one after the other
  gap(2, (g) => {
    const n = g.s < 1 ? 5 : 9;
    for (let i = 0; i < n; i += 1) {
      const w = [34, 46, 30, 52, 38][i % 5];
      const x = g.L + ((i + 0.5) / n) * (g.R - g.L) - (w * g.s) / 2;
      const it = g.put(jack(), { x, w });
      it.style.transformOrigin = '50% 58%';
      const lit = it.querySelector('.sn-lit');
      const glow = it.querySelector('.sn-jack');
      const t0 = 0.04 + i * 0.028;
      g.on((p) => {
        const t = 1 - soft(seg(p, t0, t0 + 0.24));
        it.style.transform = `translateX(${(-t * (x + 80)).toFixed(1)}px) rotate(${(-t * 560).toFixed(0)}deg)`;
        const on = seg(p, t0 + 0.26, t0 + 0.29);
        lit.style.opacity = on;
        glow.classList.toggle('sn-jack', on > 0.5);
      });
    }
  });

  // What I make to About: ghosts and bats on a line
  const boo = (s) => `<g transform="translate(${-15 * s} -1) scale(${0.5 * s})">${ghost.replace(/<\/?svg[^>]*>/g, '')}</g>`;
  gap(3, (g) => {
    sideWeb(g, true, 200, 127);
    hangLine(g, (i) => (i % 2 ? `<g transform="scale(${1.25 * g.s})">${batSit}</g>` : boo(g.s)), { span: g.s < 1 ? 342 : 290, sag: 13, h: 70, skip: underHat(g) });
  });

  // About to Contact: ghosts float by
  gap(4, (g) => {
    sideWeb(g, false, 230, 139);
    [[52, 0, 0], [38, 0.09, 12], [46, 0.17, -4]].forEach(([w, late, high], i) => g.ride(ghost, {
      w, dir: -1, from: 0.08 + late, to: 0.84 + late, y: (t) => 8 + high + Math.sin(t * 13 + i * 2) * 11, tilt: (t) => Math.sin(t * 9 + i) * 7,
    }));
  });

  // Above the footer: the house
  gap(5, (g) => {
    const wide = g.R - g.L;
    const at = g.s < 1 ? 0.5 : 0.2;
    const m = g.put(moon(), { x: g.L + wide * at + 40 * g.s, y: 34, w: 104 });
    g.on((p) => { m.style.opacity = soft(seg(p, 0.05, 0.5)); });
    const row = g.s < 1
      ? [[tree, 0, 64], [fence, 0.18, 110], [house, 0.42, 150], [jack(), 0.86, 34]]
      : [[tree, 0, 84], [stone(null), 0.075, 38], [fence, 0.115, 104], [house, 0.2, 158], [fence, 0.34, 104], [jack(), 0.315, 32], [tree, 0.425, 58], [stone(null, 1), 0.62, 34], [jack(), 0.66, 40], [jack(), 0.705, 28], [tree, 0.75, 74], [fence, 0.83, 104], [stone(null), 0.93, 40], [jack(), 0.97, 34]];
    row.forEach(([art, x, w], i) => grow(g, art, { x: g.L + x * wide, w }, 0.02 + i * 0.012, 0.18 + i * 0.012));
  });

  // ---------- The sky: fog along the bottom, bats that scatter from the mouse and when you scroll, and eyes in the dark ----------
  sky((s) => {
    const fog = document.createElement('canvas');
    fog.width = 256; fog.height = 128;
    const f = fog.getContext('2d');
    const tint = (color) => {
      f.clearRect(0, 0, 256, 128);
      const gr = f.createRadialGradient(128, 64, 4, 128, 64, 64);
      gr.addColorStop(0, color); gr.addColorStop(1, 'transparent');
      f.setTransform(2, 0, 0, 1, -128, 0); f.fillStyle = gr; f.fillRect(0, 0, 256, 128); f.setTransform(1, 0, 0, 1, 0, 0);
    };
    let was = null;
    const banks = Array.from({ length: small.matches ? 4 : 7 }, (_, i) => ({ x: rnd(-200, s.w), y: rnd(0.8, 1.02), w: rnd(480, 860), v: rnd(7, 18) * (i % 2 ? 1 : -1) }));
    const bat = (first) => {
      const dir = Math.random() < 0.5 ? 1 : -1;
      const z = Math.random();
      return { dir, x: first ? rnd(0, s.w) : (dir > 0 ? -60 : s.w + 60), y: rnd(0.1, 0.8) * s.h, size: 13 + z * 19, v: 45 + z * 60, ph: rnd(0, 6.3), wait: first ? 0 : rnd(0, 4), see: undefined, dy: 0 };
    };
    const bats = Array.from({ length: small.matches ? 5 : 10 }, () => bat(true));
    const eyes = Array.from({ length: small.matches ? 0 : 5 }, (_, i) => ({ t: -i * 2.3, x: 0, y: 0 }));
    let rush = 0;
    let top = scrollY;
    return (dt) => {
      const { c } = s;
      const dark = isDark();
      if (was !== dark) { was = dark; tint(dark ? 'rgba(170,140,215,.5)' : 'rgba(150,130,180,.55)'); }
      rush += (Math.min(5, Math.abs(s.top - top) / 14) - rush) * Math.min(1, dt * 3);
      top = s.top;
      c.globalAlpha = dark ? 0.2 : 0.26;
      for (const b of banks) {
        b.x += b.v * dt;
        if (b.x > s.w + 60) b.x = -b.w; else if (b.x < -b.w - 60) b.x = s.w;
        c.drawImage(fog, b.x, b.y * s.h - 120, b.w, 240);
      }
      if (dark) {
        for (const e of eyes) {
          e.t += dt;
          if (e.t < 0) continue;
          if (!e.x || e.t > 6) {
            const side = Math.max(30, (s.w - 1152) / 2 - 26);
            Object.assign(e, { t: e.x ? -rnd(1, 7) : 0, x: Math.random() < 0.5 ? rnd(20, side) : s.w - rnd(20, side) - 20, y: rnd(0.2, 0.85) * s.h });
            if (e.t < 0) continue;
          }
          const open = Math.min(1, e.t * 3, (6 - e.t) * 3) * (e.t % 2.4 < 0.12 ? 0.1 : 1);
          c.globalAlpha = 0.85;
          c.fillStyle = '#ffcf4a';
          c.beginPath(); c.ellipse(e.x, e.y, 4.500, 3.200 * open, 0.25, 0, 6.3); c.ellipse(e.x + 15, e.y, 4.500, 3.200 * open, -0.25, 0, 6.3); c.fill();
          c.fillStyle = '#0f1012';
          c.beginPath(); c.ellipse(e.x, e.y, 1.200, 2.900 * open, 0, 0, 6.3); c.ellipse(e.x + 15, e.y, 1.200, 2.900 * open, 0, 0, 6.3); c.fill();
        }
      }
      c.fillStyle = dark ? '#7d68a0' : '#5b4a72';
      for (const b of bats) {
        if (b.wait > 0) { b.wait -= dt; continue; }
        b.x += b.dir * b.v * dt * (1 + rush);
        const near = Math.hypot(b.x - s.mx, b.y - s.my);
        b.dy += ((near < 150 ? Math.sign(b.y - s.my || 1) * 130 : 0) - b.dy) * Math.min(1, dt * 4);
        b.y += b.dy * dt;
        if (b.x < -80 || b.x > s.w + 80) { Object.assign(b, bat(false)); continue; }
        const flap = Math.sin(s.t * (11 + rush * 2) + b.ph) * 0.8 + 0.25;
        c.save();
        c.globalAlpha = s.see(b, b.x, b.y, dt) * (0.4 + b.size / 60);
        c.translate(b.x, b.y + Math.sin(s.t * 1.3 + b.ph) * 26 - flap * 3);
        c.rotate(b.dir * 0.08);
        c.scale(b.size, b.size);
        c.beginPath();
        for (const q of [-1, 1]) {
          c.moveTo(0, -0.1);
          c.quadraticCurveTo(q * 0.45, -0.1 - 0.5 * flap, q * 1.15, -0.45 * flap);
          c.quadraticCurveTo(q * 0.86, -0.12 * flap, q * 0.8, 0.26 - 0.2 * flap);
          c.quadraticCurveTo(q * 0.6, 0.04 - 0.1 * flap, q * 0.44, 0.28 - 0.08 * flap);
          c.quadraticCurveTo(q * 0.26, 0.08, 0, 0.34);
          c.moveTo(q * 0.02, -0.2);
          c.lineTo(q * 0.13, -0.42);
          c.lineTo(q * 0.16, -0.12);
        }
        c.ellipse(0, 0.02, 0.15, 0.3, 0, 0, 6.3);
        c.fill();
        c.restore();
      }
    };
  });
}
