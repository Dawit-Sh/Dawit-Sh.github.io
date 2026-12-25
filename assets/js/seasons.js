// Holiday decorations for the homepage. main.js loads this file only on the days it's needed
// (the dates are in its HOLIDAYS list), so the rest of the year it costs nothing.
// Everything here is decoration: hidden from screen readers, never clickable, behind the text.
// With reduced motion there is nothing that falls, flies or blinks; the still pieces stay.

const root = document.documentElement;
const hero = document.querySelector('.hero');
const strip = document.querySelector('.strip');
const reel = document.querySelector('.hero-reel');
const mark = document.querySelector('.mark');
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const small = matchMedia('(max-width: 860px)');
const isDark = () => root.dataset.theme === 'dark';
const rnd = (a, b) => a + Math.random() * (b - a);

// The same "random" shape on every visit, so the edges don't jump on resize
const seeded = (n) => () => { n = (n * 16807) % 2147483647; return (n - 1) / 2147483646; };

function add(parent, cls, html = '') {
  const el = document.createElement('span');
  el.className = `sn ${cls}`;
  el.setAttribute('aria-hidden', 'true');
  el.innerHTML = html;
  parent.append(el);
  return el;
}

// Draws `make(width)` into an element and again whenever its width changes
function fit(el, make) {
  let was = 0;
  new ResizeObserver(() => {
    const w = Math.round(el.offsetWidth);
    if (!w || w === was) return;
    was = w;
    el.innerHTML = make(w);
  }).observe(el);
}

// ---------- A canvas behind the hero's text; it only runs while the hero is on screen ----------
function stage(scene) {
  if (calm) return;
  const canvas = document.createElement('canvas');
  canvas.className = 'sn sn-sky';
  canvas.setAttribute('aria-hidden', 'true');
  hero.append(canvas);
  const c = canvas.getContext('2d');
  const s = { c, w: 0, h: 0, mx: -999, my: -999, t: 0 };
  let words = [];
  // 1 in the open, less behind the words, so they stay easy to read
  s.clear = (x, y) => (words.some((r) => x > r.l && x < r.r && y > r.t && y < r.b) ? 0.3 : 1);
  const size = () => {
    const o = canvas.getBoundingClientRect();
    words = [...hero.querySelectorAll('.status, h1, .lede, .cta .btn')].map((el) => {
      const b = el.getBoundingClientRect();
      return { l: b.left - o.left - 8, r: b.right - o.left + 8, t: b.top - o.top - 4, b: b.bottom - o.top + 4 };
    });
    const d = Math.min(2, devicePixelRatio || 1);
    s.w = canvas.offsetWidth;
    s.h = canvas.offsetHeight;
    canvas.width = s.w * d;
    canvas.height = s.h * d;
    c.setTransform(d, 0, 0, d, 0, 0);
  };
  size();
  new ResizeObserver(size).observe(canvas);
  const draw = scene(s);
  let frame = 0;
  let last = 0;
  let near = false;
  const loop = (now) => {
    const dt = Math.min(0.05, (now - last) / 1000 || 0.016);
    last = now;
    s.t += dt;
    c.clearRect(0, 0, s.w, s.h);
    draw(dt);
    frame = near ? requestAnimationFrame(loop) : 0;
  };
  new IntersectionObserver(([e]) => {
    near = e.isIntersecting;
    if (near && !frame) { last = 0; frame = requestAnimationFrame(loop); }
  }).observe(canvas);
  hero.addEventListener('pointermove', (e) => {
    const r = canvas.getBoundingClientRect();
    s.mx = e.clientX - r.left;
    s.my = e.clientY - r.top;
  });
  hero.addEventListener('pointerleave', () => { s.mx = -999; s.my = -999; });
}

