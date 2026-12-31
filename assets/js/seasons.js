// The holidays, shared part. index.html picks the day and links the holiday's colours before the first paint; main.js then
// loads this file, and this file loads seasons/<name>.js, which builds the scenes with the kit below.
// How it stays light: pictures come as you scroll near them, a scene only runs while it is on screen, characters are
// film strips moved by the compositor, and nothing moves for people who ask for less motion.
const root = document.documentElement;
const media = (q) => window.matchMedia(q).matches;
const still = media('(prefers-reduced-motion: reduce)');
const fine = media('(hover: hover) and (pointer: fine)');
const isPhone = () => innerWidth <= 860;
const isDark = (e = root) => !!e.closest('[data-theme="dark"]');   // the page, or the part of it that e is in: the first screen is dark in both themes
const rnd = (a, b) => a + Math.random() * (b - a);
const pick = (list) => list[Math.floor(Math.random() * list.length)];
const lerp = (a, b, t) => a + (b - a) * t;
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const $ = (sel, from = document) => from.querySelector(sel);
const $$ = (sel, from = document) => [...from.querySelectorAll(sel)];

function add(parent, cls = '', css = '', tag = 'div') {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (css) e.style.cssText = css;
  e.setAttribute('aria-hidden', 'true');
  parent?.append(e);
  return e;
}

// ---------- How fast the holidays run ----------
// The scenes are written in slow time and played TEMPO times quicker: --tempo in seasons.css, one number for the styles and the scripts.
// EASY is for what was quick to begin with (fire, fireworks, a swinging rope): it follows, but only half of the way.
const speed = (name) => parseFloat(getComputedStyle(root).getPropertyValue(name)) || 1;
const TEMPO = speed('--tempo');
const EASY = Math.sqrt(TEMPO);

// ---------- One clock for everything drawn by hand; each drawing stops while its element is off screen ----------
const loops = new Set();
let ticking = 0;
let last = 0;
function tick(now) {
  const dt = Math.min(.05, (now - last) / 1000 || .016);
  last = now;
  let busy = false;
  for (const l of loops) if (l.on) { busy = true; l.fn(dt * l.pace, (now / 1000) * l.pace); }
  ticking = busy ? setTimeout(() => { ticking = requestAnimationFrame(tick); }, 9) : 0;    // the pause: 60 to 80 drawings a second are plenty on a fast screen
}
const wake = () => { if (!ticking && !still) { last = performance.now(); ticking = requestAnimationFrame(tick); } };
function each(el, fn, pace = 1) {    // fn(seconds since the last frame, seconds) while el is on screen
  const l = { fn, pace, on: false };
  loops.add(l);
  new IntersectionObserver(([e]) => { l.on = e.isIntersecting; if (l.on) wake(); }).observe(el);
  return l;
}

function canvas(el, w, h, cap = 2) {  // a canvas sized for the screen's sharpness, drawn in CSS pixels
  const d = Math.min(devicePixelRatio || 1, cap);
  el.width = Math.round(w * d);
  el.height = Math.round(h * d);
  const c = el.getContext('2d');
  c.setTransform(d, 0, 0, d, 0, 0);
  return c;
}
function onWidth(fn) {                // the window got wider or narrower (a phone's address bar only changes the height)
  let w = innerWidth;
  let t;
  addEventListener('resize', () => { clearTimeout(t); t = setTimeout(() => { if (innerWidth !== w) { w = innerWidth; fn(); } }, 200); });
}

