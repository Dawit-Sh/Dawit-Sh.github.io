// Lunar New Year: a dragon chases its pearl past the sections, plum blossom opens along the lines, lanterns go up at night
export default function lunar(k) {
  const { add, fit, gap, sky, garland, corner, run, grow, hangLine, underHat, hangers, hills, seeded, rnd, seg, soft, back, clamp, isDark, small, strip } = k;
  add(document.body, 'sn-mood');
  const now = new Date();
  const year = now.getFullYear() + (now.getMonth() >= 6 ? 1 : 0);
  const [sign, animal] = [['鼠', 'Rat'], ['牛', 'Ox'], ['虎', 'Tiger'], ['兔', 'Rabbit'], ['龙', 'Dragon'], ['蛇', 'Snake'], ['马', 'Horse'], ['羊', 'Goat'], ['猴', 'Monkey'], ['鸡', 'Rooster'], ['狗', 'Dog'], ['猪', 'Pig']][(year - 4) % 12];

  // ---------- Lanterns ----------
  const lantern = (i = 0, s = 1) => `<g transform="scale(${s})"><circle class="sn-glow" cy="15" r="22" fill="#ff5a2e" style="animation-delay:${(-(i * 1.31) % 3.2).toFixed(2)}s"/><rect x="-5" y="1" width="10" height="4" rx="1" fill="var(--gold)"/><ellipse cy="15" rx="14" ry="11" fill="#d9230c"/><ellipse cy="15" rx="8.500" ry="11" fill="#ef4526"/><ellipse cy="15" rx="3" ry="11" fill="#ff7350"/><rect x="-5" y="25" width="10" height="3.500" rx="1" fill="var(--gold)"/><path d="M0 28v5M-2 33v10M0 33v12M2 33v10" stroke="var(--gold)" stroke-width="1.400" stroke-linecap="round"/><circle cy="32" r="2" fill="#d9230c"/></g>`;
  const card = (text, s = 1) => `<g transform="scale(${s})"><path d="M0 0 17 17 0 34-17 17Z" fill="#d9230c" stroke="var(--gold)" stroke-width="2"/><text class="sn-han" y="24" font-size="19" text-anchor="middle" fill="var(--gold)">${text}</text></g>`;
  const petals = (s, c = '#ff9db4', d = '#f0708f') => `<g transform="scale(${s})">${[0, 72, 144, 216, 288].map((a) => `<path d="M0-1C-6-4-6-12 0-13 6-12 6-4 0-1Z" transform="rotate(${a})" fill="${c}" stroke="${d}" stroke-width=".7"/>`).join('')}${[36, 108, 180, 252, 324].map((a) => `<path d="M0 0v-6" transform="rotate(${a})" stroke="var(--gold)" stroke-width="1"/>`).join('')}<circle r="2.200" fill="var(--gold)"/></g>`;
  garland((i) => lantern(i, small.matches ? 0.78 : 0.95), { per: 3, span: 230, sag: 17, h: 76 });
  hangers([[lantern(1, 1.25), 0.36], [card('福', 1.05), 0], [lantern(4, 0.95), 0.66], [card('春', 0.8), 0.24]]);

  // a sprig of blossom on the corner of the two photos
  const sprig = (r) => `<svg viewBox="0 0 120 120"><path d="M2 60C22 52 30 30 60 26c16-2 30-8 44-20M34 42c6 14 4 24-2 36M66 25c10 6 16 14 18 26" stroke="var(--bark)" stroke-width="${r}" stroke-linecap="round" fill="none"/>${[[14, 55, 1.1], [38, 36, 1.35], [62, 25, 1.2], [84, 18, 0.95], [102, 7, 1.1], [32, 74, 1], [84, 50, 1.05], [36, 58, 0.75]].map(([x, y, s]) => `<g transform="translate(${x} ${y}) rotate(${x * 3})">${petals(s)}</g>`).join('')}</svg>`;
  k.wear(`<svg viewBox="-14 -14 28 28">${petals(1)}</svg>`, sprig(4), { w: 56, x: -16, y: -17 });
  corner('.intro-vid', 'sn-sprig', sprig(3.4)).forEach((el) => { el.style.cssText = 'width:120px;right:-14px;top:-34px;transform:scaleX(-1);z-index:1'; });

  // ---------- Firecrackers hang from under the film strip ----------
  fit(add(strip, 'sn-streamers'), (w) => {
    const r = seeded(29);
    let out = '';
    const every = small.matches ? 74 : 104;
    for (let x = every * 0.4; x < w; x += every) {
      const n = 3 + Math.floor(r() * 3);
      let one = `<path d="M0 0v${6 + n * 9}" stroke="var(--gold-2)" stroke-width="1.500"/>`;
      for (let i = 0; i < n; i += 1) one += [-1, 1].map((d) => `<g transform="translate(${d * 1.5} ${7 + i * 9}) rotate(${d * -38})"><rect x="-2.800" width="5.600" height="13" rx="1.400" fill="#c21a08"/><rect x="-2.800" y="1.500" width="5.600" height="2.400" fill="var(--gold)"/><rect x="-2.800" y="9.500" width="5.600" height="1.800" fill="var(--gold)"/></g>`).join('');
      one += `<g class="sn-flicker" style="animation-delay:${(-r() * 2.8).toFixed(2)}s" transform="translate(0 ${12 + n * 9})">${[0, 45, 90, 135].map((a) => `<path d="M0-6V6" transform="rotate(${a})" stroke="var(--gold)" stroke-width="1.600" stroke-linecap="round"/>`).join('')}</g>`;
      out += `<g transform="translate(${x.toFixed(1)} 0)"><g class="sn-swing" style="animation-delay:${(-r() * 4).toFixed(2)}s">${one}</g></g>`;
    }
    return `<svg width="${w}" height="66">${out}</svg>`;
  });

  // ---------- The dragon, facing right, chasing the pearl ----------
  const parts = 21;
  const wave = (i, art) => `<g class="sn-wave" style="animation-delay:${(-3 - i * 0.16).toFixed(2)}s">${art}</g>`;
  let body = '';
  for (let i = 0; i < parts; i += 1) {
    const x = 18 + i * 13.5;
    const r = i < 5 ? 4 + i * 2.1 : i > parts - 4 ? 12 : 14 - Math.abs(i - 11) * 0.12;
    const legs = i === 7 || i === 15 ? `<path d="M0 ${r - 2}c-3 6-1 9 4 11M4 ${r + 9}l5-2M4 ${r + 9}l5 2M4 ${r + 9}l2 4" stroke="var(--gold)" stroke-width="3" stroke-linecap="round" fill="none"/>` : '';
    const tail = i ? '' : '<path d="M2 0C-10-10-16-8-20-14c0 8 4 10 2 14 2 4-2 6-2 14 4-6 10-4 22-14Z" fill="var(--gold)"/>';
    body += wave(parts - i, `<g transform="translate(${x} 52)">${tail}${legs}<path d="M${-r * 0.7} ${-r * 0.6}Q${-r * 0.5} ${-r * 1.75} ${-r * 0.9} ${-r * 1.95} ${r * 0.5} ${-r * 1.7} ${r * 0.7} ${-r * 0.6}Z" fill="var(--gold)"/><circle r="${r}" fill="${i % 2 ? '#d9230c' : '#c21a08'}"/><path d="M${-r * 0.75} ${-r * 0.1}a${r * 0.8} ${r * 0.8} 0 0 1 ${r * 1.5} 0" stroke="#ff7a55" stroke-width="1.600" fill="none"/><path d="M${-r * 0.8} ${r * 0.55}Q0 ${r * 1.35} ${r * 0.8} ${r * 0.55} 0 ${r * 0.85} ${-r * 0.8} ${r * 0.55}Z" fill="#ffd98a"/></g>`);
  }
  const head = `<g transform="translate(304 48)"><path d="M-6-14c-12-6-22-4-30-12 4 10 2 14-6 16 8 4 8 8 2 14 10-2 18 2 34 2Z" fill="var(--gold)"/><path d="M-2-14C-6-26-14-30-20-40M-10-26c-6-1-10-2-14-1M8-14C6-26 0-32-2-44M4-30c-6-3-8-5-14-5" stroke="var(--gold-2)" stroke-width="3.600" stroke-linecap="round" fill="none"/>
    <path d="M-14-8C-10-20 8-22 18-15c8 1 16 1 22 5 5 3 4 9-1 10-10 1-18 2-24 5 7 2 14 3 20 3 4 1 3 6-1 7-14 4-34 5-44-3-6-5-7-13-4-20Z" fill="#d9230c"/><path d="M12 5c7 2 14 3 20 3l-2 5C20 15 8 13 4 9Z" fill="#7d0f04"/><path d="m18 5 2 4 3-3M26 4l1 4 3-3" fill="#fff"/><circle cx="37" cy="-8" r="2" fill="#7d0f04"/><circle cx="12" cy="-12" r="5" fill="#fff"/><circle cx="13.500" cy="-12" r="2.400" fill="#1c120c"/><path d="M5-18c5-4 10-3 13 0" stroke="var(--gold)" stroke-width="3" stroke-linecap="round" fill="none"/>
    <path class="sn-sway" d="M36-4C48-8 52-2 60-8" stroke="var(--gold)" stroke-width="2" stroke-linecap="round" fill="none" style="transform-origin:36px -4px"/><path d="M8 14c-2 6-6 8-6 14 4-2 5-3 6-6 1 3 3 5 6 6-1-6-1-9 1-13Z" fill="var(--gold)"/></g>`;
  const pearl = '<g transform="translate(384 44)"><g class="sn-bob"><circle r="17" fill="var(--gold)" opacity=".28" class="sn-flicker"/><circle r="9.500" fill="var(--gold)"/><circle cx="-3" cy="-3" r="3" fill="#fff" opacity=".85"/><path d="M-10 6c-6 1-8 5-14 4M-11 0c-6-1-8 1-13-1" stroke="#ff7a3c" stroke-width="2.400" stroke-linecap="round" fill="none"/></g></g>';
  const dragon = `<svg viewBox="0 0 402 100">${body}${wave(0, head)}${pearl}</svg>`;
  run(dragon, { ratio: 100 / 402, w: 350, phone: 215, feet: 0.82, sink: 2, ms: 12500 });

  // ---------- The scenes ----------
  const coin = '<svg viewBox="0 0 34 34"><circle cx="17" cy="17" r="16" fill="var(--gold)" stroke="var(--gold-2)" stroke-width="1.500"/><circle cx="17" cy="17" r="12.500" fill="none" stroke="var(--gold-2)"/><path d="M12.500 12.500h9v9h-9Z" fill="var(--bg)" stroke="var(--gold-2)" stroke-width="1.500"/><path d="M17 5v4M17 25v4M5 17h4M25 17h4" stroke="var(--gold-2)" stroke-width="2"/></svg>';
  // Results to Work: the dragon
  gap(0, (g) => {
    g.ride(dragon, { w: 380, y: (t) => 14 + Math.sin(t * 7) * 10, tilt: (t) => -Math.cos(t * 7) * 3 });
  });

  // Work to How I work: whose year it is, cut out of paper, and lucky coins rolling in
  gap(1, (g) => {
    const mid = g.L + (g.R - g.L) * (g.s < 1 ? 0.24 : 0.5);
    const cut = `<svg viewBox="-60 -60 120 120"><g class="sn-rim">${Array.from({ length: 16 }, (_, i) => `<path d="M0-58C-8-54-9-46 0-42 9-46 8-54 0-58Z" transform="rotate(${i * 22.5})" fill="#d9230c"/>`).join('')}<circle r="46" fill="#d9230c"/><circle r="41" fill="none" stroke="var(--gold)" stroke-width="1.500" stroke-dasharray="2 4"/>${Array.from({ length: 8 }, (_, i) => `<g transform="rotate(${i * 45}) translate(0 -35) scale(.42)">${petals(1, '#ffd98a', '#e0a020')}</g>`).join('')}</g><text class="sn-han" y="19" font-size="54" text-anchor="middle" fill="var(--gold)">${sign}</text></svg>`;
    const seal = g.put(cut, { x: mid - 47 * g.s, y: 4, w: 94 });
    const rim = seal.querySelector('.sn-rim');
    g.on((p) => {
      seal.style.opacity = soft(seg(p, 0.04, 0.16));
      seal.style.transform = `scale(${back(seg(p, 0.04, 0.32)).toFixed(3)})`;
      rim.setAttribute('transform', `rotate(${(p * 160).toFixed(1)})`);
    });
    const label = g.put(`<svg viewBox="0 0 170 24"><text x="0" y="17" font-size="15" font-weight="600" fill="var(--hi)">Year of the ${animal}</text></svg>`, { x: mid + 62 * g.s, y: 38, w: g.s < 1 ? 220 : 170 });
    g.on((p) => { label.style.opacity = soft(seg(p, 0.26, 0.42)); });
    const xs = g.s < 1 ? [0.62, 0.76, 0.9] : [0.04, 0.12, 0.2, 0.8, 0.88, 0.96];
    xs.forEach((q, i) => {
      const x = g.L + (g.R - g.L) * q - 13 * g.s;
      const it = g.put(coin, { x, w: 26 + (i % 2) * 6 });
      const from = q < 0.5 ? -x - 60 : g.W - x + 30;
      g.on((p) => { const t = 1 - soft(seg(p, 0.06 + i * 0.02, 0.4 + i * 0.02)); it.style.transform = `translateX(${(from * t).toFixed(1)}px) rotate(${(from * t * 3.6).toFixed(0)}deg)`; });
    });
  });

  // How I work to What I make: a branch grows along the line from each side, then its flowers open
  gap(2, (g) => {
    const len = g.s < 1 ? 250 : 430;
    [1, -1].forEach((d) => {
      if (g.s < 1 && d < 0) return;
      const r = seeded(d > 0 ? 41 : 67);
      let main = 'M0 82';
      const twigs = [];
      const spots = [];
      let x = 0;
      let y = 82;
      while (x < len - 40) {
        const nx = x + 34 + r() * 26;
        const ny = clamp(y - 9 + r() * 13, 40, 88);
        main += `Q${(x + 16).toFixed(1)} ${(y + 6 - r() * 12).toFixed(1)} ${nx.toFixed(1)} ${ny.toFixed(1)}`;
        const up = r() < 0.72 ? -1 : 1;
        const tx = nx + 14 + r() * 22;
        const ty = ny + up * (16 + r() * 22);
        twigs.push([`M${nx.toFixed(1)} ${ny.toFixed(1)}Q${(nx + 4).toFixed(1)} ${(ny + up * 14).toFixed(1)} ${tx.toFixed(1)} ${ty.toFixed(1)}`, nx / len]);
        spots.push([nx, ny, 0.8 + r() * 0.5, nx / len], [tx, ty, 0.9 + r() * 0.6, tx / len], [(nx + tx) / 2 + 2, (ny + ty) / 2, 0.55 + r() * 0.4, tx / len]);
        x = nx; y = ny;
      }
      const it = g.put(`<svg viewBox="0 0 ${len} 120" ${d < 0 ? 'style="transform:scaleX(-1)"' : ''} fill="none" stroke="var(--bark)" stroke-linecap="round"><path pathLength="1" class="sn-w" data-a="0" d="${main}" stroke-width="5"/>${twigs.map(([q, a]) => `<path pathLength="1" class="sn-w" data-a="${a.toFixed(2)}" d="${q}" stroke-width="2.600"/>`).join('')}${spots.map(([a, b, s, t]) => `<g transform="translate(${a.toFixed(1)} ${b.toFixed(1)}) rotate(${(a * 7) % 72})"><g class="sn-f" data-a="${t.toFixed(2)}" stroke="none">${petals(s)}</g></g>`).join('')}</svg>`, { x: d > 0 ? 0 : g.W - len * g.s, y: -42, w: len });
      const wood = [...it.querySelectorAll('.sn-w')];
      const buds = [...it.querySelectorAll('.sn-f')];
      wood.forEach((q) => { q.style.strokeDasharray = '1 1.1'; });
      g.on((p) => {
        wood.forEach((q, i) => { const a = +q.dataset.a; q.style.strokeDashoffset = (1.02 - 1.02 * (i ? soft(seg(p, 0.06 + a * 0.3, 0.14 + a * 0.3)) : seg(p, 0.02, 0.36))).toFixed(3); });
        buds.forEach((q) => { const a = +q.dataset.a; q.setAttribute('transform', `scale(${back(seg(p, 0.14 + a * 0.3, 0.26 + a * 0.32)).toFixed(3)})`); });
      });
    });
  });

  // What I make to About
  gap(3, (g) => hangLine(g, (i) => (i % 2 ? card(['福', '春', '吉', '喜'][(i >> 1) % 4], 0.86 * g.s) : lantern(i, 0.92 * g.s)), { span: g.s < 1 ? 342 : 290, sag: 12, h: 76, skip: underHat(g) }));

  // About to Contact: the dragon on its way back
  gap(4, (g) => g.ride(dragon, { w: 380, dir: -1, y: (t) => 6 + Math.sin(t * 8) * 9, tilt: (t) => Math.cos(t * 8) * 3 }));

  // Above the footer: hills, a pagoda and lanterns
  gap(5, (g) => {
    const wide = g.R - g.L;
    const W = wide / g.s;
    const land = g.put(`<svg viewBox="0 0 ${W.toFixed(0)} 110"><path d="${hills(3, W, 110, 40, 92, 104)}" fill="var(--hill)"/><path d="${hills(17, W, 110, 14, 52, 82)}" fill="var(--hill-2)"/></svg>`, { x: g.L, w: W });
    land.style.transformOrigin = '50% 100%';
    g.on((p) => { land.style.transform = `scaleY(${soft(seg(p, 0, 0.35)).toFixed(3)})`; });
    const tier = (y, w) => `<path d="M${50 - w / 2 + 7} ${y}h${w - 14}v17h-${w - 14}Z" fill="#8f1d10"/><path d="M${50 - w * 0.12} ${y + 4}h${w * 0.24}v13h-${w * 0.24}Z" fill="#ffcf6b" class="sn-flicker"/><path d="M${50 - w / 2 - 7} ${y + 2}Q${50 - w / 2 + 4} ${y - 2} ${50 - w * 0.3} ${y - 11}h${w * 0.6}Q${50 + w / 2 - 4} ${y - 2} ${50 + w / 2 + 7} ${y + 2}Z" fill="#d9230c"/><path d="M${50 - w / 2 - 7} ${y + 2}h${w + 14}" stroke="var(--gold)" stroke-width="2" stroke-linecap="round"/>`;
    const pagoda = `<svg viewBox="0 0 100 130"><path d="M50 18V2" stroke="var(--gold)" stroke-width="2.500" stroke-linecap="round"/><circle cx="50" cy="8" r="3.500" fill="var(--gold)"/>${tier(108, 78)}${tier(80, 64)}${tier(54, 50)}${tier(30, 36)}<path d="M8 124h84v6H8Z" fill="var(--bark)"/></svg>`;
    grow(g, pagoda, { x: g.L + wide * (g.s < 1 ? 0.56 : 0.24), w: g.s < 1 ? 74 : 100 }, 0.1, 0.4);
    if (g.s === 1) grow(g, pagoda, { x: g.L + wide * 0.87, w: 62 }, 0.16, 0.46);
    (g.s < 1 ? [0.1, 0.28, 0.42] : [0.05, 0.13, 0.4, 0.62, 0.72, 0.8]).forEach((q, i) => grow(g, `<svg viewBox="-20 -2 40 62"><path d="M-14 0H4M0 0v4M-14 0v60" stroke="var(--bark)" stroke-width="3" stroke-linecap="round" fill="none"/><g transform="translate(0 4)">${lantern(i, 0.95)}</g></svg>`, { x: g.L + wide * q, w: 32 }, 0.2 + i * 0.03, 0.46 + i * 0.03));
  });

  // ---------- The sky: plum petals by day, and paper lanterns rising at night ----------
  sky((s) => {
    const drop = (y) => ({ x: rnd(0, s.w), y, r: rnd(3, 6.5), v: rnd(20, 46), sway: rnd(16, 44), ph: rnd(0, 6.3), a: rnd(0, 6.3), sp: rnd(-1.4, 1.4), px: 0, see: undefined });
    const flakes = Array.from({ length: small.matches ? 16 : 34 }, () => drop(rnd(-40, s.h)));
    const lamp = (y) => { const z = rnd(0.4, 1); return { x: rnd(0, s.w), y, z, v: 12 + z * 22, ph: rnd(0, 6.3), see: undefined }; };
    const lamps = Array.from({ length: small.matches ? 7 : 15 }, () => lamp(rnd(0, s.h)));
    let top = scrollY;
    return (dt) => {
      const { c } = s;
      const dark = isDark();
      const slid = clamp(s.top - top, -200, 200);
      top = s.top;
      if (dark) {
        for (const l of lamps) {
          l.y -= l.v * dt + slid * l.z * 0.2;
          if (l.y < -50) Object.assign(l, lamp(s.h + 40)); else if (l.y > s.h + 60) Object.assign(l, lamp(-40));
          const x = l.x + Math.sin(s.t * 0.4 + l.ph) * 16;
          const see = s.see(l, x, l.y, dt);
          const u = 11 * l.z;
          const gl = c.createRadialGradient(x, l.y, 0, x, l.y, u * 3.4);
          gl.addColorStop(0, 'rgba(255,150,60,.5)'); gl.addColorStop(1, 'rgba(255,120,40,0)');
          c.globalAlpha = see * (0.75 + Math.sin(s.t * 3 + l.ph) * 0.15); c.fillStyle = gl;
          c.fillRect(x - u * 3.4, l.y - u * 3.4, u * 6.8, u * 6.8);
          c.globalAlpha = see * 0.95; c.fillStyle = '#ff9a45';
          c.beginPath(); c.moveTo(x - u * 0.62, l.y + u); c.quadraticCurveTo(x - u * 1.25, l.y - u * 0.7, x - u * 0.5, l.y - u * 1.1); c.quadraticCurveTo(x, l.y - u * 1.35, x + u * 0.5, l.y - u * 1.1); c.quadraticCurveTo(x + u * 1.25, l.y - u * 0.7, x + u * 0.62, l.y + u); c.fill();
          c.fillStyle = '#ffe2a6'; c.beginPath(); c.ellipse(x, l.y + u * 0.55, u * 0.42, u * 0.5, 0, 0, 6.3); c.fill();
        }
      }
      c.fillStyle = dark ? '#ff8aa6' : '#ff9db4';
      const n = dark ? flakes.length / 3 : flakes.length;
      for (let i = 0; i < n; i += 1) {
        const f = flakes[i];
        f.y += f.v * dt - slid * (0.1 + f.r * 0.04);
        f.a += f.sp * dt;
        const x = f.x + Math.sin(s.t * 0.7 + f.ph) * f.sway + f.px;
        const dx = x - s.mx;
        const d = Math.hypot(dx, f.y - s.my);
        f.px += ((d < 130 ? (1 - d / 130) * Math.sign(dx || 1) * 80 : 0) - f.px) * Math.min(1, dt * 3);
        if (f.y > s.h + 12) Object.assign(f, drop(-12)); else if (f.y < -60) Object.assign(f, drop(s.h + 8));
        c.globalAlpha = s.see(f, x, f.y, dt) * 0.85;
        c.save(); c.translate(x, f.y); c.rotate(f.a); c.scale(1, 0.55 + 0.4 * Math.cos(f.a * 1.6));
        c.beginPath(); c.moveTo(0, -f.r); c.bezierCurveTo(f.r * 1.1, -f.r * 0.6, f.r * 0.7, f.r, 0, f.r); c.bezierCurveTo(-f.r * 0.7, f.r, -f.r * 1.1, -f.r * 0.6, 0, -f.r); c.fill(); c.restore();
      }
    };
  });
}