// ---------- A wire hung under the top bar, with things on it ----------
// `hang(i)` returns the drawing for the i-th place on the wire, drawn around 0,0 with its top at the wire
function garland(hang, { span = 190, sag = 20, per = 5 } = {}) {
  const el = add(hero, 'sn-wire');
  fit(el, (w) => {
    const n = Math.max(2, Math.round(w / span));
    const step = w / n;
    let wire = 'M0 0';
    let out = '';
    let i = 0;
    for (let k = 0; k < n; k += 1) {
      const x0 = k * step;
      const dip = sag * (k % 2 ? 0.8 : 1);
      wire += `Q${(x0 + step / 2).toFixed(1)} ${(dip * 2).toFixed(1)} ${(x0 + step).toFixed(1)} 0`;
      for (let j = 0; j < per; j += 1) {
        const t = (j + 0.5) / per;
        const x = x0 + step * t;
        const y = 4 * dip * t * (1 - t);
        const lean = Math.atan2(4 * dip * (1 - 2 * t), step) * 57.3;
        out += `<g transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${lean.toFixed(1)})"><g class="sn-swing" style="animation-delay:${(-(i * 0.37) % 4).toFixed(2)}s">${hang(i)}</g></g>`;
        i += 1;
      }
    }
    return `<svg width="${w}" height="64" viewBox="0 0 ${w} 64"><path class="sn-cord" d="${wire}"/>${out}</svg>`;
  });
}

const bulb = (color, i, s = 1) => `<g transform="scale(${s})"><circle class="sn-glow" cy="11" r="15" fill="${color}" style="animation-delay:${(-(i * 1.31) % 3.2).toFixed(2)}s"/>`
  + `<rect class="sn-cap" x="-2.6" y="-1" width="5.2" height="5" rx="1"/>`
  + `<path d="M-3.4 4C-6 8-5 14 0 17 5 14 6 8 3.4 4Z" fill="${color}"/><path d="M-1.9 6.6C-3 9-2.6 11.4-1.4 12.8" stroke="#fff" stroke-opacity=".7" stroke-width="1.1" stroke-linecap="round" fill="none"/></g>`;

// ---------- A hat for the photo in the top bar ----------
function hat(svg) {
  const img = mark?.querySelector('img');
  if (!img) return;
  const holder = document.createElement('span');
  holder.className = 'sn-head';
  img.replaceWith(holder);
  holder.append(img);
  add(holder, 'sn-hat', svg);
}