// ---------- Pictures: assets/seasons/<name>/, made in _season-art ----------
let base = '';
let art = {};
let v = '';
const url = (id) => `${base}${id}.webp${v}`;
const images = {};
function load(id) {                   // for canvases
  return images[id] ||= new Promise((ok) => {
    const i = new Image();
    i.src = url(id);
    i.decode().then(() => ok(i), () => ok(null));
  });
}
// A picture, w units wide (a unit is one pixel, less on a phone). Several frames become a film strip played by CSS:
// fps in slow time, but once round never takes less than `least` seconds, or legs and arms become a flicker.
function pic(parent, id, { w, fps = 12, least = .4, cls = '', css = '', phase = 0 } = {}) {
  const a = art[id];
  const e = add(parent, `sn-pic ${cls}`, `--w:${w || a.w};aspect-ratio:${a.w}/${a.h};${css}`);
  const i = new Image();
  i.loading = 'lazy';
  i.alt = '';
  i.src = url(id);
  if (a.n) {
    e.classList.add('sn-film');
    e.style.setProperty('--n', a.n);
    const sec = Math.max(a.n / fps / TEMPO, Math.min(a.n / fps, least));
    e.style.setProperty('--sec', `${sec.toFixed(3)}s`);
    e.style.setProperty('--late', `${(-phase * sec).toFixed(3)}s`);
  }
  e.append(i);
  return e;
}
const duo = (parent, id, o = {}) => [pic(parent, `${id}-day`, { ...o, cls: `sn-day ${o.cls || ''}` }), pic(parent, `${id}-night`, { ...o, cls: `sn-night ${o.cls || ''}` })];

// ---------- A scene: it stands in the room the holiday's CSS keeps above a section (--room), and has its own clock ----------
class Scene {
  constructor(el) {
    this.el = el;
    this.live = false;
    this.moves = new Set();
    this.still = still;
  }
  get w() { return this.el.clientWidth; }
  get h() { return this.el.clientHeight; }
  get u() { return parseFloat(getComputedStyle(this.el).getPropertyValue('--px')) || 1; }
  get phone() { return isPhone(); }
  // moves an element; waits with the rest of the scene while it is off screen
  go(el, frames, { ms = 1000, delay = 0, ease = 'linear', loop = 1, alt = false, fill = 'both' } = {}) {
    const a = el.animate(frames, { duration: ms, delay, easing: ease, iterations: loop, direction: alt ? 'alternate' : 'normal', fill });
    a.playbackRate = TEMPO;
    if (still) { if (loop === Infinity) a.cancel(); else a.finish(); return a; }
    this.moves.add(a);
    if (!this.live) a.pause();
    const done = () => this.moves.delete(a);
    a.finished.then(done, done);
    return a;
  }
  run(...a) { return this.go(...a).finished.catch(() => {}); }
  wait(ms) { return still ? Promise.resolve() : this.run(this.el, [], { ms, fill: 'none' }); }
  each(fn) { return still ? null : each(this.el, fn, TEMPO); }
  pic(id, o) { return pic(o?.in || this.el, id, o); }
  duo(id, o) { return duo(o?.in || this.el, id, o); }
  add(cls, css, tag) { return add(this.el, cls, css, tag); }
  set(on) {
    if (this.live === on) return;
    this.live = on;
    this.el.classList.toggle('sn-off', !on);
    for (const a of this.moves) { if (on) a.play(); else a.pause(); }
  }
}
function scene(sel, build, { start = .35, cls = '' } = {}) {
  const host = $(sel);
  if (!host) return;
  let s;
  const make = () => {
    s?.set(false);
    s?.el.remove();
    s = new Scene(add(null, `sn-scene sn-off ${cls}`));
    host.prepend(s.el);
    const play = build(s) || (() => {});
    let begun = false;
    new IntersectionObserver(([e]) => {
      s.set(e.isIntersecting && (begun || e.intersectionRatio >= start));
      if (s.live && !begun) { begun = true; play(); }
    }, { threshold: [0, start] }).observe(s.el);
    if (still) { begun = true; play(); }
  };
  const near = new IntersectionObserver(([e]) => { if (e.isIntersecting) { near.disconnect(); make(); onWidth(make); } }, { rootMargin: '700px 0px' });
  near.observe(host);
}

