// Black Friday week, to Cyber Monday: parcels on belts, carts in a hurry, and a receipt that prints as you scroll
export default function blackfriday(k) {
  const { add, fit, gap, margin, sky, garland, run, grow, hangLine, hangers, seeded, rnd, seg, soft, back, clamp, isDark, small, strip } = k;
  add(document.body, 'sn-mood');

  // ---------- Price tags (nobody's face wears one: tags are for things) ----------
  const bars = (w, h, seed = 3) => { const r = seeded(seed); let d = ''; for (let x = 0; x < w;) { const b = 0.8 + Math.floor(r() * 3) * 0.8; d += `M${x.toFixed(1)} 0h${b}v${h}h-${b}Z`; x += b + 0.9 + r() * 1.6; } return d; };
  const tag = (fill, ink, mark, s = 1) => `<g transform="scale(${s})"><path d="M0-1v7" stroke="var(--cord)" stroke-width="1.200"/><path d="M-5 4h10l7 8v22c0 2-1 3-3 3H-9c-2 0-3-1-3-3V12Z" fill="${fill}" stroke="#000" stroke-opacity=".12"/><circle cy="9.500" r="2.300" fill="var(--bg)" stroke="${ink}" stroke-opacity=".4"/>${mark === 'code' ? `<path d="${bars(16, 13)}" transform="translate(-8 17)" fill="${ink}"/>` : `<text y="30" text-anchor="middle" font-size="${mark.length > 1 ? 9.5 : 17}" font-weight="700" fill="${ink}">${mark}</text>`}</g>`;
  const looks = [['var(--ink)', 'var(--bg)', '%'], ['#ff3b1f', '#fff', '%'], ['#ffc93c', '#17181b', 'code'], ['var(--sheet)', '#17181b', 'code']];
  garland((i) => tag(...looks[i % 4], 0.92), { per: 4, span: 200, sag: 16, h: 72 });
  hangers([[tag('#ff3b1f', '#fff', '%', 1.6), 0.34], [tag('#ffc93c', '#17181b', 'code', 1.15), 0.02], [tag('var(--ink)', 'var(--bg)', '%', 1.3), 0.6], [tag('var(--sheet)', '#17181b', 'code', 1), 0.16]]);
  fit(add(strip, 'sn-streamers'), (w) => {
    const r = seeded(43);
    let out = '';
    for (let x = 34; x < w - 16; x += 62 + r() * 60) out += `<g transform="translate(${x.toFixed(1)} 0)"><g class="sn-swing" style="animation-delay:${(-r() * 4).toFixed(2)}s">${tag(...looks[Math.floor(r() * 4)], 0.7 + r() * 0.35)}</g></g>`;
    return `<svg width="${w}" height="66">${out}</svg>`;
  });

  // ---------- Parcels, a cart, a van ----------
  const box = (w, h, tone = 0, extra = '') => { const [a, b, t] = [['#d8a467', '#c18c4d', '#f0d3a4'], ['#c98f52', '#b0773a', '#ffc93c'], ['#e2b57c', '#cc9b5e', '#ff3b1f']][tone % 3]; return `<path d="M0 0h${w}v${h}H0Z" fill="${a}"/><path d="M0 0h${w}v${Math.min(6, h * 0.2)}H0Z" fill="${b}" opacity=".55"/><path d="M${w * 0.42} 0h${w * 0.16}v${h}h-${w * 0.16}Z" fill="${t}" opacity=".85"/><path d="M${w * 0.07} ${h * 0.58}h${w * 0.27}v${h * 0.3}h-${w * 0.27}Z" fill="#fff"/><path d="M${w * 0.1} ${h * 0.67}h${w * 0.2}M${w * 0.1} ${h * 0.78}h${w * 0.13}" stroke="#17181b" stroke-width="1.200"/>${extra}`; };
  const parcel = (w, h, tone, extra) => `<svg viewBox="0 0 ${w} ${h}">${box(w, h, tone, extra)}</svg>`;
  const wheel = (x, y, r) => `<g transform="translate(${x} ${y})"><circle r="${r}" fill="#23262d"/><g class="sn-wheel sn-run"><circle r="${r * 0.5}" fill="#c9cfd9"/><path d="M${-r * 0.5} 0h${r}M0 ${-r * 0.5}v${r}" stroke="#8d95a3" stroke-width="1.200"/></g></g>`;
  const cart = (n = 0) => `<svg viewBox="0 0 120 92"><g class="sn-bob sn-run" style="animation-duration:.3s"><g transform="translate(36 ${n % 2 ? 6 : 0})">${box(30, 34, n)}</g><g transform="translate(67 12)">${box(24, 24, n + 1)}</g><g transform="translate(50 ${n % 2 ? -8 : -14}) rotate(-6)">${box(24, 16, n + 2)}</g></g>
    <path d="M4 14h14l5 14M23 28h80l-9 34H34Z" fill="none" stroke="var(--ink-2)" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/><path d="M23 28h80l-9 34H34Z" fill="var(--ink-2)" opacity=".16"/><path d="M40 28l4 34M56 28l2 34M72 28v34M88 28l-3 34M27 40h73M31 51h66" stroke="var(--ink-2)" stroke-width="1.600"/><path d="M34 62l-4 12h62" fill="none" stroke="var(--ink-2)" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>${wheel(38, 84, 7)}${wheel(86, 84, 7)}</svg>`;
  const van = `<svg viewBox="0 0 170 86"><g class="sn-bob sn-run" style="animation-duration:.3s"><path d="M4 10h104v60H4Z" fill="#ff3b1f"/><path d="M4 10h104v7H4Z" fill="#d9230c"/><path d="M108 26h28c6 0 10 3 13 9l8 14c5 2 9 5 9 11v10h-58Z" fill="#fff" stroke="#c4cad4"/><path d="M116 32h18c4 0 7 2 9 6l6 11h-33Z" fill="#33507a"/><path d="M160 54h6v7h-6Z" fill="#ffe08a"/><g transform="translate(36 24)">${box(40, 32, 0)}</g><path d="M0 68h166v5H0Z" fill="#23262d"/></g>${wheel(34, 74, 11)}${wheel(134, 74, 11)}</svg>`;
  run(cart(), { ratio: 92 / 120, w: 104, phone: 54, feet: 0.97, sink: 1, fly: 0, ms: 9000, rest: 7000 });

  // ---------- The receipt, printing down the margin ----------
  margin((el, w, h) => {
    const items = ['hook 1', 'hook 2', 'hook 3', 'b-roll', 'captions', 'sound', 'color', 'export'];
    const row = Math.min(58, Math.max(31, (h - 200) / items.length));
    el.innerHTML = `<div class="sn-slip"><b>1 AD</b>${items.map((t) => `<i style="height:${row.toFixed(0)}px;box-sizing:border-box;align-items:center"><span>${t}</span><span>✓</span></i>`).join('')}<b style="border:0;border-top:1px dashed #9a9da5;padding:12px 0 14px"><svg width="84" height="30" viewBox="0 0 84 30"><path d="${bars(84, 30, 9)}" fill="#17181b"/></svg></b></div><div class="sn-edge"></div>`;
    const [slip, edge] = el.children;
    const full = slip.offsetHeight;
    return (p) => {
      const y = full * clamp((p - 0.03) * 1.07);   // nothing until you scroll: the wire hangs there first
      edge.style.opacity = y > 3 ? 1 : 0;
      slip.style.clipPath = `inset(-20px -20px ${(full - y).toFixed(1)}px)`;
      edge.style.top = `${(y - 0.5).toFixed(1)}px`;
    };
  });

  // ---------- The scenes ----------
  // Results to Work: the belt. Every parcel is scanned on the way through
  gap(0, (g) => {
    const wide = g.R - g.L;
    const W = wide / g.s;
    let rollers = '';
    for (let x = 12; x < W - 6; x += 24) rollers += `<circle cx="${x}" cy="13" r="5.500" fill="var(--steel)"/><circle cx="${x}" cy="13" r="2" fill="var(--ink-2)"/>`;
    const belt = g.put(`<svg viewBox="0 0 ${W.toFixed(0)} 22"><path d="M2 3h${(W - 4).toFixed(0)}" stroke="var(--ink-2)" stroke-width="6" stroke-linecap="round"/>${rollers}</svg>`, { x: g.L, y: 0, w: W });
    g.on((p) => { belt.style.opacity = soft(seg(p, 0, 0.12)); });
    const mid = g.L + wide * (g.s < 1 ? 0.5 : 0.62);
    const all = [[50, 38, 0], [36, 50, 1], [62, 30, 2], [44, 44, 0], [34, 34, 1], [56, 42, 2], [40, 30, 0], [48, 48, 1], [60, 34, 2]];
    let from = 0;
    all.forEach(([w, h, tone]) => {
      const it = g.put(parcel(w, h, tone, `<g class="sn-ok"><circle cx="${w - 9}" cy="9" r="8" fill="#12a26a"/><path d="M${w - 13} 9l3 3.500 5-6.500" stroke="#fff" stroke-width="2.200" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>`), { x: 0, y: 20, w });
      const ok = it.querySelector('.sn-ok');
      const lag = from;
      from += (w + 74) * g.s;
      g.on((p) => {
        const x = g.L - 80 * g.s - lag + seg(p, 0.02, 1) * (wide + 640 * g.s);
        const inside = Math.min(seg(x, g.L, g.L + 34), 1 - seg(x + w * g.s, g.R - 34, g.R));
        it.style.opacity = clamp(inside).toFixed(2);
        it.style.transform = `translateX(${x.toFixed(1)}px)`;
        const t = seg(x + (w * g.s) / 2, mid, mid + 16);
        ok.style.opacity = t;
      });
    });
    const gate = grow(g, '<svg viewBox="0 0 74 104"><path d="M4 104V14C4 7 8 4 14 4h46c6 0 10 3 10 10v90h-11V22H15v82Z" fill="var(--ink-2)"/><circle cx="37" cy="13" r="3.500" fill="#12a26a" class="sn-flicker"/><path d="M15 36h44" stroke="#ff3b1f" stroke-width="2.500" class="sn-spark"/><path d="M15 36h44l-8 66H23Z" fill="#ff3b1f" opacity=".14"/></svg>', { x: mid - 37 * g.s, y: 0, w: 74 }, 0, 0.14);
    gate.style.zIndex = 1;
  });

  // Work to How I work: the rush
  gap(1, (g) => {
    [[0.02, 0.7, 0, 84], [0.12, 0.8, 1, 72], [0.2, 0.98, 2, 92]].forEach(([from, to, n, w]) => g.ride(cart(n), { w, from, to, y: () => 1 }));
  });

  // How I work to What I make: a stack that builds itself
  gap(2, (g) => {
    const c = (g.L + g.R) / 2;
    const rows = [[46, 40, 52, 44, 48], [44, 50, 42], [48]];
    let y = 0;
    let n = 0;
    rows.forEach((row, q) => {
      const h = [30, 28, 26][q];
      let x = c - (row.reduce((a, b) => a + b + 2, 0) * g.s) / 2;
      row.forEach((w, i) => {
        const it = g.put(parcel(w, h, i + q), { x, y, w });
        const t0 = 0.06 + n * 0.05;
        g.on((p) => { const t = seg(p, t0, t0 + 0.12); it.style.opacity = seg(t, 0, 0.3); it.style.transform = `translateY(${(-(1 - back(t)) * 90 * g.s).toFixed(1)}px) rotate(${((1 - soft(t)) * (i % 2 ? 14 : -14)).toFixed(1)}deg)`; });
        x += (w + 2) * g.s;
        n += 1;
      });
      y += h;
    });
  });

  // What I make to About
  gap(3, (g) => hangLine(g, (i) => tag(...looks[i % 4], 0.92 * g.s), { span: g.s < 1 ? 342 : 290, sag: 12, per: 5, h: 66 }));

  // About to Contact: the van, and what it leaves at the door
  gap(4, (g) => {
    const wide = g.R - g.L;
    const n = g.s < 1 ? 3 : 6;
    for (let i = 0; i < n; i += 1) {
      const [w, h] = [[34, 26], [28, 34], [42, 24]][i % 3];
      const x = g.L + wide * ((i + 0.6) / n);
      const t0 = 0.08 + 0.84 * ((g.W + 20 - x + 160 * g.s) / (g.W + 190 * g.s + 40));
      const it = g.put(parcel(w, h, i), { x, w });
      g.on((p) => { const t = seg(p, t0, t0 + 0.1); it.style.opacity = seg(t, 0, 0.15); it.style.transform = `translate(${(-(1 - t) * 26 * g.s).toFixed(1)}px, ${(-Math.abs(Math.cos(t * Math.PI * 1.5)) * (1 - t) * 34 * g.s).toFixed(1)}px) rotate(${((1 - t) * -50).toFixed(0)}deg)`; });
    }
    g.ride(van, { w: 168, dir: -1, from: 0.08, to: 0.92, y: () => 0 });
  });

  // Above the footer: the shops open
  gap(5, (g) => {
    const wide = g.R - g.L;
    const shop = (name, wall, stripe, i) => `<svg viewBox="0 0 124 100"><path d="M4 14h116v86H4Z" fill="${wall}"/><path d="M0 8h124v10H0Z" fill="${wall}"/><path d="M0 8h124v3H0Z" fill="#fff" opacity=".35"/><text x="62" y="31" font-size="12.500" font-weight="700" letter-spacing="1.500" text-anchor="middle" fill="#fff">${name}</text>
      <path d="M12 52h62v40H12Z" fill="#fff3d0"/><path d="M82 52h30v48H82Z" fill="#fff3d0"/><circle cx="106" cy="77" r="1.800" fill="#17181b"/><g transform="translate(18 ${i % 2 ? 70 : 66})">${box(22, i % 2 ? 22 : 26, i)}</g><g transform="translate(46 74)">${box(20, 18, i + 1)}</g><g class="sn-shut"><path d="M12 52h62v40H12ZM82 52h30v48H82Z" fill="var(--steel)"/><path d="M12 60h62M12 68h62M12 76h62M12 84h62M82 60h30M82 68h30M82 76h30M82 84h30M82 92h30" stroke="var(--ink-2)" stroke-opacity=".4" stroke-width="1.500"/></g>
      ${Array.from({ length: 8 }, (_, n) => `<path d="M${2 + n * 15} 38h15v11a7.500 7 0 0 1-15 0Z" fill="${n % 2 ? '#fff' : stripe}"/>`).join('')}<path d="M4 98h116v2H4Z" fill="var(--ink-2)"/></svg>`;
    const list = [['SKIN', '#33507a', '#ff3b1f'], ['HAIR', '#8f3b2e', '#ffc93c'], ['UGC', '#2f6b52', '#ff3b1f'], ['HOOKS', '#4a3a68', '#ffc93c'], ['B-ROLL', '#9a6a2c', '#33507a']];
    const spots = g.s < 1 ? [[0, 0], [1, 0.36], [2, 0.7]] : [[0, 0], [1, 0.12], [2, 0.24], [3, 0.36], [4, 0.66], [0, 0.78], [1, 0.9]];
    spots.forEach(([n, q], i) => {
      const w = g.s < 1 ? 146 : 112;
      const it = grow(g, shop(...list[n], i), { x: Math.min(g.L + wide * q, g.R - w * g.s), w }, 0.02 + i * 0.02, 0.24 + i * 0.02);
      const shut = it.querySelector('.sn-shut');
      g.on((p) => { const t = soft(seg(p, 0.36 + i * 0.05, 0.62 + i * 0.05)); shut.setAttribute('transform', `translate(0 ${(52 * t).toFixed(1)}) scale(1 ${(1 - t).toFixed(3)})`); });
    });
  });

  // ---------- The sky: parcels coming down on parachutes. The mouse blows them aside ----------
  sky((s) => {
    const drop = (y) => { const z = small.matches ? rnd(0.45, 0.75) : rnd(0.5, 1); return { x: rnd(0.03, 0.97) * s.w, y, z, v: 16 + z * 20, ph: rnd(0, 6.3), px: 0, c: Math.random() < 0.6 ? '#ff3b1f' : '#ffc93c', see: undefined }; };
    const all = Array.from({ length: small.matches ? 3 : 7 }, (_, i) => drop((i / 7) * s.h * 1.2 - 60));
    let top = scrollY;
    return (dt) => {
      const { c } = s;
      const dark = isDark();
      const slid = clamp(s.top - top, -200, 200);
      top = s.top;
      for (const f of all) {
        f.y += f.v * dt - slid * f.z * 0.22;
        const dx = f.x + f.px - s.mx;
        const d = Math.hypot(dx, f.y - s.my);
        f.px += ((d < 150 ? (1 - d / 150) * Math.sign(dx || 1) * 110 : 0) - f.px) * Math.min(1, dt * 2);
        if (f.y > s.h + 60) Object.assign(f, drop(-70)); else if (f.y < -120) Object.assign(f, drop(s.h + 50));
        const x = f.x + f.px + Math.sin(s.t * 0.8 + f.ph) * 14;
        c.save();
        c.globalAlpha = s.see(f, x, f.y, dt) * (dark ? 0.92 : 0.95);
        c.translate(x, f.y); c.rotate(Math.sin(s.t * 0.8 + f.ph + 1.2) * 0.13); c.scale(f.z, f.z);
        c.strokeStyle = dark ? 'rgba(255,255,255,.5)' : 'rgba(20,22,26,.4)'; c.lineWidth = 1;
        c.beginPath(); for (const q of [-19, -7, 7, 19]) { c.moveTo(q, -28); c.lineTo(q * 0.42, 0); } c.stroke();
        for (let n = 0; n < 5; n += 1) {   // the canopy: five panels
          const a0 = Math.PI + (n / 5) * Math.PI;
          const a1 = Math.PI + ((n + 1) / 5) * Math.PI;
          c.fillStyle = n % 2 ? '#fff' : f.c;
          c.beginPath(); c.moveTo(0, -48); c.lineTo(Math.cos(a0) * 20, -28); c.quadraticCurveTo(Math.cos((a0 + a1) / 2) * 20, -24, Math.cos(a1) * 20, -28); c.closePath(); c.fill();
          c.beginPath(); c.moveTo(0, -48); c.quadraticCurveTo(Math.cos(a0) * 19, -47, Math.cos(a0) * 20, -28); c.lineTo(Math.cos(a1) * 20, -28); c.quadraticCurveTo(Math.cos(a1) * 19, -47, 0, -48); c.fill();
        }
        c.fillStyle = '#d8a467'; c.fillRect(-10, 0, 20, 16);
        c.fillStyle = '#c18c4d'; c.fillRect(-10, 0, 20, 3);
        c.fillStyle = f.c; c.fillRect(-1.8, 0, 3.6, 16);
        c.restore();
      }
    };
  });
}