// ---------- Christmas: lights, snow, and snow that settles on the film strip and the showreel ----------
function christmas() {
  const colors = ['#ff3b1f', '#ffb52e', '#12a26a', '#3b82f6'];
  garland((i) => bulb(colors[i % 4], i));

  hat('<svg viewBox="0 0 64 50"><path d="M9 37C12 15 28 4 45 9c9 3 13 11 13 19-5-6-11-7-15-4l7 13Z" fill="#d9230c"/><path d="M43 24c-3 2-3 6-1 13h8Z" fill="#a81a08"/><rect x="4" y="34" width="50" height="11" rx="5.5" fill="#fff" stroke="#c9d2df"/><circle cx="58" cy="30" r="5.6" fill="#fff" stroke="#c9d2df"/></svg>');

  // Snow lying along an edge: a soft bumpy top, and an uneven lower edge hanging over the side
  const drift = (seed, up, down) => (w) => {
    const r = seeded(seed);
    const pts = (gap, lo, hi) => {
      const n = Math.max(3, Math.round(w / gap));
      return Array.from({ length: n + 1 }, (_, i) => [(i / n) * w, i === 0 || i === n ? 0 : lo + r() * (hi - lo)]);
    };
    const curve = (p) => p.slice(1).map(([x, y], i) => {
      const mid = (p[i][0] + x) / 2;
      return `C${mid.toFixed(1)} ${p[i][1].toFixed(1)} ${mid.toFixed(1)} ${y.toFixed(1)} ${x.toFixed(1)} ${y.toFixed(1)}`;
    }).join('');
    const top = pts(90, -up, -up * 0.35);
    const low = pts(26, down * 0.25, down).reverse();
    const d = `M0 0${curve(top)}L${w} 0${curve(low)}Z`;
    return `<svg width="${w}" height="${up + down}" viewBox="0 ${-up} ${w} ${up + down}"><path class="sn-shade" d="${d}" transform="translate(0 1.6)"/><path class="sn-snow" d="${d}"/></svg>`;
  };
  fit(add(strip, 'sn-drift on-strip'), drift(11, 12, 20));
  fit(add(reel, 'sn-drift on-reel'), drift(29, 9, 15));
  const cta = document.querySelector('.cta .btn');
  if (cta) fit(add(cta, 'sn-drift on-btn'), drift(5, 5, 8));

  stage((s) => {
    const count = () => Math.round(Math.min(110, (s.w * s.h) / (small.matches ? 7500 : 9500)));
    const flake = (y) => {
      const z = Math.random() ** 1.7; // most are small and far away
      return { x: rnd(0, s.w), y, r: 1.3 + z * 5.2, v: 16 + z * 34, sway: rnd(8, 26), ph: rnd(0, 6.3), a: rnd(0, 6.3), spin: rnd(-0.5, 0.5), px: 0 };
    };
    const flakes = Array.from({ length: count() }, () => flake(rnd(-40, s.h)));
    return (dt) => {
      const { c } = s;
      c.fillStyle = isDark() ? '#fff' : '#aebdd4';
      c.strokeStyle = isDark() ? '#fff' : '#9fb1cc';
      c.lineCap = 'round';
      for (const f of flakes) {
        f.y += f.v * dt;
        f.a += f.spin * dt;
        // flakes drift out of the way of the mouse
        const x = f.x + Math.sin(s.t * 0.6 + f.ph) * f.sway + f.px;
        const dx = x - s.mx;
        const dy = f.y - s.my;
        const near = Math.hypot(dx, dy);
        const push = near < 120 ? (1 - near / 120) * Math.sign(dx || 1) * 60 : 0;
        f.px += (push - f.px) * Math.min(1, dt * 3);
        if (f.y > s.h + 10) Object.assign(f, flake(-12));
        // glides between the two, so a flake never blinks
        f.see = (f.see ?? 1) + (s.clear(x, f.y) - (f.see ?? 1)) * Math.min(1, dt * 3);
        c.globalAlpha = f.see * (isDark() ? 0.25 + f.r * 0.09 : 0.45 + f.r * 0.08);
        if (f.r < 4) {
          c.beginPath();
          c.arc(x, f.y, f.r * 0.72, 0, 6.3);
          c.fill();
        } else { // the near ones are real six-armed flakes
          c.lineWidth = 1.2;
          c.save();
          c.translate(x, f.y);
          c.rotate(f.a);
          c.beginPath();
          for (let k = 0; k < 6; k += 1) {
            c.rotate(Math.PI / 3);
            const l = f.r * 1.35;
            c.moveTo(0, 0);
            c.lineTo(l, 0);
            c.moveTo(l * 0.55, 0);
            c.lineTo(l * 0.85, l * 0.28);
            c.moveTo(l * 0.55, 0);
            c.lineTo(l * 0.85, -l * 0.28);
          }
          c.stroke();
          c.restore();
        }
      }
      c.globalAlpha = 1;
    };
  });
}