// ---------- A rope hung under the top bar, with things on it. It swings: nudged by the mouse, by scrolling and by a light breeze ----------
// o: pins (how many swags), sag, strip (a picture that repeats along the rope) and thick, cord (a colour), hang [{id, w, drop, dy}],
//    every (one hanger each so many pixels), glow [colours], top (a drawing under the hangers)
function rope(o) {
  const hero = $('.hero');
  if (!hero) return;
  const box = add(hero, 'sn-rope');
  const cv = add(box, '', '', 'canvas');
  let c, W, H, P, R, hangs, k;
  const pics = {};
  const ids = [o.strip, ...(o.hang || []).map((h) => h.id)].filter(Boolean);
  const STEP = 14;
  function build() {
    W = box.clientWidth;
    H = box.clientHeight;
    k = isPhone() ? .62 : 1;
    c = canvas(cv, W, H);
    const swags = Math.max(1, Math.round(W / (o.swag || 380) / (isPhone() ? .55 : 1)));
    P = [];
    R = [];
    const sag = (o.sag || 60) * k;
    for (let s = 0; s < swags; s++) {
      const x0 = -20 + ((W + 40) * s) / swags;
      const x1 = -20 + ((W + 40) * (s + 1)) / swags;
      const n = Math.round((x1 - x0) / STEP);
      for (let i = s ? 1 : 0; i <= n; i++) {
        const t = i / n;
        const x = lerp(x0, x1, t);
        const y = (o.y ?? 4) + 4 * sag * t * (1 - t) * (s % 2 ? .82 : 1);
        P.push({ x, y, px: x, py: y, pin: i === 0 || i === n });
      }
    }
    for (let i = 1; i < P.length; i++) R.push(Math.hypot(P[i].x - P[i - 1].x, P[i].y - P[i - 1].y));
    const reach = (from, to, by) => {                  // how much rope there is from each point to the nail on either side
      for (let i = from, nail = null, len = 0; i !== to; i += by) {
        if (nail) len += R[by > 0 ? i - 1 : i];
        if (P[i].pin) { nail = P[i]; len = 0; } else if (nail) (P[i].nails ||= []).push([nail, len]);
      }
    };
    reach(0, P.length, 1);
    reach(P.length - 1, -1, -1);
    for (let n = 0; n < 160; n++) {                    // let it hang to rest first: nobody sees it fall, and where it ends is known
      for (const p of P) if (!p.pin) { const vy = (p.y - p.py) * .95; p.py = p.y; p.y += vy + .25; }
      tighten();
    }
    for (const p of P) { p.px = p.x; p.py = p.y; }
    dress();
  }
  function dress() {                                   // hangs the things on it, and keeps every one of them off the film and the words
    hangs = [];
    const list = o.hang || [];
    if (!list.length) return;
    const b = hero.getBoundingClientRect();            // not the box: that slides in from above
    const top = b.top + box.offsetTop;
    const left = b.left + box.offsetLeft;
    const keep = isPhone() ? [] : $$('.fr, .hero .status').map((e) => e.getBoundingClientRect());   // on a phone the film starts right under the bar: there they hang over its top edge
    const tall = (h) => (art[h.id] ? (h.w * k * art[h.id].h) / art[h.id].w : h.w * k) + (h.dy || 0) + 8;
    const gap = Math.round(((o.every || 150) * (isPhone() ? .6 : 1)) / STEP);
    for (let i = Math.round(gap / 2), j = 0; i < P.length - 2; i += gap, j++) {
      let h = list[j % list.length];
      const p = P[i];
      const room = Math.min(...keep.map((v) => (p.x > v.left - left - h.w * k * .5 - 10 && p.x < v.right - left + h.w * k * .5 + 10 ? v.top - top - p.y : 1e4)));
      if (tall(h) + (h.drop || 0) * k > room) {
        h = tall(h) <= room ? h : [...list].sort((q, r) => tall(r) - tall(q)).find((q) => tall(q) <= room);
        if (!h) continue;
        h = { ...h, drop: Math.min(h.drop || 0, (room - tall(h)) / k) };
      }
      hangs.push({ i, a: rnd(-.08, .08), v: 0, lx: p.x, ...h });
    }
  }
  function tighten() {
    for (let n = 0; n < 6; n++) {
      for (let i = 1; i < P.length; i++) {
        const a = P[i - 1];
        const b = P[i];
        const dx = b.x - a.x;
        const dy = b.y - a.y;
        const d = Math.hypot(dx, dy) || 1;
        const f = (d - R[i - 1]) / d / ((a.pin ? 0 : 1) + (b.pin ? 0 : 1) || 1);
        if (!a.pin) { a.x += dx * f; a.y += dy * f; }
        if (!b.pin) { b.x -= dx * f; b.y -= dy * f; }
      }
      for (const q of P) {                             // it cannot stretch, so it hangs the same at any frame rate
        for (const [nail, len] of q.nails || []) {
          const dx = q.x - nail.x;
          const dy = q.y - nail.y;
          const d = Math.hypot(dx, dy);
          if (d > len) { q.x = nail.x + (dx * len) / d; q.y = nail.y + (dy * len) / d; }
        }
      }
    }
  }
  function draw(t) {
    c.clearRect(0, 0, W, H);
    if (o.cord) {
      c.strokeStyle = typeof o.cord === 'function' ? o.cord(isDark(box)) : o.cord;
      c.lineWidth = o.cordWidth || 2;
      c.beginPath();
      P.forEach((p, i) => c[i ? 'lineTo' : 'moveTo'](p.x, p.y));
      c.stroke();
    }
    const im = pics[o.strip];
    if (im) {
      const th = o.thick * k;
      const tile = (th * im.width) / im.height;
      let s = 0;
      for (let i = 1; i < P.length; i++) {
        const a = P[i - 1];
        const b = P[i];
        const len = Math.hypot(b.x - a.x, b.y - a.y);
        const from = (s % tile) / tile;
        s += R[i - 1];
        const cut = Math.min(len + 1.5, (1 - from) * tile);
        c.save();
        c.translate(a.x, a.y);
        c.rotate(Math.atan2(b.y - a.y, b.x - a.x));
        c.drawImage(im, from * im.width, 0, (cut / tile) * im.width, im.height, 0, -th / 2, cut, th);
        if (cut < len + 1.5) c.drawImage(im, 0, 0, ((len + 1.5 - cut) / tile) * im.width, im.height, cut, -th / 2, len + 1.5 - cut, th);
        c.restore();
      }
    }
    if (o.glow) {
      for (let i = 2, j = 0; i < P.length; i += o.glowEvery || 4, j++) {
        const p = P[i];
        const col = o.glow[j % o.glow.length];
        const lum = still ? .8 : .55 + .45 * Math.sin(t * .9 * TEMPO + j * 2.1);
        const y = p.y + (o.glowY || 0) * k + Math.sin(j * 5) * 4;
        c.globalAlpha = lum * (isDark(box) ? .6 : .38);
        c.drawImage(halo(col), p.x - 20 * k, y - 20 * k, 40 * k, 40 * k);
        c.globalAlpha = 1;
        c.fillStyle = col;
        c.beginPath();
        c.ellipse(p.x, y, 3.4 * k, 4.4 * k, 0, 0, 7);
        c.fill();
        c.fillStyle = `rgba(255,255,255,${.35 + lum * .5})`;
        c.beginPath();
        c.arc(p.x - 1 * k, y - 1.4 * k, 1.3 * k, 0, 7);
        c.fill();
      }
    }
    for (const h of hangs) {
      const p = P[h.i];
      const im2 = pics[h.id];
      if (!im2) continue;
      const w = h.w * k;
      const hh = (w * im2.height) / (im2.width / (art[h.id].n || 1));
      const drop = (h.drop || 0) * k;
      c.save();
      c.translate(p.x, p.y);
      c.rotate(h.a);
      if (drop) {
        c.strokeStyle = h.cord || o.thread || 'rgba(190,150,70,.9)';
        c.lineWidth = 1;
        c.beginPath();
        c.moveTo(0, 0);
        c.lineTo(0, drop + 4);
        c.stroke();
      }
      h.under?.(c, w, hh, drop, t, h);
      c.drawImage(im2, 0, 0, im2.width / (art[h.id].n || 1), im2.height, -w / 2, drop + (h.dy || 0), w, hh);
      c.restore();
    }
  }
  let mx = -999;
  let my = 0;
  let mvx = 0;
  let sy = scrollY;
  let gust = 0;
  if (fine && !still) {
    hero.addEventListener('pointermove', (e) => {
      const b = box.getBoundingClientRect();
      const x = e.clientX - b.left;
      mvx = clamp(x - mx, -30, 30) * (mx > -900);
      mx = x;
      my = e.clientY - b.top;
    }, { passive: true });
  }
  function step(dt, t) {
    const s = scrollY;
    gust = lerp(gust, clamp((s - sy) * .02, -1, 1), .2);
    sy = s;
    const g = 900 * dt * dt;
    for (let i = 0; i < P.length; i++) {
      const p = P[i];
      if (p.pin) continue;
      const vx = (p.x - p.px) * .985;
      const vy = (p.y - p.py) * .985;
      p.px = p.x;
      p.py = p.y;
      const breeze = Math.sin(t * .7 * TEMPO + p.x * .004) * Math.sin(t * .23 * TEMPO + p.x * .001) * 26 * dt * dt;
      let fx = 0;
      if (mvx) {
        const d = Math.hypot(p.x - mx, (p.y + 20 - my) * .8);
        if (d < 90) fx = mvx * (1 - d / 90) * .035;
      }
      p.x += vx + breeze + fx;
      p.y += vy + g - gust * .35;
    }
    mvx *= .8;
    tighten();
    for (const h of hangs) {
      const p = P[h.i];
      const ax = clamp((p.x - h.lx) / dt, -300, 300);
      h.lx = p.x;
      let push = 0;
      const d = Math.hypot(p.x - mx, p.y + (h.drop || 0) * k + h.w * .5 * k - my);
      if (d < 60 && mvx) push = mvx * .35;
      h.v += (-Math.sin(h.a) * 16 - h.v * .9 + ax * .012 - push + Math.sin(t * .8 * TEMPO + h.i) * .12) * dt;
      h.a = clamp(h.a + h.v * dt, -1, 1);
    }
    draw(t);
  }
  build();
  Promise.all(ids.map(async (id) => { pics[id] = await load(id); })).then(() => {
    box.classList.add('sn-in');
    draw(0);
    if (!still) each(box, (dt, t) => step(Math.min(.05, dt * EASY), t));
  });
  onWidth(() => { build(); draw(0); });
  // the words and the film move a little while the page settles (letters, pictures): look again when they have
  const place = () => $$('.fr, .hero .status').map((e) => Math.round(e.getBoundingClientRect().top - hero.getBoundingClientRect().top)).join();
  let last = place();
  const again = () => { const now = place(); if (now !== last) { last = now; dress(); draw(0); } };
  const eye = new ResizeObserver(again);
  [hero, ...$$('.first, .hero h1')].forEach((e) => eye.observe(e));
  document.fonts?.ready.then(again);
  addEventListener('load', again);
}

