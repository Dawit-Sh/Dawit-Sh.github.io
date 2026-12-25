// New Year: the ball comes down the margin as you scroll, and at the bottom of the page the old year rolls over into the new one
export default function newyear(k) {
  const { add, fit, gap, margin, sky, garland, bulb, wear, grow, hangLine, underHat, hangers, seeded, rnd, seg, soft, back, lerp, isDark, small, strip, root } = k;
  add(document.body, 'sn-mood');
  const now = new Date();
  const last = now.getMonth() >= 6 ? now.getFullYear() : now.getFullYear() - 1;
  const next = last + 1;
  const party = ['#ff3b1f', '#ffc93c', '#3b82f6', '#12a26a', '#ff7ab0'];

  const starPath = 'm0 1 3.200 6.600 7.300 1-5.300 5.100 1.300 7.300L0 17.600-6.500 21l1.300-7.300-5.300-5.100 7.300-1Z';
  const star = (s = 1) => `<g transform="scale(${s})"><path d="${starPath}" fill="var(--gold)" stroke="var(--gold-2)" stroke-width=".8" stroke-linejoin="round"/></g>`;
  garland((i) => (i % 4 === 2 ? star(0.95) : bulb(i % 2 ? '#ffc93c' : '#ffe9b0', i, 0.86)), { per: 5, span: 190, sag: 19 });

  wear(
    '<svg viewBox="0 0 64 54"><path d="M14 46 38 5l14 36c-10 7-26 9-38 5Z" fill="#ffc93c"/><path d="m23 31 23-4 3 7-31 6ZM31 17l10-2 3 7-17 2Z" fill="#ff3b1f"/><circle cx="38" cy="6" r="5.500" fill="#ff3b1f"/></svg>',
    `<svg viewBox="0 0 160 190"><defs><linearGradient id="sn-cone" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffdb70"/><stop offset=".55" stop-color="#f6b92a"/><stop offset="1" stop-color="#c98508"/></linearGradient><clipPath id="sn-coneclip"><path d="M12 172 80 18l68 154c-40 16-96 16-136 0Z"/></clipPath></defs>
      <path d="M12 172 80 18l68 154c-40 16-96 16-136 0Z" fill="url(#sn-cone)"/><g clip-path="url(#sn-coneclip)" fill="#e0301a"><path d="M-10 150 170 110v22L-10 174ZM20 104l120-30v20L10 128ZM40 62l70-18v16L34 80Z"/></g>
      <g fill="#fff">${[[60, 98], [96, 70], [70, 146], [110, 128], [84, 40]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="4"/>`).join('')}</g>
      <g transform="translate(80 18)" stroke-width="5" stroke-linecap="round">${Array.from({ length: 16 }, (_, i) => `<path d="M0 0L${(Math.cos(i * 0.3927) * 19).toFixed(1)} ${(Math.sin(i * 0.3927) * 19).toFixed(1)}" stroke="${i % 2 ? '#ff3b1f' : '#ff8a6b'}"/>`).join('')}</g></svg>`,
    { w: 46, x: 27, y: -36 },
  );

  // paper streamers curl down from under the film strip
  fit(add(strip, 'sn-streamers'), (w) => {
    const r = seeded(19);
    let out = '';
    for (let x = 14; x < w; x += 24 + r() * 44) {
      const long = 18 + r() * 32;
      const c = ['var(--gold)', '#ff3b1f', '#ffe08a', '#3b82f6', '#ff7ab0'][Math.floor(r() * 5)];
      let d = `M${x.toFixed(1)} 0`;
      for (let y = 0; y < long; y += 8) d += `q${(y / 8) % 2 ? -9 : 9} 4 0 8`;
      out += `<g class="sn-swing" style="transform-origin:${x.toFixed(1)}px 0;animation-delay:${(-r() * 4).toFixed(2)}s"><path d="${d}" stroke="${c}"/></g>`;
    }
    return `<svg width="${w}" height="66" fill="none" stroke-width="3" stroke-linecap="round">${out}</svg>`;
  });

  // ---------- Hanging by the headline ----------
  const ball = (r) => {   // a mirror ball: rows of little mirrors, narrower towards the edge
    const q = seeded(5);
    let out = `<circle r="${r}" fill="var(--gold-2)"/>`;
    const rows = 7;
    const cols = 8;
    for (let i = 0; i < rows; i += 1) {
      const y0 = Math.sin((i / rows - 0.5) * Math.PI) * r;
      const y1 = Math.sin(((i + 1) / rows - 0.5) * Math.PI) * r;
      for (let j = 0; j < cols; j += 1) {
        const x = (y, n) => (Math.sqrt(Math.max(0, r * r - y * y)) * Math.sin((n / cols - 0.5) * Math.PI)).toFixed(1);
        const tone = ['#fff6d8', '#ffdf86', '#ffcf5a', '#f3b93a', '#e0a020', '#ffe9ad'][Math.floor(q() * 6)];
        out += `<path ${q() < 0.35 ? `class="sn-flicker" style="animation-delay:${(-q() * 2.8).toFixed(2)}s"` : ''} d="M${x(y0, j)} ${y0.toFixed(1)}L${x(y0, j + 1)} ${y0.toFixed(1)} ${x(y1, j + 1)} ${y1.toFixed(1)} ${x(y1, j)} ${y1.toFixed(1)}Z" fill="${tone}" stroke="var(--gold-2)" stroke-width=".7"/>`;
      }
    }
    return `${out}<circle cx="${-r * 0.35}" cy="${-r * 0.4}" r="${r * 0.2}" fill="#fff" opacity=".65"/>`;
  };
  const clock = (r, h, m, id = '') => `<circle r="${r}" fill="#fff" stroke="var(--gold)" stroke-width="${r * 0.16}"/>${Array.from({ length: 12 }, (_, i) => `<path d="M0 ${-r * 0.8}v${i % 3 ? r * 0.1 : r * 0.2}" transform="rotate(${i * 30})" stroke="#1c2740" stroke-width="${i % 3 ? 1 : 1.800}"/>`).join('')}<path ${id && `class="${id}-h"`} d="M0 0V${-r * 0.45}" transform="rotate(${h})" stroke="#1c2740" stroke-width="${r * 0.11}" stroke-linecap="round"/><path ${id && `class="${id}-m"`} d="M0 0V${-r * 0.68}" transform="rotate(${m})" stroke="#ff3b1f" stroke-width="${r * 0.08}" stroke-linecap="round"/><circle r="${r * 0.09}" fill="#1c2740"/>`;
  hangers([[`<g transform="translate(0 17)" class="sn-shine">${ball(17)}</g>`, 0.42], [star(1.15), 0.08], [`<g transform="translate(0 15)">${clock(15, 0, -12)}</g>`, 0.66], [star(0.8), 0.3]]);

  // ---------- The ball drop, down the margin with you ----------
  margin((el, w, h) => {
    const x = Math.round(w / 2);
    const floor = h - 74;
    el.innerHTML = `<svg width="${w}" height="${h}"><path d="M${x} 0V${floor}" stroke="var(--gold-2)" stroke-width="3" opacity=".55"/><path d="M${x - 30} ${floor}h60M${x - 20} ${floor + 5}h40" stroke="var(--gold-2)" stroke-width="3" stroke-linecap="round" opacity=".55"/><g class="sn-shine sn-ball">${ball(25)}</g><text x="${x}" y="${floor + 42}" text-anchor="middle" class="sn-year" style="font-size:32px" fill="var(--gold)">${next}</text></svg>`;
    const g = el.querySelector('.sn-ball');
    const year = el.querySelector('text');
    return (p) => {
      g.setAttribute('transform', `translate(${x} ${lerp(44, floor - 26, p).toFixed(1)}) rotate(${(p * 200).toFixed(0)})`);
      year.style.opacity = (0.16 + 0.84 * seg(p, 0.985, 1)).toFixed(2);
      year.classList.toggle('sn-shine', p > 0.99);
    };
  });

  // ---------- The scenes: how the night goes around the world ----------
  // Results to Work: twelve grapes for the twelve strokes of midnight, as in Spain
  gap(0, (g) => {
    const wide = g.R - g.L;
    const tower = grow(g, `<svg viewBox="0 0 70 118"><path d="M12 118V44h46v74Z" fill="var(--night-2)"/><path d="M8 44h54v6H8ZM6 112h58v6H6Z" fill="var(--night)"/><path d="M14 44 35 14l21 30Z" fill="var(--night)"/><path d="M35 14V4" stroke="var(--gold)" stroke-width="2"/><circle cx="35" cy="4" r="3" fill="var(--gold)"/><g transform="translate(35 68)">${clock(17, -6, -72, 'sn-c')}</g><path d="M28 118V102a7 7 0 0 1 14 0v16Z" fill="var(--night)"/></svg>`, { x: g.R - 70 * g.s, w: 70 }, 0.04, 0.24);
    const hh = tower.querySelector('.sn-c-h');
    const mm = tower.querySelector('.sn-c-m');
    g.on((p) => {
      const t = seg(p, 0.16, 0.72);
      hh.setAttribute('transform', `rotate(${lerp(-6, 0, t).toFixed(1)})`);
      mm.setAttribute('transform', `rotate(${lerp(-72, 0, t).toFixed(1)})`);
    });
    const room = wide - 110 * g.s;
    for (let i = 0; i < 12; i += 1) {
      const c = i % 2 ? ['#8b46d8', '#7434bd'] : ['#8cc152', '#6fa53a'];
      const it = g.put(`<svg viewBox="0 0 34 44"><path d="M17 12C16 6 18 3 22 1" stroke="#7a5a34" stroke-width="2.400" stroke-linecap="round" fill="none"/><path d="M17 9C10 2 4 4 2 8c5 5 11 5 15 1Z" fill="#5d8a4a"/>${[[8, 15], [17, 14], [26, 15], [12.5, 23], [21.5, 23], [17, 31.5]].map(([x, y], n) => `<circle cx="${x}" cy="${y}" r="5.800" fill="${c[n % 2]}"/><circle cx="${x - 1.8}" cy="${y - 1.8}" r="1.400" fill="#fff" opacity=".7"/>`).join('')}</svg>`, { x: g.L + room * ((i + 0.5) / 12) - 13 * g.s, y: 3, w: 27 });
      const t0 = 0.16 + i * 0.047;
      g.on((p) => {
        const t = seg(p, t0, t0 + 0.09);
        it.style.opacity = t > 0 ? 1 : 0;
        it.style.transform = `translateY(${(-Math.abs(Math.sin((1 - t) * Math.PI * 1.5)) * 44 * (1 - t) * g.s).toFixed(1)}px) scale(${back(t).toFixed(3)})`;
      });
    }
  });

  // Work to How I work: a cork pops and two glasses meet
  const flute = (dir) => `<svg viewBox="0 0 40 96" ${dir < 0 ? 'style="transform:scaleX(-1)"' : ''}><path d="M10 4c-3 24-2 46 10 50 12-4 13-26 10-50Z" fill="#fff" fill-opacity=".35" stroke="var(--gold-2)" stroke-width="1.500"/><path d="M9.500 18c-1.500 18 1 32 10.500 35 9.500-3 12-17 10.500-35-5 3-14-2-21 0Z" fill="var(--gold)" opacity=".85"/><g fill="#fff" opacity=".9"><circle cx="16" cy="40" r="1.400"/><circle cx="22" cy="32" r="1.200"/><circle cx="18" cy="26" r="1"/><circle cx="24" cy="44" r="1.200"/></g><path d="M20 54v32M8 90c4-4 20-4 24 0Z" stroke="var(--gold-2)" stroke-width="2.400" stroke-linecap="round" fill="none"/></svg>`;
  gap(1, (g) => {
    const mid = (g.L + g.R) / 2;
    const x = g.s < 1 ? mid : g.L + (g.R - g.L) * 0.72;
    [1, -1].forEach((d) => {
      const it = g.put(flute(d), { x: x - 20 * g.s, y: 0, w: 40 });
      it.style.transformOrigin = '50% 90%';
      g.on((p) => {
        const t = soft(seg(p, 0.1, 0.5));
        const away = lerp(240, 21, t) * g.s;
        it.style.opacity = soft(seg(p, 0.08, 0.3));
        it.style.transform = `translateX(${(-d * away).toFixed(1)}px) rotate(${(d * 15 * soft(seg(p, 0.4, 0.5))).toFixed(1)}deg)`;
      });
    });
    const clink = g.put(`<svg viewBox="-30 -30 60 60" class="sn-shine">${Array.from({ length: 10 }, (_, i) => `<path d="M0 -10V-${i % 2 ? 20 : 27}" transform="rotate(${i * 36})" stroke="var(--gold)" stroke-width="2.600" stroke-linecap="round"/>`).join('')}</svg>`, { x: x - 30 * g.s, y: 62, w: 60 });
    g.on((p) => { const t = seg(p, 0.49, 0.62); clink.style.opacity = t > 0 && t < 1 ? 1 - t * 0.8 : 0; clink.style.transform = `scale(${(0.4 + t).toFixed(2)})`; });
    if (g.s < 1) return;
    const bottle = grow(g, '<svg viewBox="0 0 44 108"><path d="M16 4h12v24c0 10 12 14 12 30v46c0 3-2 4-4 4H8c-2 0-4-1-4-4V58c0-16 12-20 12-30Z" fill="#1f5b3c"/><path d="M15 6h14v20c0 5 2 8 4 11H11c2-3 4-6 4-11Z" fill="var(--gold)"/><path d="M6 64h32v26H6Z" fill="#fff6df"/><path d="M12 72h20M15 79h14" stroke="var(--gold-2)" stroke-width="2"/><path d="M9 56c1-8 6-12 9-17" stroke="#fff" stroke-opacity=".4" stroke-width="2.500" stroke-linecap="round" fill="none"/></svg>', { x: g.L + 20, w: 44 }, 0.04, 0.22);
    bottle.style.zIndex = 1;
    const cork = g.put('<svg viewBox="0 0 14 18"><path d="M1 6c0-7 12-7 12 0v3H1Z" fill="#c98a45"/><path d="M3 9h8v9H3Z" fill="#e0b27c"/></svg>', { x: g.L + 35, y: 104, w: 14 });
    const fizz = g.put(`<svg viewBox="-30 -40 60 44"><g fill="var(--gold)">${Array.from({ length: 12 }, (_, i) => `<circle cx="${Math.round(Math.sin(i * 2.4) * 22)}" cy="${-4 - ((i * 7) % 34)}" r="${1.5 + (i % 3)}"/>`).join('')}</g></svg>`, { x: g.L + 12, y: 106, w: 60 });
    g.on((p) => {
      const t = seg(p, 0.24, 0.5);
      cork.style.opacity = seg(p, 0.16, 0.22) * (1 - seg(p, 0.46, 0.5));
      cork.style.transform = `translate(${(t * 420).toFixed(1)}px, ${(-(Math.sin(t * Math.PI * 0.95) * 30) + t * 74).toFixed(1)}px) rotate(${(t * 900).toFixed(0)}deg)`;
      const f = seg(p, 0.24, 0.4);
      fizz.style.opacity = f > 0 ? 1 - f : 0;
      fizz.style.transform = `scale(${(0.3 + f).toFixed(2)})`;
    });
  });

  // How I work to What I make: the new year written with a sparkler
  const digit = {
    0: 'M14 2C4 2 2 14 2 24s2 22 12 22 12-12 12-22S24 2 14 2',
    1: 'M6 11 16 2v44',
    2: 'M3 13C4 5 9 2 14 2c7 0 11 5 11 11 0 11-15 17-22 33h23',
    3: 'M4 6c5-6 20-5 20 6 0 7-6 10-12 10 7 0 14 4 14 12 0 14-19 15-24 6',
    4: 'M20 46V2L2 33h25',
    5: 'M24 2H7L5 21c9-5 21-1 21 11 0 15-18 17-24 8',
    6: 'M22 4C10 4 2 16 2 31c0 20 24 19 24 2 0-15-19-16-23-2',
    7: 'M3 2h23C17 14 12 28 10 46',
    8: 'M14 22C1 20 3 2 14 2s13 18 0 20c-16 3-15 24 0 24s16-21 0-24',
    9: 'M25 17C24 1 2 1 3 16c1 14 20 12 22 1 1 16-6 27-18 29',
  };
  gap(2, (g) => {
    const it = g.put(`<svg viewBox="-4 -4 146 56" class="sn-shine" fill="none" stroke-linecap="round" stroke-linejoin="round">${String(next).split('').map((n, i) => `<g transform="translate(${i * 36} 0)"><path class="sn-w" pathLength="1" d="${digit[n]}" stroke="var(--gold)" stroke-width="5"/><path class="sn-w" pathLength="1" d="${digit[n]}" stroke="#fff" stroke-opacity=".7" stroke-width="1.500"/></g>`).join('')}<g class="sn-tip"><g class="sn-spark">${Array.from({ length: 14 }, (_, i) => `<path d="M0 0V-${[13, 8, 16, 10][i % 4]}" transform="rotate(${i * 25.7})" stroke="${i % 3 ? 'var(--gold)' : '#ff8a3c'}" stroke-width="1.600"/>`).join('')}</g><circle r="3.500" fill="#fff"/></g></svg>`, { x: (g.L + g.R) / 2 - 84 * g.s, y: 14, w: 168 });
    const strokes = [...it.querySelectorAll('.sn-w')];
    strokes.forEach((s) => { s.style.strokeDasharray = 1; });
    const tip = it.querySelector('.sn-tip');
    g.on((p) => {
      const t = seg(p, 0.1, 0.62) * 4;
      strokes.forEach((s, i) => { s.style.strokeDashoffset = (1 - seg(t, i >> 1, (i >> 1) + 0.94)).toFixed(3); s.style.visibility = t > (i >> 1) ? 'visible' : 'hidden'; });
      const n = Math.min(3, Math.floor(t));
      const path = strokes[n * 2];
      const at = path.getPointAtLength(path.getTotalLength() * seg(t, n, n + 0.94));
      tip.setAttribute('transform', `translate(${(n * 36 + at.x).toFixed(1)} ${at.y.toFixed(1)})`);
      tip.style.opacity = t > 0 && t < 4 ? 1 : 0;
    });
  });

  // What I make to About: flags
  gap(3, (g) => hangLine(g, (i) => `<path d="M${-13 * g.s} 0h${26 * g.s}L0 ${30 * g.s}Z" fill="${['#ff3b1f', 'var(--gold)', 'var(--night-2)', '#ffe9b0'][i % 4]}"/>`, { span: g.s < 1 ? 342 : 290, sag: 13, per: g.s < 1 ? 11 : 8, h: 60, skip: underHat(g) }));

  // About to Contact: two party poppers
  gap(4, (g) => {
    const r = seeded(23);
    [[g.L + 4, 1], [g.R - 48 * g.s, -1]].forEach(([x, d], side) => {
      const pop = grow(g, `<svg viewBox="0 0 44 44" ${d < 0 ? 'style="transform:scaleX(-1)"' : ''}><path d="M2 42 16 10l18 18Z" fill="var(--gold)"/><path d="m7 31 8 8M11 21l13 13" stroke="#ff3b1f" stroke-width="4"/><ellipse cx="25" cy="19" rx="13" ry="5" transform="rotate(45 25 19)" fill="var(--gold-2)"/></svg>`, { x, w: 44 }, 0.04, 0.2);
      pop.style.zIndex = 1;
      for (let i = 0; i < (g.s < 1 ? 16 : 34); i += 1) {
        const c = party[i % 5];
        const it = g.put(`<svg viewBox="0 0 10 10">${i % 3 ? `<path d="M0 2h10v5H0Z" fill="${c}"/>` : `<circle cx="5" cy="5" r="4" fill="${c}"/>`}</svg>`, { x: x + (d > 0 ? 26 : 8) * g.s, y: 30, w: 8 });
        const a = 0.35 + r() * 0.85;
        const far = (90 + r() * (g.s < 1 ? 190 : 430)) * g.s;
        const high = 40 + r() * 46;
        const spin = r() * 900;
        g.on((p) => {
          const t = seg(p, 0.2 + side * 0.05, 0.86);
          const out = 1 - (1 - t) ** 3;
          it.style.opacity = t > 0 ? 1 - seg(t, 0.82, 1) : 0;
          it.style.transform = `translate(${(d * far * Math.cos(a) * out * 1.25).toFixed(1)}px, ${((-high * Math.sin(Math.min(1, t * 1.7) * Math.PI * 0.62) + 74 * t * t) * g.s).toFixed(1)}px) rotate(${(spin * t).toFixed(0)}deg)`;
        });
      }
    });
  });

  // Above the footer: a city, and the year rolling over
  gap(5, (g) => {
    const wide = g.R - g.L;
    const r = seeded(37);
    let far = '';
    let near = '';
    let lit = '';
    const W = wide / g.s;
    for (let x = 0; x < W - 14;) {
      const w = Math.min(W - x, 26 + r() * 30);
      const h = 30 + r() * 38;
      far += `M${x.toFixed(1)} 100v-${h.toFixed(1)}h${w.toFixed(1)}v${h.toFixed(1)}Z`;
      x += w + 2;
    }
    for (let x = 6; x < W - 24;) {
      const w = Math.min(W - x, 30 + r() * 34);
      const h = 18 + r() * 44;
      near += `M${x.toFixed(1)} 100v-${h.toFixed(1)}h${w.toFixed(1)}v${h.toFixed(1)}Z`;
      if (r() < 0.3) near += `M${(x + w / 2 - 1).toFixed(1)} ${(100 - h).toFixed(1)}v-12h2v12Z`;
      for (let wy = 100 - h + 6; wy < 94; wy += 9) for (let wx = x + 5; wx < x + w - 6; wx += 8) if (r() < 0.5) lit += `M${wx.toFixed(1)} ${wy.toFixed(1)}h3.500v4.500h-3.500Z`;
      x += w + 10 + r() * 34;
    }
    const town = g.put(`<svg viewBox="0 0 ${W.toFixed(1)} 100"><path d="${far}" fill="var(--night-2)" opacity=".35"/><path d="${near}" fill="var(--night)"/><path class="sn-lit" d="${lit}" fill="#ffd061"/></svg>`, { x: g.L, w: W });
    town.style.transformOrigin = '50% 100%';
    const windows = town.querySelector('.sn-lit');
    g.on((p) => { town.style.transform = `scaleY(${soft(seg(p, 0, 0.3)).toFixed(3)})`; windows.style.opacity = seg(p, 0.25, 0.5); });
    const from = String(last);
    const to = String(next);
    const sign = g.put(`<svg viewBox="0 0 148 62" class="sn-shine"><defs><clipPath id="sn-roll"><path d="M-10 6h170v52H-10Z"/></clipPath></defs><g clip-path="url(#sn-roll)">${[...to].map((n, i) => `<g class="sn-roll"><text class="sn-year" text-anchor="middle" x="${19 + i * 36.500}" y="54" fill="var(--gold)">${from[i]}</text>${n === from[i] ? '' : `<text class="sn-year" text-anchor="middle" x="${19 + i * 36.500}" y="-10" fill="#ff3b1f">${n}</text>`}</g>`).join('')}</g></svg>`, { x: g.s < 1 ? (g.L + g.R) / 2 - 62 * g.s : g.L + wide * 0.12, y: g.s < 1 ? 66 : 74, w: 128 });
    const rolls = [...sign.querySelectorAll('.sn-roll')];
    g.on((p) => {
      sign.style.opacity = soft(seg(p, 0.2, 0.45));
      rolls.forEach((q, i) => { if (to[i] !== from[i]) q.setAttribute('transform', `translate(0 ${(64 * back(seg(p, 0.62 + (3 - i) * 0.04, 0.96))).toFixed(1)})`); });
    });
  });

  // ---------- Fireworks over the page. They open on empty spots, and the bottom of the page gets the finale ----------
  sky((s) => {
    const rockets = [];
    const sparks = [];
    const paper = Array.from({ length: small.matches ? 14 : 30 }, () => ({ x: rnd(0, s.w), y: rnd(-s.h, s.h), v: rnd(24, 60), w: rnd(4, 8), a: rnd(0, 6.3), sp: rnd(-4, 4), c: party[Math.floor(rnd(0, 5))], ph: rnd(0, 6.3) }));
    const colors = [['#ffc93c', '#ff8a3c'], ['#ff3b1f', '#ffc93c'], ['#3b82f6', '#a9c8ff'], ['#12a26a', '#b8f0c8'], ['#ff7ab0', '#ffe0ee'], ['#8b46d8', '#e2c8ff']];
    let wait = 0.4;
    let top = scrollY;
    const launch = () => {
      let x = 0;
      let y = 0;
      for (let i = 0; i < 14; i += 1) { x = rnd(0.05, 0.95) * s.w; y = rnd(0.12, 0.62) * s.h; if (s.clear(x, y) === 1) break; }
      rockets.push({ x: x + rnd(-60, 60), y: s.h + 10, x0: 0, tx: x, ty: y, t: 0, d: rnd(0.8, 1.2), c: colors[Math.floor(rnd(0, colors.length))] });
      const k0 = rockets[rockets.length - 1];
      k0.x0 = k0.x;
    };
    const burst = (b) => {
      const n = small.matches ? 34 : 58;
      const power = rnd(130, 235);
      const ring = Math.random() < 0.35;
      for (let i = 0; i < n; i += 1) {
        const a = (i / n) * 6.283 + rnd(-0.05, 0.05);
        const v = ring ? power : power * Math.sqrt(Math.random());
        sparks.push({ x: b.tx, y: b.ty, vx: Math.cos(a) * v, vy: Math.sin(a) * v, t: 0, d: rnd(0.9, 1.7), c: b.c[i % 2], r: rnd(1.2, 2.5) });
      }
    };
    return (dt) => {
      const { c } = s;
      const dark = isDark();
      const slid = s.top - top;
      top = s.top;
      const end = root.scrollHeight - innerHeight - s.top < 40;
      wait -= dt;
      if (wait < 0 && sparks.length < 420) { launch(); if (end) launch(); wait = end ? rnd(0.3, 0.7) : s.top < s.h ? rnd(0.6, 1.3) : rnd(2, 3.8); }
      for (const f of paper) {
        f.y += f.v * dt - slid * 0.25;
        f.a += f.sp * dt;
        if (f.y > s.h + 10) f.y = -10; else if (f.y < -s.h) f.y = s.h;
        const x = f.x + Math.sin(s.t + f.ph) * 18;
        c.globalAlpha = s.see(f, x, f.y, dt) * (dark ? 0.7 : 0.75);
        c.fillStyle = f.c;
        c.save(); c.translate(x, f.y); c.rotate(f.a); c.scale(1, Math.cos(f.a * 1.7)); c.fillRect(-f.w / 2, -f.w / 4, f.w, f.w / 2); c.restore();
      }
      c.lineCap = 'round';
      for (let i = rockets.length - 1; i >= 0; i -= 1) {
        const b = rockets[i];
        b.t += dt / b.d;
        const e = 1 - (1 - Math.min(1, b.t)) ** 2;
        const x = lerp(b.x0, b.tx, e);
        const y = lerp(s.h + 10, b.ty, e);
        c.globalAlpha = s.clear(x, y) * 0.8;
        c.strokeStyle = b.c[0]; c.lineWidth = 2;
        c.beginPath(); c.moveTo(x, y); c.lineTo(x - (b.tx - b.x0) * 0.03, y + 20 * (1 - e) + 5); c.stroke();
        if (b.t >= 1) { rockets.splice(i, 1); burst(b); }
      }
      if (dark) c.globalCompositeOperation = 'lighter';
      for (let i = sparks.length - 1; i >= 0; i -= 1) {
        const q = sparks[i];
        q.t += dt;
        if (q.t > q.d) { sparks.splice(i, 1); continue; }
        const drag = Math.exp(-2.1 * dt);
        q.vx *= drag; q.vy = q.vy * drag + 46 * dt;
        q.x += q.vx * dt; q.y += q.vy * dt - slid;
        const left = 1 - q.t / q.d;
        c.globalAlpha = s.clear(q.x, q.y) * Math.min(1, left * 1.6) * (dark ? 0.95 : 0.9);
        c.strokeStyle = q.c; c.lineWidth = q.r * (0.5 + left * 0.6);
        c.beginPath(); c.moveTo(q.x, q.y); c.lineTo(q.x - q.vx * 0.055, q.y - q.vy * 0.055); c.stroke();
      }
      c.globalCompositeOperation = 'source-over';
    };
  });
}