// ---------- New Year: gold lights, and fireworks that burst out of the dotted grid ----------
function newyear() {
  const colors = ['#f2b01e', '#ffd978', '#ff3b1f'];
  garland((i) => bulb(colors[i % 3], i));

  hat('<svg viewBox="0 0 64 58"><path d="M12 48 34 8l18 40Z" fill="#f2b01e"/><path d="m21 32 23-2 4 9-32 2Z" fill="#d9230c"/><ellipse cx="32" cy="48.500" rx="20.500" ry="4.500" fill="#c98a06"/><circle cx="34" cy="8" r="6" fill="#d9230c"/><circle cx="33" cy="23" r="2.200" fill="#fff"/><circle cx="26" cy="44" r="2.200" fill="#fff"/><circle cx="41" cy="43.500" r="2.200" fill="#fff"/></svg>');

  stage((s) => {
    const G = 44; // the grid's square, as in main.css
    const inks = [['#e89c0c', '#f7c548'], ['#ff3b1f', '#ff8a5c'], ['#e89c0c', '#ff3b1f']];
    const sparks = [];
    let next = 0.5;
    const burst = () => {
      // it opens on one of the grid's dots
      const x = s.w / 2 + Math.round(rnd(-0.46, 0.46) * (s.w / G)) * G;
      const y = Math.round(rnd(0.12, 0.6) * (s.h / G)) * G + 22;
      const ink = inks[Math.floor(Math.random() * inks.length)];
      const far = rnd(0.75, 1.25) * (small.matches ? 0.7 : 1);
      [[30, 270], [20, 170], [10, 80]].forEach(([n, v], ring) => {
        const off = Math.random();
        for (let i = 0; i < n; i += 1) {
          const a = ((i + off) / n) * Math.PI * 2;
          sparks.push({ x, y, vx: Math.cos(a) * v * far, vy: Math.sin(a) * v * far, life: 0, max: rnd(1.5, 2.1), c: ink[ring % 2] });
        }
      });
    };
    // a little confetti in the air as well
    const bit = (y) => ({ x: rnd(0, s.w), y, v: rnd(22, 46), ph: rnd(0, 6.3), w: rnd(4, 7), c: ['#f2b01e', '#ff3b1f', '#f7c548', '#12a26a'][Math.floor(rnd(0, 4))] });
    const bits = Array.from({ length: small.matches ? 16 : 34 }, () => bit(rnd(-40, s.h)));
    return (dt) => {
      const { c } = s;
      next -= dt;
      if (next <= 0) { burst(); next = rnd(1.1, 2.6); }
      for (const b of bits) {
        b.y += b.v * dt;
        if (b.y > s.h + 10) Object.assign(b, bit(-10));
        c.save();
        c.translate(b.x + Math.sin(s.t + b.ph) * 18, b.y);
        c.rotate(s.t * 0.8 + b.ph);
        c.scale(1, Math.cos(s.t * 3 + b.ph));
        c.globalAlpha = 0.75 * s.clear(b.x, b.y);
        c.fillStyle = b.c;
        c.fillRect(-b.w / 2, -b.w / 4, b.w, b.w / 2);
        c.restore();
      }
      const drag = Math.exp(-1.7 * dt);
      for (let i = sparks.length - 1; i >= 0; i -= 1) {
        const p = sparks[i];
        p.life += dt;
        if (p.life > p.max) { sparks.splice(i, 1); continue; }
        p.vx *= drag;
        p.vy = p.vy * drag + 26 * dt;
        p.x += p.vx * dt;
        p.y += p.vy * dt;
        const k = 1 - p.life / p.max;
        c.globalAlpha = Math.min(1, k * 1.6) * s.clear(p.x, p.y);
        c.strokeStyle = p.c;
        c.fillStyle = p.c;
        c.lineWidth = 1.4;
        c.beginPath();
        c.moveTo(p.x, p.y);
        c.lineTo(p.x - p.vx * 0.09, p.y - p.vy * 0.09);
        c.stroke();
        c.beginPath();
        c.arc(p.x, p.y, 1.1 + k * 1.2, 0, 6.3);
        c.fill();
      }
      c.globalAlpha = 1;
    };
  });
}