const halos = {};
function halo(col) {
  if (halos[col]) return halos[col];
  const e = document.createElement('canvas');
  e.width = e.height = 64;
  const c = e.getContext('2d');
  const g = c.createRadialGradient(32, 32, 0, 32, 32, 32);
  g.addColorStop(0, col);
  g.addColorStop(.25, `color-mix(in srgb, ${col} 55%, transparent)`);
  g.addColorStop(1, /^#\w{6}$/.test(col) ? col + '00' : 'transparent');       // plain transparent is black: a grey rim by day
  c.fillStyle = g;
  c.fillRect(0, 0, 64, 64);
  return (halos[col] = e);
}

// ---------- Things drifting in the air, behind every word on the page ----------
// make(w, h, first) gives one thing {x, y, ...}; move(p, dt, t, w, h) moves it and says whether to keep it; draw(c, p, t) draws it
// aside: only down the two sides of the page, never behind a word (nothing at all where there are no sides)
function air({ count, make, move, draw, front = false, aside = false }) {
  if (still) return;
  const cv = add(document.body, `sn-air${front ? ' sn-front' : ''}`, '', 'canvas');
  let w, h, c, list, edge;
  const keep = (p) => { if (aside && Math.abs(p.x - w / 2) < edge) p.x = w / 2 + (p.x < w / 2 ? -edge : edge); };
  const size = () => {
    w = innerWidth;
    h = innerHeight;
    c = canvas(cv, w, h, 1.5);
    edge = 600;
    const side = w / 2 - edge;
    const n = !aside ? count(w, h) : side < 50 ? 0 : Math.min(count(w, h), (side * h) / 9000);
    list = Array.from({ length: Math.round(n) }, () => { const p = make(w, h, true); if (aside) p.x = rnd(0, side) + (Math.random() < .5 ? 0 : w - side); return p; });
  };
  size();
  onWidth(size);
  let sy = scrollY;
  each(cv, (dt, t) => {
    const d = scrollY - sy;
    sy = scrollY;
    c.clearRect(0, 0, w, h);
    for (let i = 0; i < list.length; i++) {
      const p = list[i];
      p.y -= d * (p.z || .3);        // what is nearer moves more as the page scrolls
      if (move(p, dt, t, w, h) === false) list[i] = make(w, h, false);
      else { keep(p); draw(c, p, t, w, h); }
    }
    c.globalAlpha = 1;
  }, TEMPO);
}
function wrap(p, w, h, m = 30) {      // out on one side, in on the other
  if (p.y > h + m) p.y -= h + 2 * m;
  else if (p.y < -m) p.y += h + 2 * m;
  if (p.x > w + m) p.x -= w + 2 * m;
  else if (p.x < -m) p.x += w + 2 * m;
}
function dot(size, stops) {           // a round soft picture to stamp
  const e = document.createElement('canvas');
  e.width = e.height = size;
  const c = e.getContext('2d');
  const g = c.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
  stops.forEach(([at, col]) => g.addColorStop(at, col));
  c.fillStyle = g;
  c.fillRect(0, 0, size, size);
  return e;
}

// a band of light that travels along a picture strip now and then (only the light moves, so it costs next to nothing)
function glint(parent, id, css = '') { add(add(parent, 'sn-glint', `--m:url("${url(id)}");${css}`), '', '', 'i'); rest(parent); }

// what hangs on the page (a fringe, icicles) is taken away while it is off screen, with everything that moves in it
function rest(...els) {
  const io = new IntersectionObserver((list) => list.forEach((e) => { e.target.style.visibility = e.isIntersecting ? '' : 'hidden'; }), { rootMargin: '80px' });
  els.forEach((e) => io.observe(e));
}

// adds class sn-seen once an element has been scrolled to
function seen(els, at = .3) {
  const io = new IntersectionObserver((list) => list.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('sn-seen'); io.unobserve(e.target); } }), { threshold: at });
  els.forEach((e) => io.observe(e));
}
// where the pointer is over an element, for its CSS (--x and --y in pixels)
function follow(els) {
  if (!fine) return;
  els.forEach((e) => ['pointerenter', 'pointermove'].forEach((n) => e.addEventListener(n, (ev) => {
    const b = e.getBoundingClientRect();
    e.style.setProperty('--x', `${ev.clientX - b.left}px`);
    e.style.setProperty('--y', `${ev.clientY - b.top}px`);
  }, { passive: true })));
}
// puts a hat (or anything) on the photo by the name and on the one in About
function wear(id, small, big) {
  const face = $('.mark img');
  if (face && small) {
    const s = add(null, 'sn-head', '', 'span');
    face.replaceWith(s);
    s.append(face);
    pic(s, id, { w: small.w, cls: 'sn-hat', css: small.css });
  }
  const photo = $('.about-photo');
  if (photo && big) {
    const s = add(null, 'sn-photo', '', 'span');
    s.removeAttribute('aria-hidden');
    photo.replaceWith(s);
    s.append(photo);
    pic(s, id, { w: big.w, cls: 'sn-bighat', css: big.css });
  }
}

export default async function decorate(name, version = '') {
  v = version;
  base = new URL(`../seasons/${name}/`, import.meta.url).href;
  const [made, list] = await Promise.all([import(`./seasons/${name}.js${v}`), fetch(`${base}art.json${v}`).then((r) => r.json())]);
  art = list;
  root.classList.add('sn-ready');
  rest($('.hero-bg'));
  made.default({ add, $, $$, still, fine, isPhone, isDark, rnd, pick, lerp, clamp, scene, rope, air, wrap, dot, halo, each, canvas, onWidth, pic, duo, load, url, seen, glint, rest, follow, wear, root, speed, TEMPO, EASY, get art() { return art; } });
}
