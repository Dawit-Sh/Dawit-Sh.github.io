// Christmas: Santa sleds down the film strip and rides past as you scroll, over snow that settles on everything
export default function christmas(k) {
  const { add, fit, gap, sky, garland, bulb, wear, reveal, seeded, rnd, seg, soft, back, grow, hangLine, underHat, lerp, isDark, small, strip, reel, root } = k;
  add(document.body, 'sn-mood');

  const lamp = ['#ff3b1f', '#ffb52e', '#12a26a', '#3b82f6'];
  garland((i) => bulb(lamp[i % 4], i));

  // ---------- Hats ----------
  wear(
    '<svg viewBox="0 0 64 50"><path d="M9 37C12 15 28 4 45 9c9 3 13 11 13 19-5-6-11-7-15-4l7 13Z" fill="#d9230c"/><path d="M43 24c-3 2-3 6-1 13h8Z" fill="#a81a08"/><rect x="4" y="34" width="50" height="11" rx="5.5" fill="#fff" stroke="#c9d2df"/><circle cx="58" cy="30" r="5.6" fill="#fff" stroke="#c9d2df"/></svg>',
    `<svg viewBox="0 0 220 168"><defs><linearGradient id="sn-felt" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f0402a"/><stop offset=".55" stop-color="#cf200b"/><stop offset="1" stop-color="#9c1505"/></linearGradient></defs>
      <path d="M24 132C30 74 66 20 122 12c44-6 76 30 82 88-14-26-34-36-52-28 14 18 22 38 28 62Z" fill="url(#sn-felt)"/>
      <path d="M152 72c-8 4-12 10-12 18 8 14 14 28 18 44h22c-6-24-14-44-28-62Z" fill="#8a1204" opacity=".55"/>
      <path d="M58 112c6-34 26-62 56-76" stroke="#fff" stroke-opacity=".18" stroke-width="7" stroke-linecap="round" fill="none"/>
      <g fill="#fff"><rect x="8" y="116" width="188" height="36" rx="18"/>${Array.from({ length: 13 }, (_, i) => `<circle cx="${18 + i * 14}" cy="${i % 2 ? 119 : 149}" r="${9 + (i % 3) * 1.5}"/>`).join('')}<circle cx="204" cy="104" r="17"/></g>
      <g fill="#d5dfec" opacity=".75">${Array.from({ length: 12 }, (_, i) => `<circle cx="${24 + i * 14}" cy="${i % 2 ? 146 : 151}" r="4"/>`).join('')}<path d="M193 114a17 17 0 0 0 26-3 17 17 0 0 1-26 3Z"/></g></svg>`,
    { w: 66, x: 18, y: -26 },
  );

  // ---------- Snow lying along an edge: a soft bumpy top, and an uneven lower edge hanging over the side ----------
  const drift = (seed, up, down, wide = 90) => (w) => {
    const r = seeded(seed);
    const pts = (every, lo, hi) => {
      const n = Math.max(3, Math.round(w / every));
      return Array.from({ length: n + 1 }, (_, i) => [(i / n) * w, i === 0 || i === n ? 0 : lo + r() * (hi - lo)]);
    };
    const curve = (p) => p.slice(1).map(([x, y], i) => {
      const mid = (p[i][0] + x) / 2;
      return `C${mid.toFixed(1)} ${p[i][1].toFixed(1)} ${mid.toFixed(1)} ${y.toFixed(1)} ${x.toFixed(1)} ${y.toFixed(1)}`;
    }).join('');
    const d = `M0 0${curve(pts(wide, -up, -up * 0.35))}L${w} 0${curve(pts(26, down * 0.25, down).reverse())}Z`;
    return `<svg width="${w}" height="${up + down}" viewBox="0 ${-up} ${w} ${up + down}"><path class="sn-shade" d="${d}" transform="translate(0 1.6)"/><path class="sn-snow" d="${d}"/></svg>`;
  };
  const settle = (parent, cls, seed, up, down, inset = 0) => {
    const el = add(parent, `sn-drift ${cls}`);
    el.style.setProperty('--down', down);
    if (inset) { el.style.left = `${inset}px`; el.style.right = `${inset}px`; }
    fit(el, drift(seed, up, down));
    return el;
  };
  settle(strip, 'on-strip', 11, 12, 20);
  settle(reel, 'on-reel', 29, 9, 15, 16);
  // and on the videos, the intro and the form, the first time you get to them
  const more = [...document.querySelectorAll('.card, .film-box, .intro-vid, form.brief')].map((el, i) => {
    el.classList.add('sn-rel');
    return settle(el, 'on-card wait', 31 + i * 17, 6, 10, 12);
  });
  reveal(more);

  // ---------- The buttons are presents: lid, ribbon and bow. The words stay as they are; pointing at one lifts its lid ----------
  document.querySelectorAll('.cta .btn, .top .btn, form.brief .btn').forEach((b) => {
    b.classList.add('sn-gift');
    add(b, 'sn-ribbon');
    add(b, 'sn-lid', '<svg viewBox="0 0 44 24"><g fill="var(--rib)" stroke="var(--rib-2)" stroke-width="1.200" stroke-linejoin="round"><path d="M20 20C10 24 9 23 7 24l2-6ZM24 20c10 4 11 3 13 4l-2-6Z"/><path d="M22 18C14 4 2 1 2 9c0 8 12 11 20 9ZM22 18C30 4 42 1 42 9c0 8-12 11-20 9Z"/></g><path d="M20 16C15 9 8 6 6.500 9M24 16c5-7 12-10 13.500-7" fill="none" stroke="var(--rib-2)" stroke-width="1.200" stroke-linecap="round"/><rect x="18" y="12.500" width="8" height="8" rx="3" fill="var(--rib)" stroke="var(--rib-2)" stroke-width="1.200"/></svg>');
    add(b, 'sn-glint', [0, 1, 2, 3, 4].map((i) => `<i style="--a:${-70 + i * 35}deg;--c:${lamp[i % 4]}"></i>`).join(''));
  });

  // ---------- A pine garland draped over the headline, falling down beside the words, with things hanging from it ----------
  const h1 = document.querySelector('.hero h1');
  const bauble = (c, r = 9) => `<rect x="-2.500" y="-1" width="5" height="4" rx="1" fill="#d9a520"/><circle cy="${r + 2.5}" r="${r}" fill="${c}"/><path d="M${-r * 0.98} ${r + 1}q${r} ${r * 0.55} ${r * 1.96} 0" stroke="#fff" stroke-opacity=".55" stroke-width="1.600" fill="none"/><circle cx="${-r * 0.35}" cy="${r * 0.75 + 1}" r="${r * 0.2}" fill="#fff" opacity=".75"/>`;
  const star = '<path d="m0 1 3.200 6.600 7.300 1-5.300 5.100 1.300 7.300L0 17.600-6.500 21l1.300-7.300-5.300-5.100 7.300-1Z" fill="#ffc93c" stroke="#d9a520" stroke-width=".8" stroke-linejoin="round"/>';
  const bell = '<path d="M0 0c6 0 8 5 8 10 0 4 2 6 3 7h-22c1-1 3-3 3-7 0-5 2-10 8-10Z" fill="#ffc93c" stroke="#d9a520" stroke-width=".8"/><circle cy="19" r="2.600" fill="#c98f12"/>';
  const stick = '<path d="M-4 30V9C-4 0 6 0 6 8v2" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"/><path d="M-4 30V9C-4 0 6 0 6 8v2" fill="none" stroke="#d9230c" stroke-width="5" stroke-dasharray="4 4.500"/>';
  if (h1) {
    const drape = add(document.querySelector('.hero'), 'sn-drape');
    const draw = () => {
      const H = drape.parentElement.getBoundingClientRect();
      const range = document.createRange();
      range.selectNodeContents(h1);
      const rows = [...range.getClientRects()].filter((r) => r.width > 4);
      if (!rows.length) return;
      const l = Math.min(...rows.map((r) => r.left)) - H.left;
      const r = Math.max(...rows.map((q) => q.right)) - H.left;
      const box = h1.getBoundingClientRect();
      const top = box.top - H.top;
      const h = box.height;
      const roomL = H.left + l;                                             // free space beside the words
      const roomR = small.matches ? root.clientWidth - H.left - r : reel.getBoundingClientRect().left - H.left - r;
      const tailL = roomL > 58;
      const tailR = roomR > 74;
      const x0 = tailL ? l - 26 : l - 6;
      const x1 = tailR ? r + 34 : Math.min(r, root.clientWidth - H.left - 10);
      const y = top - (small.matches ? 9 : 11);
      const n = Math.max(2, Math.round((x1 - x0) / 230));
      const pts = [];
      const line = (from, to, bow, bend = 0) => {
        const len = Math.hypot(to[0] - from[0], to[1] - from[1]);
        const m = Math.max(4, Math.round(len / 4.5));
        for (let i = 0; i < m; i += 1) {
          const t = i / m;
          pts.push([lerp(from[0], to[0], t) + Math.sin(t * Math.PI * 1.6) * bend, lerp(from[1], to[1], t) + 4 * bow * t * (1 - t)]);
        }
      };
      const hang = [];
      if (tailL) { line([x0 - 8, y + h * 0.62], [x0, y], 0, -9); hang.push([x0 - 8, y + h * 0.62, bell, 6]); }
      for (let i = 0; i < n; i += 1) {
        const a = [x0 + ((x1 - x0) * i) / n, y];
        line(a, [x0 + ((x1 - x0) * (i + 1)) / n, y], small.matches ? 5 : 8);
      }
      pts.push([x1, y]);
      if (tailR) {
        line([x1, y], [x1 + 6, y + h * 0.5], 0, 10);
        hang.push([x1 + 6, y + h * 0.5, bauble('#d9230c', 10), 8]);
        if (roomR > 120) hang.push([x1 + 32, y + 2, star, h * 0.3], [x1 + 2, y, '', 0]);
        if (roomR > 150) hang.push([x1 + 62, -2, stick, y + h * 0.62]);
        if (roomR > 180) hang.push([x1 + 92, -2, bauble('#12a26a', 9), y + h * 0.2]);
      }
      const rand = seeded(47);
      let out = '';
      const per = 9;
      for (let i = 0; i < pts.length; i += per) {
        let dark = '';
        let light = '';
        for (let j = i; j < Math.min(pts.length, i + per); j += 1) {
          const [px, py] = pts[j];
          const [qx, qy] = pts[Math.min(pts.length - 1, j + 1)];
          const a = Math.atan2(qy - py, qx - px);
          for (let q = 0; q < 6; q += 1) {
            const turn = a + (q % 2 ? 1 : -1) * (0.55 + rand() * 0.8);
            const len = 5 + rand() * 4.5;
            const d = `M${px.toFixed(1)} ${py.toFixed(1)}l${(Math.cos(turn) * len).toFixed(1)} ${(Math.sin(turn) * len).toFixed(1)}`;
            if (q < 4) dark += d; else light += d;
          }
        }
        out += `<g class="sn-grow" style="animation-delay:${(0.5 + i * 0.012).toFixed(2)}s"><path d="${dark}" stroke="var(--pine-2)"/><path d="${light}" stroke="var(--leaf)"/></g>`;
      }
      for (let i = 5, k2 = 0; i < pts.length; i += 11, k2 += 1) {
        const [px, py] = pts[i];
        const c = lamp[k2 % 4];
        out += `<g class="sn-grow" style="animation-delay:${(0.7 + i * 0.012).toFixed(2)}s"><circle class="sn-glow" cx="${px.toFixed(1)}" cy="${py.toFixed(1)}" r="8" fill="${c}" style="animation-delay:${(-k2 * 1.31 % 3.2).toFixed(2)}s"/><circle cx="${px.toFixed(1)}" cy="${py.toFixed(1)}" r="3.400" fill="${c}"/><circle cx="${(px - 1).toFixed(1)}" cy="${(py - 1.1).toFixed(1)}" r="1" fill="#fff" opacity=".8"/></g>`;
      }
      hang.filter(([, , art]) => art).forEach(([hx, hy, art, len], i) => {
        out += `<g class="sn-grow" style="animation-delay:${(1.4 + i * 0.15).toFixed(2)}s"><g transform="translate(${hx.toFixed(1)} ${hy.toFixed(1)})"><g class="sn-swing slow" style="animation-delay:${(-i * 1.3).toFixed(1)}s"><path d="M0 0V${len.toFixed(1)}" stroke="var(--cord)" stroke-width="1"/><g transform="translate(0 ${len.toFixed(1)})">${art}</g></g></g></g>`;
      });
      drape.innerHTML = `<svg width="1" height="1" fill="none" stroke-width="1.700" stroke-linecap="round">${out}</svg>`;
    };
    draw();
    new ResizeObserver(draw).observe(h1);
    addEventListener('resize', draw);
    document.fonts?.ready.then(draw);
  }

  // ---------- Santa, his sleigh and three reindeer, facing right ----------
  const leg = (x, y, i, n, c) => `<g transform="translate(${x} ${y})"><g class="sn-gallop sn-run" style="animation-delay:${(-(i * 0.1 + [0, 0.2, 0.07, 0.27][n])).toFixed(2)}s"><path d="M0-1C-2 6 2 9 0 14l1 8" stroke="${c}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" fill="none"/><path d="M-1 21.500h4.200" stroke="#2b1a12" stroke-width="2.600" stroke-linecap="round"/></g></g>`;
  const deer = (x, y, i, lead) => `<g transform="translate(${x} ${y})"><g class="sn-bob sn-run" style="animation-delay:${-i * 0.35}s">
    ${leg(-15, 3, i, 0, '#6b452c')}${leg(13, 3, i, 1, '#6b452c')}
    <path d="M-25-6c-4-1-6-4-5-7 3 0 6 2 7 4" fill="#f3e6d6"/>
    <path d="M-23-3C-24-12-14-13-4-12 3-11 8-12 12-16 16-21 18-27 21-31l9 5C27-19 24-6 17 2 12 8 2 7-6 6c-8 0-16-1-17-9Z" fill="#96613c"/>
    <path d="M-20 1C-8 5 6 7 15 2 10 8 2 7-6 6c-6 0-11-1-14-5Z" fill="#c79a72"/>
    <path d="M18-31c1-5 7-7 12-4l9 5c3 2 2 6-2 6-6 1-10 1-14-1-3-1-5-3-5-6Z" fill="#a26b43"/>
    <path d="M20-33c-4-1-7-4-7-7 4 0 8 2 10 5Z" fill="#7d5032"/>
    <path d="M23-35C21-42 15-43 13-50M19-41.500c-4 0-7-1-9-4M26-36c0-6 6-8 6-15M29-43c4 0 6-1 8-4" stroke="#5a3a24" stroke-width="2" stroke-linecap="round" fill="none"/>
    <circle cx="29" cy="-31" r="1.200" fill="#1c120c"/>
    ${lead ? '<circle class="sn-flicker" cx="39.500" cy="-28" r="7" fill="#ff3b1f" opacity=".35"/><circle cx="39.500" cy="-28" r="2.900" fill="#ff3b1f"/>' : '<circle cx="39" cy="-28" r="1.900" fill="#2b1a12"/>'}
    <path d="M8-14c-1 7 1 14 5 19" stroke="#d9230c" stroke-width="3.400" fill="none"/><circle cx="10.500" cy="1" r="2" fill="#ffc93c"/>
    ${leg(-19, 3, i, 2, '#96613c')}${leg(17, 1, i, 3, '#96613c')}</g></g>`;
  const puffs = Array.from({ length: 7 }, (_, i) => `<circle class="sn-puff sn-run sn-shade" cx="${10 + (i % 3) * 7}" cy="${92 - (i % 2) * 3}" r="${3.4 + (i % 3)}" style="animation-delay:${(-i * 0.1).toFixed(1)}s"/>`).join('');
  const sparks = Array.from({ length: 8 }, (_, i) => `<path class="sn-puff sn-run" d="m0-4 1.200 2.800L4 0 1.200 1.200 0 4l-1.200-2.800L-4 0l2.800-1.200Z" transform-origin="${4 + (i % 3) * 5} ${70 + (i * 7) % 24}" fill="#ffc93c" style="animation-delay:${(-i * 0.09).toFixed(2)}s;translate:${4 + (i % 3) * 5}px ${70 + (i * 7) % 24}px"/>`).join('');
  const sled = (trail) => `<svg viewBox="0 0 330 100">${trail}
    <path d="M112 46C150 58 175 52 196 50M112 46c60 16 110 10 142 4M112 46c80 22 160 12 200 4" stroke="#7a2415" stroke-width="1.300" fill="none"/>
    <path d="M12 62C2 34 20 18 38 24c16 5 18 22 12 38Z" fill="#8c5a34"/><path d="M17 31c8-8 22-9 30 0" stroke="#5f3b20" stroke-width="2.400" fill="none"/>
    <rect x="13" y="13" width="15" height="15" rx="2" fill="#12a26a" transform="rotate(-14 20 20)"/><path d="M19 12l4 15M13 21l15-4" stroke="#ffe08a" stroke-width="2"/>
    <rect x="31" y="9" width="13" height="16" rx="2" fill="#3b82f6" transform="rotate(10 37 17)"/><path d="M39 9l-3 16" stroke="#fff" stroke-width="2"/>
    <g class="sn-bob sn-run"><path d="M50 66C46 46 54 34 68 34s24 12 22 32Z" fill="#d9230c"/><path d="M47 62h45v6H47Z" fill="#2a1a16"/><rect x="65" y="61" width="8" height="8" rx="1.500" fill="#ffc93c"/>
      <path d="M74 44c8 1 16 2 24 1l1 7c-9 2-19 2-27-1Z" fill="#b91c08"/><circle cx="101" cy="48" r="4.400" fill="#2a1a16"/><rect x="94" y="43.500" width="4.500" height="9" rx="2" fill="#fff"/>
      <circle cx="73" cy="25" r="10.500" fill="#f4c7a4"/><path d="M64 26c-3 12 3 20 11 20 9 0 13-9 11-18-3 4-7 3-10 1-4 2-8 1-12-3Z" fill="#fff"/><path d="M76 29c3-2 6-1 8 1-3 2-6 2-8-1Z" fill="#e8edf3"/><circle cx="84" cy="26" r="2.300" fill="#ea8f6d"/><circle cx="79" cy="22.500" r="1.200" fill="#1c120c"/>
      <path d="M62 20C62 6 74 2 84 14l1 4Z" fill="#d9230c"/><path d="M63 13C56 8 50 9 46 14c5 1 10 3 14 8Z" fill="#b91c08"/><circle cx="45" cy="15" r="4" fill="#fff"/><rect x="60" y="15" width="27" height="6.500" rx="3.200" fill="#fff" transform="rotate(4 73 18)"/></g>
    <path d="M6 46c4 0 5 4 6 10 1 5 5 8 11 8h64c12 0 20-6 23-18 1-4 7-4 8 0 1 16-9 32-29 32H27C12 78 2 64 6 46Z" fill="#c21d08"/><path d="M13 62c3 5 8 7 14 7h61c10 0 18-4 22-11-1 12-9 20-21 20H27C20 78 15 71 13 62Z" fill="#8f1404"/>
    <path d="M6 46c4 0 5 4 6 10 1 5 5 8 11 8h64c12 0 20-6 23-18" stroke="#ffc93c" stroke-width="2.600" stroke-linecap="round" fill="none"/>
    <path d="M30 78v12M84 78v12M8 90h100c10 0 16-4 16-12 0-5-7-5-7-1" stroke="#e0a21c" stroke-width="3.200" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
    ${deer(178, 67, 0)}${deer(236, 67, 1)}${deer(292, 67, 2, true)}</svg>`;
  const sleigh = sled(puffs);
  const flying = sled(sparks);

  // On the first screen he comes down from the sky, behind the showreel, then along the snow on the strip
  k.run(sleigh, { ratio: 100 / 330 });

  // ---------- What stands on the dividing lines ----------
  const pine = (s = 1) => `<svg viewBox="0 0 60 84"><path d="M26 72h8v12h-8Z" fill="#6b452c"/><path d="M30 28 4 74h52Z" fill="var(--pine-2)"/><path d="M30 14 9 52h42Z" fill="var(--pine)"/><path d="M30 0 14 30h32Z" fill="var(--pine)"/>
    <path class="sn-shade" d="M30 1 19 22c4 3 6-1 9 2 3 3 6-3 9 0l4-2Z"/><path class="sn-snow" d="M30 0 20 20c4 3 6-1 8 2 4 3 6-3 12-2Z"/><path class="sn-snow" d="m13 45-4 7c5 2 6-3 10 0 4 2 7-2 10 1 4 2 6-3 11 0 4 2 7 0 11-1l-4-7c-6 5-8 0-12 3-5 3-7-2-11 1-4 2-6-3-11-4Z"/><path class="sn-snow" d="m8 67-4 7c5 3 8-2 12 1 5 2 7-3 12 0 5 2 8-3 13 0 5 1 9 0 15-1l-4-7c-7 5-10-1-15 2-5 3-7-2-12 1-6 2-10-3-17-3Z"/>${s > 1 ? '<g class="sn-flicker"><circle cx="24" cy="36" r="2" fill="#ffb52e"/><circle cx="37" cy="42" r="2" fill="#ff3b1f"/><circle cx="20" cy="60" r="2" fill="#3b82f6"/><circle cx="40" cy="62" r="2" fill="#ffb52e"/></g><path d="m30-9 2.600 5.300 5.900.8-4.300 4.100 1 5.800L30 3.200 24.800 6l1-5.800-4.300-4.100 5.900-.8Z" fill="#ffc93c"/>' : ''}</svg>`;
  const gift = (c, r) => `<svg viewBox="0 0 30 32"><path d="M15 9C9 9 6 6 8 3s7 1 7 6c0-5 5-9 7-6s-1 6-7 6Z" fill="none" stroke="${r}" stroke-width="2.200"/><rect x="2" y="9" width="26" height="7" rx="1.500" fill="${c}"/><rect x="3.500" y="15" width="23" height="17" rx="1.500" fill="${c}"/><path d="M3.500 16h23" stroke="#000" stroke-opacity=".18"/><path d="M15 9v23" stroke="${r}" stroke-width="4"/></svg>`;
  const snowman = `<svg viewBox="0 0 60 88"><g class="sn-b1"><circle class="sn-shade" cx="30" cy="69" r="19"/><circle class="sn-snow" cx="29" cy="68" r="18"/></g><g class="sn-b2"><path d="M17 44 3 34M4 39l2-5-4-2M43 44l14-9M56 40l-2-5 4-2" stroke="#6b452c" stroke-width="2" stroke-linecap="round" fill="none"/><circle class="sn-shade" cx="30" cy="43" r="14"/><circle class="sn-snow" cx="29.300" cy="42.300" r="13.300"/><circle cx="30" cy="39" r="1.500" fill="#2a2a30"/><circle cx="30" cy="46" r="1.500" fill="#2a2a30"/></g><g class="sn-b3"><circle class="sn-shade" cx="30" cy="22" r="10.600"/><circle class="sn-snow" cx="29.500" cy="21.500" r="10"/><circle cx="26" cy="19" r="1.300" fill="#2a2a30"/><circle cx="33" cy="19" r="1.300" fill="#2a2a30"/><path d="m29 22 11 2-11 2Z" fill="#f58a1f"/><path d="M19 30c7 4 15 4 22 0l1 4c-2 1-4 2-6 2l2 9-5 1-2-9c-5 0-9-1-13-3Z" fill="#d9230c"/><path d="M19 12h22v2.600H19ZM23 1h14v12H23Z" fill="#26262c"/><path d="M23 9h14v3H23Z" fill="#d9230c"/></g></svg>`;
  const cabin = `<svg viewBox="0 0 110 84"><g class="sn-shade"><circle class="sn-smoke" cx="80" cy="12" r="5"/><circle class="sn-smoke" cx="80" cy="12" r="5" style="animation-delay:-1.700s"/><circle class="sn-smoke" cx="80" cy="12" r="5" style="animation-delay:-3.400s"/></g><path d="M74 14h12v24H74Z" fill="#7a4a3a"/><path d="M14 44h82v40H14Z" fill="#8c5a34"/><path d="M14 54h82M14 64h82M14 74h82" stroke="#6b4226" stroke-width="1.500"/><path d="M55 10 4 48h102Z" fill="#6b4226"/><path class="sn-shade" d="M55 5 0 46c4 6 8 2 12 5 5 3 8-3 13 0l30-24 30 24c4-3 8 3 13 0 4-3 8 1 12-5Z"/><path class="sn-snow" d="M55 3 0 44c4 6 8 2 12 5 5 3 8-3 13 0l30-24 30 24c4-3 8 3 13 0 4-3 8 1 12-5Z"/><path class="sn-snow" d="M72 14c0-5 16-5 16 0v3H72Z"/><path d="M46 60h18v24H46Z" fill="#5a2a1c"/><circle cx="55" cy="67" r="5" fill="none" stroke="#12a26a" stroke-width="3"/><circle cx="55" cy="72" r="1.600" fill="#d9230c"/><g class="sn-flicker"><path d="M22 57h16v14H22ZM72 57h16v14H72Z" fill="#ffd27a"/></g><path d="M30 57v14M22 64h16M80 57v14M72 64h16" stroke="#5a2a1c" stroke-width="1.500"/></svg>`;
  const sock = (c) => `<path d="M-7 2H7V22c0 4 3 5 8 7 5 3 4 10-3 10H1C-5 39-7 35-7 30Z" fill="${c}"/><path d="M7 27c4 0 9 3 8 8-1 3-3 4-6 4H6c-2-4-2-8 1-12Z" fill="#fff" opacity=".85"/><rect x="-9.500" y="-1" width="19" height="8" rx="3.500" fill="#fff" stroke="var(--shade)"/>`;
  const cane = '<svg viewBox="0 0 24 60"><path id="sn-cane" d="M8 58V17C8 3 21 3 21 16v3" fill="none" stroke="#fff" stroke-width="6.500" stroke-linecap="round"/><path d="M8 58V17C8 3 21 3 21 16v3" fill="none" stroke="#d9230c" stroke-width="6.500" stroke-dasharray="5 6"/></svg>';

  const ledge = (g, seed) => {
    const w = g.R - g.L;
    const it = g.put(drift(seed, 7, 7, 120)(w), { x: g.L, y: -7 / g.s, w: w / g.s });
    it.style.transformOrigin = '50% 50%';
    g.on((p) => { it.style.transform = `scaleY(${soft(seg(p, 0, 0.3)).toFixed(3)})`; });
  };

  // Results to Work: he flies over the village and tosses a present down every chimney; the windows light up when it lands
  const house = (wall, trim, kind) => {
    const pane = (x, y, w = 11, h = 12) => `<g><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="1" fill="#4c5a73"/><rect class="sn-lit" x="${x}" y="${y}" width="${w}" height="${h}" rx="1" fill="#ffd061"/><path d="M${x + w / 2} ${y}v${h}M${x} ${y + h / 2}h${w}" stroke="${trim}" stroke-width="1.300"/><path class="sn-snow" d="M${x - 1.500} ${y + h}h${w + 3}v2h-${w + 3}Z"/></g>`;
    const door = (x) => `<path d="M${x} 80V66a5.500 5.500 0 0 1 11 0v14Z" fill="${trim}"/><circle cx="${x + 5.500}" cy="67" r="3.200" fill="none" stroke="#12a26a" stroke-width="1.800"/><circle cx="${x + 5.500}" cy="70.200" r="1" fill="#ff3b1f"/>`;
    const chimney = (x, y, h) => `<path d="M${x} ${y}h15v${h}h-15Z" fill="#a5533c"/><path d="M${x} ${y + 6}h15M${x} ${y + 12}h15M${x + 5} ${y}v6M${x + 10} ${y + 6}v6" stroke="#7d3b29" stroke-width="1"/><path class="sn-snow" d="M${x - 2} ${y + 1.500}c0-4 19-4 19 0v2.500h-19Z"/>`;
    const roof = (d, snow) => `<path d="${d}" fill="${trim}"/><path class="sn-shade" d="${snow}" transform="translate(0 1.500)"/><path class="sn-snow" d="${snow}"/>`;
    return `<svg viewBox="0 0 90 80">${[
      `${chimney(58, 12, 30)}<path d="M12 44h66v36H12Z" fill="${wall}"/>${roof('M45 20 4 50h82Z', 'M45 14 1 47c3 5 7 2 11 4 4 2 7-2 11 0l22-17 22 17c4-2 7 2 11 0 4-2 8 1 11-4Z')}${pane(20, 56)}${pane(59, 56)}${door(39.5)}`,
      `${chimney(56, 4, 30)}<path d="M20 34h50v46H20Z" fill="${wall}"/>${roof('M45 12 13 40h64Z', 'M45 6 10 36c3 5 6 2 10 4 3 2 6-2 9 0l16-14 16 14c3-2 6 2 9 0 4-2 7 1 10-4Z')}${pane(27, 45, 10, 10)}${pane(53, 45, 10, 10)}${pane(52, 62, 12, 11)}${door(28)}`,
      `${chimney(17, 14, 30)}<path d="M6 46h78v34H6Z" fill="${wall}"/>${roof('M16 24h58l14 26H2Z', 'M15 20h60l13 25c-3 5-7 1-11 3-4 3-8-2-12 0-4 3-8-2-12 0-4 3-8-2-12 0-4 3-8-2-12 0-4 3-8-2-12 0-4 2-9 2-15-3Z')}${pane(14, 56)}${pane(65, 56)}${pane(48, 56)}${door(30)}`,
    ][kind]}</svg>`;
  };
  const chimneyAt = [65.5, 63.5, 24.5];   // middle of each kind's chimney, and how high its top is above the ground
  const chimneyTop = [68, 76, 66];
  gap(0, (g) => {
    k.lines[0].style.borderTopColor = 'transparent';
    const floor = -36;                      // the village stands a little below the line, so he has sky to fly in
    const wide = g.R - g.L;
    const street = g.put(drift(71, 9, 8, 150)(wide), { x: g.L, y: floor - 8 / g.s, w: wide / g.s });
    street.style.transformOrigin = '50% 50%';
    g.on((p) => { street.style.transform = `scaleY(${soft(seg(p, -0.05, 0.2)).toFixed(3)})`; });
    const W = 196;
    const from = 0.12;
    const to = 0.96;
    const walls = ['#c9573c', '#e6c48f', '#6f9a86', '#d98a4e', '#8aa3c4', '#e2b1a0'];
    const n = g.s < 1 ? 3 : 6;
    const set = [['#d9230c', '#ffe08a'], ['#12a26a', '#fff'], ['#3b82f6', '#fff'], ['#ffb52e', '#d9230c']];
    const homes = Array.from({ length: n }, (_, i) => {
      const kind = [0, 1, 2][i % 3];
      const size = 66 + (i % 2) * 5;
      const x = g.L + wide * ((i + 0.5) / n) - (size * g.s) / 2 + [0, 14, -10][i % 3] * g.s;
      return { i, kind, size, x, unit: size / 90 };
    });
    // the presents first, so they go down behind the chimney's edge
    homes.forEach((h) => {
      const px = h.x + chimneyAt[h.kind] * h.unit * g.s;
      const top = floor + chimneyTop[h.kind] * h.unit;
      const it = g.put(gift(...set[h.i % 4]), { x: px - 7.5 * g.s, y: top, w: 15 });
      const t0 = lerp(from, to, (px + W * g.s * 0.9 + 20) / (g.W + W * g.s + 40));   // when his sack is over this chimney
      h.at = t0 + 0.075;
      const up = 90 - top;
      g.on((p) => {
        const t = seg(p, t0, h.at);
        const y = t < 0.86 ? up * (1 - (t / 0.86) ** 2) + Math.sin((t / 0.86) * Math.PI) * 12 : -((t - 0.86) / 0.14) * 16;
        it.style.opacity = t > 0 && t < 1 ? 1 : 0;
        it.style.transform = `translate(${((1 - t) * 16 * g.s).toFixed(1)}px, ${(-y * g.s).toFixed(1)}px) rotate(${((1 - seg(t, 0, 0.8)) * 200).toFixed(0)}deg)`;
      });
    });
    const trees = g.s < 1 ? [0.34, 0.67] : [0.005, 0.172, 0.335, 0.503, 0.668, 0.84, 0.97];
    trees.forEach((x, i) => grow(g, pine(i % 3 === 1 ? 2 : 1), { x: g.L + wide * x - 14 * g.s, y: floor, w: 25 + (i % 3) * 5 }, 0.02 + i * 0.01, 0.2 + i * 0.01));
    homes.forEach((h) => {
      const it = grow(g, house(walls[h.i], h.i % 2 ? '#6b4226' : '#5a2a1c', h.kind), { x: h.x, y: floor, w: h.size }, h.i * 0.012, 0.16 + h.i * 0.012);
      const lit = [...it.querySelectorAll('.sn-lit')];
      const puff = g.put('<svg viewBox="-20 -20 40 40"><g class="sn-snow" stroke="var(--shade)" stroke-width="1"><circle cx="-8" cy="2" r="5"/><circle cx="7" cy="1" r="6"/><circle cy="-5" r="7"/></g></svg>', { x: h.x + (chimneyAt[h.kind] * h.unit - 13) * g.s, y: floor + chimneyTop[h.kind] * h.unit - 8, w: 26 });
      g.on((p) => {
        const on = seg(p, h.at, h.at + 0.03);
        lit.forEach((l) => { l.style.opacity = on; });
        it.classList.toggle('sn-home', on > 0.5);
        const t = seg(p, h.at - 0.008, h.at + 0.06);
        puff.style.opacity = t > 0 ? (1 - t) * 0.95 : 0;
        puff.style.transform = `translateY(${(-16 * t * g.s).toFixed(1)}px) scale(${(0.4 + t * 0.8).toFixed(2)})`;
      });
    });
    g.ride(flying, { w: W, from, to, y: (t) => 50 + Math.sin(t * 11) * 4, tilt: (t) => -Math.cos(t * 11) * 2.5 });
  });

  // Work to How I work: a snowman puts itself together
  gap(1, (g) => {
    ledge(g, 83);
    const man = g.put(snowman, { x: g.R - 70 * g.s, w: 60 });
    const [a, b, c] = ['.sn-b1', '.sn-b2', '.sn-b3'].map((s) => man.querySelector(s));
    g.on((p) => {
      const r = 1 - soft(seg(p, 0.08, 0.34));
      a.setAttribute('transform', `translate(${(-260 * r).toFixed(1)} 0) rotate(${(-500 * r).toFixed(0)} 30 69)`);
      b.setAttribute('transform', `translate(0 ${(-90 * (1 - back(seg(p, 0.3, 0.46)))).toFixed(1)})`);
      b.style.opacity = seg(p, 0.3, 0.34);
      c.setAttribute('transform', `translate(0 ${(-90 * (1 - back(seg(p, 0.42, 0.56)))).toFixed(1)})`);
      c.style.opacity = seg(p, 0.42, 0.46);
    });
    grow(g, pine(), { x: g.L, w: 46 }, 0.12, 0.38);
    grow(g, pine(), { x: g.L + 38 * g.s, w: 32 }, 0.18, 0.42);
  });

  // How I work to What I make: Santa again, up in the air, past the moon
  gap(2, (g) => {
    const moon = g.put('<svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="49" fill="#f3e3b0" opacity=".25"/><circle cx="50" cy="50" r="38" fill="#f7e7b2"/><g fill="#e3cd8d"><circle cx="38" cy="42" r="7"/><circle cx="60" cy="60" r="9"/><circle cx="62" cy="34" r="4"/></g></svg>', { x: g.L + (g.R - g.L) * 0.62, y: -46, w: 92 });
    g.on((p) => { moon.style.opacity = soft(seg(p, 0.05, 0.3)); moon.style.transform = `translateY(${(24 - 40 * p).toFixed(1)}px)`; });
    g.ride(flying, { w: 230, dir: -1, y: (t) => -18 + Math.sin(t * Math.PI) * 44, tilt: (t) => Math.cos(t * Math.PI) * 9 });
  });

  // What I make to About: stockings on a line
  gap(3, (g) => {
    const colors = ['#d9230c', '#12a26a', '#3b82f6', '#ffb52e'];
    hangLine(g, (i) => (i % 2 ? `<g transform="scale(${g.s})">${sock(colors[(i >> 1) % 4])}</g>` : bulb(lamp[i % 4], i, 0.9 * g.s)), { span: g.s < 1 ? 342 : 290, sag: 13, h: 70, skip: underHat(g) });
  });

  // About to Contact: the last run, and candy canes that spring up behind it
  gap(4, (g) => {
    ledge(g, 97);
    const n = g.s < 1 ? 5 : 9;
    for (let i = 0; i < n; i += 1) {
      const x = g.L + ((i + 0.5) / n) * (g.R - g.L);
      const t0 = 0.1 + 0.82 * ((g.W - x + 270 * g.s) / (g.W + 300 * g.s)) - 0.02;
      grow(g, cane, { x, w: 17 }, t0, t0 + 0.09);
    }
    g.ride(sleigh, { w: 270, dir: -1, y: () => 3 });
  });

  // Above the footer: the village
  gap(5, (g) => {
    ledge(g, 113);
    const w = g.R - g.L;
    const row = g.s < 1
      ? [[pine(), 0.02, 40], [cabin, 0.14, 108], [pine(2), 0.42, 56], [snowman, 0.62, 44], [pine(), 0.78, 44], [pine(), 0.9, 30]]
      : [[pine(), 0, 44], [pine(), 0.035, 60], [cabin, 0.1, 104], [pine(), 0.2, 40], [pine(2), 0.27, 64], [snowman, 0.36, 48], [cabin, 0.63, 92], [pine(), 0.72, 52], [pine(), 0.76, 38], [cabin, 0.82, 104], [pine(), 0.92, 58], [pine(), 0.965, 40]];
    row.forEach(([art, x, size], i) => grow(g, art, { x: g.L + x * w, w: size }, 0.02 + i * 0.012, 0.16 + i * 0.012));
  });

  // ---------- Snow over the whole page ----------
  sky((s) => {
    const flake = (y) => {
      const z = Math.random() ** 1.7;   // most are small and far away
      return { x: rnd(0, s.w), y, r: 1.3 + z * 5.2, v: 18 + z * 36, sway: rnd(8, 26), ph: rnd(0, 6.3), a: rnd(0, 6.3), spin: rnd(-0.5, 0.5), px: 0 };
    };
    const flakes = Array.from({ length: Math.round(Math.min(120, (s.w * s.h) / (small.matches ? 7000 : 10500))) }, () => flake(rnd(-40, s.h)));
    let was = scrollY;
    return (dt) => {
      const { c } = s;
      const dark = isDark();
      c.fillStyle = dark ? '#fff' : '#aebdd4';
      c.strokeStyle = dark ? '#fff' : '#9fb1cc';
      c.lineCap = 'round';
      const slid = Math.max(-200, Math.min(200, s.top - was));   // near flakes pass faster than far ones when you scroll
      was = s.top;
      for (const f of flakes) {
        f.y += f.v * dt - slid * (0.12 + f.r * 0.07);
        f.a += f.spin * dt;
        const x = f.x + Math.sin(s.t * 0.6 + f.ph) * f.sway + f.px;
        const dx = x - s.mx;
        const d = Math.hypot(dx, f.y - s.my);   // flakes drift out of the way of the mouse
        f.px += ((d < 120 ? (1 - d / 120) * Math.sign(dx || 1) * 60 : 0) - f.px) * Math.min(1, dt * 3);
        if (f.y > s.h + 12) Object.assign(f, flake(-12), { see: undefined });
        else if (f.y < -60) Object.assign(f, flake(s.h + 8), { see: undefined });
        c.globalAlpha = s.see(f, x, f.y, dt) * (dark ? 0.22 + f.r * 0.09 : 0.45 + f.r * 0.08);
        if (f.r < 4) { c.beginPath(); c.arc(x, f.y, f.r * 0.72, 0, 6.3); c.fill(); continue; }
        c.lineWidth = 1.2;   // the near ones are real six-armed flakes
        c.save();
        c.translate(x, f.y);
        c.rotate(f.a);
        c.beginPath();
        const l = f.r * 1.35;
        for (let n = 0; n < 6; n += 1) {
          c.rotate(Math.PI / 3);
          c.moveTo(0, 0); c.lineTo(l, 0);
          c.moveTo(l * 0.55, 0); c.lineTo(l * 0.85, l * 0.28);
          c.moveTo(l * 0.55, 0); c.lineTo(l * 0.85, -l * 0.28);
        }
        c.stroke();
        c.restore();
      }
    };
  });
}