// ---------- Halloween: pumpkins on the wire, bats, a shy spider, and the film strip drips ----------
function halloween() {
  const pumpkin = (i) => `<g transform="scale(1.12)"><circle class="sn-glow" cy="13" r="19" fill="#ff8a1f" style="animation-delay:${(-(i * 1.31) % 3.2).toFixed(2)}s"/><path d="M0 0v5" stroke="#3f7d3a" stroke-width="2.600" stroke-linecap="round"/><ellipse cx="-5" cy="13" rx="6" ry="7.800" fill="#e8650d"/><ellipse cx="5" cy="13" rx="6" ry="7.800" fill="#e8650d"/><ellipse cy="13" rx="5.600" ry="8.400" fill="#f77f1b"/>`
    + '<path d="m-6.200 11.600 2.300-3.200 2 3.200ZM6.200 11.600 3.900 8.400l-2 3.200ZM-6.600 14.200c2 1 3.200 1 4.400.6l.9 1.500 1.300-1.200 1.300 1.200.9-1.500c1.200.4 2.400.4 4.400-.6-1 4-3.800 5.400-6.600 5.400s-5.600-1.400-6.600-5.400Z" fill="#ffe27a"/></g>';
  garland((i) => (i % 3 === 1 ? pumpkin(i) : bulb(i % 3 ? '#8b46d8' : '#ff8a1f', i, 0.82)), { per: 3, span: 170, sag: 17 });

  hat('<svg viewBox="0 0 64 54"><path d="M17 42C21 30 25 13 41 3c-2 9 3 25 8 39Z" fill="#6b3fa0"/><path d="M19.500 35c9 3.500 18 3.500 27.200 0L49 42c-10 4-22 4-32 0Z" fill="#ff8a1f"/><ellipse cx="33" cy="43.500" rx="29" ry="6" fill="#55308a"/><path d="M17 42c10 4 22 4 32 0l-2.300-7c-9.200 3.500-18.200 3.500-27.200 0Z" fill="#ff8a1f"/><rect x="29.500" y="36.500" width="7.500" height="6.500" rx="1" fill="none" stroke="#ffe27a" stroke-width="1.800"/></svg>');

  // The strip's own red runs down from its lower edge
  fit(add(strip, 'sn-drip'), (w) => {
    const r = seeded(7);
    let d = `M0 -2H${w}V3`;
    let x = w;
    while (x > 0) {
      const gap = 16 + r() * 44;
      const wide = 7 + r() * 8;
      const long = 8 + r() ** 2 * 42;
      const a = Math.max(0, x - gap);
      const b = Math.max(0, a - wide);
      d += `C${x - gap * 0.4} 3 ${a + gap * 0.3} 3 ${a} 9V${long.toFixed(1)}A${((a - b) / 2).toFixed(1)} ${((a - b) / 2).toFixed(1)} 0 0 1 ${b} ${long.toFixed(1)}V9`;
      x = b;
    }
    return `<svg width="${w}" height="66" viewBox="0 -2 ${w} 66"><path d="${d}V-2Z"/></svg>`;
  });

  // A cobweb over the showreel's corner
  const web = () => {
    const rays = [0, 18, 37, 56, 74, 90].map((a) => (a * Math.PI) / 180);
    const len = [92, 78, 84, 80, 74, 88];
    const at = (i, k) => `${(Math.cos(rays[i]) * len[i] * k).toFixed(1)} ${(Math.sin(rays[i]) * len[i] * k).toFixed(1)}`;
    const lines = rays.map((_, i) => `M0 0L${at(i, 1)}`).join('');
    const rings = [0.28, 0.5, 0.72, 0.92].map((k) => rays.slice(1).map((_, i) => {
      const m = (rays[i] + rays[i + 1]) / 2;
      const q = ((len[i] + len[i + 1]) / 2) * k * 0.8;
      return `M${at(i, k)}Q${(Math.cos(m) * q).toFixed(1)} ${(Math.sin(m) * q).toFixed(1)} ${at(i + 1, k)}`;
    }).join('')).join('');
    return `<svg width="96" height="96" viewBox="0 0 96 96"><path d="${lines}${rings}"/></svg>`;
  };
  add(reel, 'sn-web', web());

  // The spider climbs back up when the mouse comes close
  const spider = add(hero, 'sn-spider', '<i></i><svg width="34" height="28" viewBox="-17 -12 34 28"><path d="M-4-1C-9-7-13-6-15-1M-5 2c-5-3-9-1-11 4M-5 4c-4 0-7 3-8 8M-3 6c-3 2-4 5-4 8M4-1C9-7 13-6 15-1M5 2c5-3 9-1 11 4M5 4c4 0 7 3 8 8M3 6c3 2 4 5 4 8" fill="none" stroke="currentColor" stroke-width="1.500" stroke-linecap="round"/><ellipse cy="3" rx="6.200" ry="7" fill="currentColor"/><circle cy="-5" r="4" fill="currentColor"/><circle cx="-1.500" cy="-5.500" r="1" fill="#ff3b1f"/><circle cx="1.500" cy="-5.500" r="1" fill="#ff3b1f"/></svg>');
  hero.addEventListener('pointermove', (e) => {
    const r = spider.getBoundingClientRect();
    spider.classList.toggle('shy', Math.abs(e.clientX - r.left - r.width / 2) < 130 && e.clientY < r.bottom + 90);
  });
  hero.addEventListener('pointerleave', () => spider.classList.remove('shy'));

  stage((s) => {
    const bat = (first) => {
      const dir = Math.random() < 0.5 ? 1 : -1;
      const z = Math.random();
      return { dir, x: first ? rnd(0, s.w) : (dir > 0 ? -60 : s.w + 60), y: rnd(0.12, 0.72) * s.h, size: 13 + z * 17, v: 45 + z * 60, ph: rnd(0, 6.3), wait: first ? 0 : rnd(0, 4) };
    };
    const bats = Array.from({ length: small.matches ? 4 : 8 }, () => bat(true));
    return (dt) => {
      const { c } = s;
      c.fillStyle = isDark() ? '#6d5a86' : '#6a5a7c';
      for (const b of bats) {
        if (b.wait > 0) { b.wait -= dt; continue; }
        b.x += b.dir * b.v * dt;
        if (b.x < -80 || b.x > s.w + 80) { Object.assign(b, bat(false)); continue; }
        const flap = Math.sin(s.t * 11 + b.ph) * 0.8 + 0.25;
        c.save();
        b.see = (b.see ?? 1) + (s.clear(b.x, b.y) - (b.see ?? 1)) * Math.min(1, dt * 4);
        c.globalAlpha = b.see * (0.35 + b.size / 60);
        c.translate(b.x, b.y + Math.sin(s.t * 1.3 + b.ph) * 26 - flap * 3);
        c.rotate(b.dir * 0.08);
        c.scale(b.size, b.size);
        c.beginPath();
        for (const k of [-1, 1]) {
          c.moveTo(0, -0.1);
          c.quadraticCurveTo(k * 0.45, -0.1 - 0.5 * flap, k * 1.15, -0.45 * flap);
          c.quadraticCurveTo(k * 0.86, -0.12 * flap, k * 0.8, 0.26 - 0.2 * flap);
          c.quadraticCurveTo(k * 0.6, 0.04 - 0.1 * flap, k * 0.44, 0.28 - 0.08 * flap);
          c.quadraticCurveTo(k * 0.26, 0.08, 0, 0.34);
          c.moveTo(k * 0.02, -0.2);
          c.lineTo(k * 0.13, -0.42);
          c.lineTo(k * 0.16, -0.12);
        }
        c.ellipse(0, 0.02, 0.15, 0.3, 0, 0, 6.3);
        c.fill();
        c.restore();
      }
    };
  });
}

const all = { christmas, newyear, halloween };

export default function decorate(name) {
  if (!Object.hasOwn(all, name) || !hero || !strip || !reel) return;
  const css = document.createElement('link');
  css.rel = 'stylesheet';
  css.href = new URL(`../css/seasons.css${new URL(import.meta.url).search}`, import.meta.url).href;
  css.onload = () => {
    root.dataset.season = name;
    all[name]();
  };
  document.head.append(css);
}
