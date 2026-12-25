// Holiday decorations for the homepage. main.js loads this only on the days it's needed (its holidaysOf has the
// dates), and this loads the one holiday's drawing from seasons/. The rest of the year the page never asks for any of it.
//
// Where things may go, so they never sit on the words, the numbers or the videos:
//   the wire      under the top bar
//   the strip     along the edges of the film strip
//   the gaps      the empty band around each dividing line (they play as you scroll past)
//   the margin    beside the content on wide screens (moves with how far down the page you are)
//   the sky       behind everything, and faint behind words
// All of it is decoration: hidden from screen readers, never clickable, and it takes up no space.
// With reduced motion nothing moves; every scene just stands there, half way through.

const root = document.documentElement;
const hero = document.querySelector('.hero');
const strip = document.querySelector('.strip');
const reel = document.querySelector('.hero-reel');
const mark = document.querySelector('.mark');
const photo = document.querySelector('.about-photo');
const lines = [...document.querySelectorAll('.sec + .sec'), document.querySelector('.foot')].filter(Boolean);
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const small = matchMedia('(max-width: 860px)');
const isDark = () => root.dataset.theme === 'dark';
const rnd = (a, b) => a + Math.random() * (b - a);
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a, b, t) => a + (b - a) * t;
const seg = (p, a, b) => clamp((p - a) / (b - a));           // how far p is on its way from a to b, 0 to 1
const soft = (t) => t * t * (3 - 2 * t);
const back = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : 1 + 2.2 * (t - 1) ** 3 + 1.2 * (t - 1) ** 2);   // pops a little past the end

// The same "random" shape on every visit, so edges don't jump on resize
const seeded = (n) => () => { n = (n * 16807) % 2147483647; return (n - 1) / 2147483646; };

// Whatever is off the screen rests, so only what you see costs anything
const rest = 'IntersectionObserver' in window ? new IntersectionObserver((es) => es.forEach((e) => {
  e.target.classList.toggle('away', !e.isIntersecting);
}), { rootMargin: '250px' }) : null;

function add(parent, cls, html = '') {
  const el = document.createElement('span');
  el.className = `sn ${cls}`;
  el.setAttribute('aria-hidden', 'true');
  el.innerHTML = html;
  parent.append(el);
  rest?.observe(el);
  return el;
}

// Draws make(width) into an element, and again whenever its width changes
function fit(el, make) {
  let was = 0;
  new ResizeObserver(() => {
    const w = Math.round(el.offsetWidth);
    if (!w || w === was) return;
    was = w;
    const out = make(w);
    if (typeof out === 'string') el.innerHTML = out;
  }).observe(el);
}

// ---------- Scroll: scenes get p, 0 when they come in at the bottom of the screen and 1 when they leave at the top ----------
// The page's position is followed softly, so a wheel's jumps turn into movement.
const scenes = [];
let at = scrollY;
let frame = 0;
let stamp = 0;
function follow(now) {
  const dt = Math.min(0.05, (now - stamp) / 1000 || 0.016);
  stamp = now;
  const gap = scrollY - at;
  at = Math.abs(gap) < 0.4 || Math.abs(gap) > innerHeight * 2 ? scrollY : at + gap * (1 - Math.exp(-9 * dt));
  const off = scrollY - at;
  const moving = at !== scrollY;
  scenes.forEach((s) => s(off, moving));
  frame = moving ? requestAnimationFrame(follow) : 0;
}
const wake = () => { if (!frame) { stamp = performance.now(); frame = requestAnimationFrame(follow); } };
if (!calm) addEventListener('scroll', wake, { passive: true });
addEventListener('resize', wake);

// ---------- The gaps: a drawing on dividing line i. y is counted up from the line, sizes shrink on a phone ----------
function gap(i, build) {
  const host = lines[i];
  if (!host) return;
  const el = add(host, 'sn-gap');
  const g = { el, W: 0, p: 0 };
  let steps = [];
  const paint = (p) => { g.p = p; steps.forEach((f) => f(p)); };
  g.on = (f) => steps.push(f);
  g.put = (html, { x = 0, y = 0, w = 80, cls = '' } = {}) => {
    const it = document.createElement('span');
    it.className = `sn-it ${cls}`;
    it.style.cssText = `left:${x.toFixed(1)}px;bottom:${(y * g.s).toFixed(1)}px;width:${(w * g.s).toFixed(1)}px`;
    it.innerHTML = html;
    el.append(it);
    return it;
  };
  // Something that crosses the page as you scroll by. The art faces right.
  g.ride = (html, { w, dir = 1, y = () => 0, tilt = () => 0, from = 0.1, to = 0.92, cls = '', x } = {}) => {
    const it = g.put(html, { w, cls: `sn-ride ${cls}` });
    const wide = w * g.s;
    g.on((p) => {
      const t = seg(p, from, to);
      const px = x ? x(t) : dir > 0 ? lerp(-wide - 20, g.W + 20, t) : lerp(g.W + 20, -wide - 20, t);
      it.style.transform = `translate3d(${px.toFixed(1)}px, ${(-y(t) * g.s).toFixed(1)}px, 0) rotate(${tilt(t).toFixed(2)}deg)${dir < 0 ? ' scaleX(-1)' : ''}`;
    });
    return it;
  };
  fit(el, (w) => {
    steps = [];
    el.textContent = '';
    g.W = w;
    g.s = w < 861 ? 0.66 : 1;
    g.L = Math.max(24, (w - 1152) / 2);
    g.R = w - g.L;
    build(g);
    if (calm) paint(0.5); else wake();
  });
  if (calm) return;
  scenes.push((off, moving) => {
    if (!g.W) return;
    const top = el.getBoundingClientRect().top + off;
    let p = 1 - top / innerHeight;
    const end = p + (root.scrollHeight - innerHeight - scrollY + off) / innerHeight;   // p at the very bottom of the page
    if (end < 0.6) p = (p + 0.12) / (end + 0.12);
    const near = p > -0.35 && p < 1.35;
    el.classList.toggle('go', near && moving);
    el.classList.toggle('off', !near);
    if (near) paint(p);
  });
}

// ---------- Someone who comes by on the first screen, along the top edge of the film strip. The art faces right, he goes left ----------
// ratio: height / width of the art. feet: how far down it the feet are.
// fly: 1 comes down from the sky, 0 climbs up from behind the strip beside the showreel (so nobody walks through its caption).
function run(art, { w = 262, phone = 170, ratio, feet = 0.94, sink = 5, ms = 10500, rest = 9000, first = 1600, fly = 1, cls = '' }) {
  if (calm) return;
  const lane = add(hero, `sn-lane ${cls}`);
  const it = document.createElement('span');
  it.innerHTML = art;
  lane.append(it);
  let anim = null;
  let timer = 0;
  const go = () => {
    const H = hero.getBoundingClientRect();
    const film = strip.getBoundingClientRect();
    const wide = root.clientWidth;
    const mini = small.matches;
    const W = mini ? phone : w;
    const h = W * ratio;
    // the strip is tilted: its top edge runs from its box's top right corner down to the left
    const slope = Math.tan(((mini ? 3 : 2) * Math.PI) / 180);
    const ground = (x) => film.top - H.top + (film.right - x - W / 2) * slope - h * feet + (mini ? sink * 0.8 : sink);
    const left = reel.getBoundingClientRect().left;
    const land = mini || !fly ? Infinity : Math.min(left - W * 0.9, wide * 0.66);
    const start = mini || fly ? wide + 30 : left - W - 14;
    const N = 70;
    const pts = Array.from({ length: N + 1 }, (_, i) => {
      const x = lerp(start, -W - 60, i / N);
      const u = x > land ? seg(x, land, wide + 30) : 0;
      const climb = mini || fly ? 0 : (1 - back(seg(i, 0, 5))) * h;
      return [x, ground(x) + climb - fly * (u ** 1.35 * H.height * 0.5 + Math.sin(u * Math.PI) * 26)];
    });
    const frames = pts.map(([x, y], i) => {
      const [x1, y1] = pts[Math.min(N, i + 1)];
      const [x0, y0] = pts[Math.max(0, i - 1)];
      const a = !fly && i < 7 ? -2 : (Math.atan2(y1 - y0, x0 - x1) * 180) / Math.PI;
      return { transform: `translate3d(${x.toFixed(1)}px, ${y.toFixed(1)}px, 0) rotate(${(-a).toFixed(2)}deg) scaleX(-1)`, opacity: 1 };
    });
    it.style.width = `${W}px`;
    anim?.cancel();
    anim = it.animate(frames, { duration: mini ? ms * 0.67 : ms, easing: 'linear' });
    anim.onfinish = () => { timer = setTimeout(go, rest); };
  };
  let before = first;
  new IntersectionObserver(([e]) => {
    clearTimeout(timer);
    if (!e.isIntersecting) { anim?.pause(); return; }
    if (anim?.playState === 'paused') { anim.play(); return; }
    timer = setTimeout(go, before);
    before = 3000;
  }).observe(strip);
}

// Things grow out of a line as it comes up the screen
const grow = (g, html, o, from = 0.08, to = 0.36) => {
  const it = g.put(html, o);
  it.style.transformOrigin = '50% 100%';
  g.on((p) => { it.style.transform = `scale(${back(seg(p, from, to)).toFixed(3)})`; });
  return it;
};

// Something hanging from the line all the way across, let down as you scroll
function hangLine(g, hang, opts, from = 0.04, to = 0.3) {
  const w = g.R - g.L;
  const it = g.put(wire(w, hang, opts), { x: g.L, y: 0, w: w / g.s });
  it.style.transformOrigin = '50% 0';
  g.on((p) => { it.style.transform = `translateY(100%) scaleY(${soft(seg(p, from, to)).toFixed(3)})`; });
  return it;
}
// On that line, is this place under the About photo's hat?
const underHat = (g) => (x) => g.s === 1 && x > g.R - g.L - 292;

// ---------- The margin: something beside the content that travels down with you (only where there's room) ----------
function margin(build) {
  const el = add(document.body, 'sn-side');
  let step = null;
  const run = (off = 0) => {
    if (!step) return;
    const room = root.scrollHeight - innerHeight;
    step(clamp((scrollY - off) / Math.max(1, room)));
  };
  const make = () => {
    const w = Math.max(0, (root.clientWidth - 1152) / 2);
    el.textContent = '';
    step = null;
    el.hidden = w < 92;
    if (el.hidden) return;
    el.style.width = `${w}px`;
    step = build(el, w, innerHeight - 60);
    run();
  };
  make();
  addEventListener('resize', make);
  scenes.push(run);
}

// ---------- The sky: a canvas behind the whole page ----------
const WORDS = '.status, h1, .lede, .cta .btn, .head > *, .ranks-head > *, .rk-row, .card figcaption, .note, .steps li, .fm li, .tools li, .film-top, .intro-label, .reach li, .foot p, .foot a';
function sky(scene) {
  if (calm) return;
  const canvas = document.createElement('canvas');
  canvas.className = 'sn sn-sky';
  canvas.setAttribute('aria-hidden', 'true');
  document.body.append(canvas);
  const c = canvas.getContext('2d');
  const s = { c, w: 0, h: 0, mx: -999, my: -999, t: 0, top: 0 };
  let all = [];
  let words = [];
  let seen = -1;
  const measure = () => {
    all = [...document.querySelectorAll(WORDS)].map((el) => {
      const b = el.getBoundingClientRect();
      return { l: b.left - 8, r: b.right + 8, t: b.top + scrollY - 4, b: b.bottom + scrollY + 4 };
    });
    seen = -1;
  };
  // 1 in the open, less behind words, so they stay easy to read
  s.clear = (x, y) => (words.some((r) => x > r.l && x < r.r && y + s.top > r.t && y + s.top < r.b) ? 0.22 : 1);
  s.see = (o, x, y, dt) => { o.see = (o.see ?? 1) + (s.clear(x, y) - (o.see ?? 1)) * Math.min(1, dt * 4); return o.see; };   // glides, never blinks
  const size = () => {
    const d = Math.min(1.75, devicePixelRatio || 1);
    s.w = canvas.offsetWidth;
    s.h = canvas.offsetHeight;
    canvas.width = Math.round(s.w * d);
    canvas.height = Math.round(s.h * d);
    c.setTransform(d, 0, 0, d, 0, 0);
    measure();
  };
  size();
  new ResizeObserver(size).observe(canvas);
  new ResizeObserver(measure).observe(document.body);
  const draw = scene(s);
  let last = performance.now();
  const loop = (now) => {
    const dt = Math.min(0.05, (now - last) / 1000);
    last = now;
    s.t += dt;
    s.top = scrollY;
    if (s.top !== seen) { seen = s.top; words = all.filter((r) => r.b > seen && r.t < seen + s.h); }
    c.save();
    c.setTransform(1, 0, 0, 1, 0, 0);   // in whole pixels, or the last part-pixel column is never wiped and smears
    c.clearRect(0, 0, canvas.width, canvas.height);
    c.restore();
    draw(dt);
    c.globalAlpha = 1;
    requestAnimationFrame(loop);
  };
  requestAnimationFrame(loop);
  addEventListener('pointermove', (e) => { s.mx = e.clientX; s.my = e.clientY; }, { passive: true });
  root.addEventListener('pointerleave', () => { s.mx = -999; s.my = -999; });
}

// ---------- The wire under the top bar. hang(i) returns the drawing for place i, around 0,0 with its top at the wire ----------
function wire(w, hang, { span = 190, sag = 20, per = 5, h = 64, skip = () => false } = {}) {
  const n = Math.max(2, Math.round(w / span));
  const step = w / n;
  let cord = 'M0 0';
  let out = '';
  let i = 0;
  for (let k = 0; k < n; k += 1) {
    const x0 = k * step;
    const dip = sag * (k % 2 ? 0.8 : 1);
    cord += `Q${(x0 + step / 2).toFixed(1)} ${(dip * 2).toFixed(1)} ${(x0 + step).toFixed(1)} 0`;
    for (let j = 0; j < per; j += 1) {
      const t = (j + 0.5) / per;
      const lean = Math.atan2(4 * dip * (1 - 2 * t), step) * 57.3;
      if (!skip(x0 + step * t)) out += `<g transform="translate(${(x0 + step * t).toFixed(1)} ${(4 * dip * t * (1 - t)).toFixed(1)}) rotate(${lean.toFixed(1)})"><g class="sn-swing" style="animation-delay:${(-(i * 0.37) % 4).toFixed(2)}s">${hang(i)}</g></g>`;
      i += 1;
    }
  }
  return `<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}"><path class="sn-cord" d="${cord}"/>${out}</svg>`;
}
const garland = (hang, opts) => fit(add(hero, 'sn-wire'), (w) => wire(w, hang, opts));

const bulb = (color, i, s = 1) => `<g transform="scale(${s})"><circle class="sn-glow" cy="11" r="15" fill="${color}" style="animation-delay:${(-(i * 1.31) % 3.2).toFixed(2)}s"/>`
  + '<rect class="sn-cap" x="-2.6" y="-1" width="5.2" height="5" rx="1"/>'
  + `<path d="M-3.4 4C-6 8-5 14 0 17 5 14 6 8 3.4 4Z" fill="${color}"/><path d="M-1.9 6.6C-3 9-2.6 11.4-1.4 12.8" stroke="#fff" stroke-opacity=".7" stroke-width="1.1" stroke-linecap="round" fill="none"/></g>`;

// ---------- Things on threads from the top bar, in the open space between the headline and the showreel ----------
// Each is [drawing with its top at 0,0, how far down: 0 the top of the headline, 1 its last line]. As many as fit.
function hangers(list) {
  const h1 = hero.querySelector('h1');
  const el = add(hero, 'sn-drape');
  const draw = () => {
    if (small.matches || !h1) { el.innerHTML = ''; return; }
    const H = hero.getBoundingClientRect();
    const range = document.createRange();
    range.selectNodeContents(h1);
    const from = Math.max(...[...range.getClientRects()].map((r) => r.right)) - H.left + 34;
    const to = reel.getBoundingClientRect().left - H.left - 26;
    const n = Math.min(list.length, Math.floor((to - from) / 44) + 1);
    const b = h1.getBoundingClientRect();
    el.innerHTML = n < 1 || to < from ? '' : `<svg width="1" height="1">${list.slice(0, n).map(([art, down], i) => {
      const x = n === 1 ? (from + to) / 2 : lerp(from, to, i / (n - 1));
      const y = b.top - H.top + b.height * down;
      return `<g class="sn-grow" style="animation-delay:${0.4 + i * 0.2}s"><g transform="translate(${x.toFixed(1)} -2)"><g class="sn-swing slow" style="animation-delay:${-i * 1.7}s"><path class="sn-cord" d="M0 0V${y.toFixed(1)}" style="stroke-width:1"/><g transform="translate(0 ${y.toFixed(1)})">${art}</g></g></g></g>`;
    }).join('')}</svg>`;
  };
  draw();
  if (h1) new ResizeObserver(draw).observe(h1);
  addEventListener('resize', draw);
  document.fonts?.ready.then(draw);
}

// ---------- What the two photos wear: a small one by the name, a bigger one on the About photo ----------
// The big one is placed in hundredths of the photo's width: { w, x, y } with x, y its top left corner
function wear(tiny, big, place) {
  const img = mark?.querySelector('img');
  if (img && tiny) {
    const holder = document.createElement('span');
    holder.className = 'sn-head';
    img.replaceWith(holder);
    holder.append(img);
    add(holder, 'sn-hat', tiny);
  }
  if (!photo || !big) return;
  photo.parentElement.classList.add('sn-rel');
  const el = add(photo.parentElement, 'sn-bighat', big);
  const put = () => {
    const w = photo.offsetWidth;
    el.style.cssText = `width:${(w * place.w) / 100}px;left:${photo.offsetLeft + (w * place.x) / 100}px;top:${photo.offsetTop + (w * place.y) / 100}px`;
  };
  new ResizeObserver(put).observe(photo.parentElement);
}

// A line of hills w wide on a floor at y = floor, as a path: heights between lo and hi, a hill every step
function hills(seed, w, floor, lo, hi, step) {
  const r = seeded(seed);
  const n = Math.max(2, Math.round(w / step));
  const pts = Array.from({ length: n + 1 }, (_, i) => [(i / n) * w, floor - (i === 0 || i === n ? 2 : lo + r() * (hi - lo))]);
  return `M0 ${floor}L0 ${pts[0][1]}${pts.slice(1).map(([x, y], i) => {
    const m = (pts[i][0] + x) / 2;
    return `C${m.toFixed(1)} ${pts[i][1].toFixed(1)} ${m.toFixed(1)} ${y.toFixed(1)} ${x.toFixed(1)} ${y.toFixed(1)}`;
  }).join('')}L${w.toFixed(1)} ${floor}Z`;
}

// Marks blocks so corners can be drawn on them
const corner = (sel, cls, html) => [...document.querySelectorAll(sel)].map((el) => { el.classList.add('sn-rel'); return add(el, cls, html); });

// Adds .in to things the first time they scroll into view
const seenOnce = 'IntersectionObserver' in window && !calm ? new IntersectionObserver((es) => es.forEach((e) => {
  if (e.isIntersecting) { e.target.classList.add('in'); seenOnce.unobserve(e.target); }
}), { threshold: 0.35 }) : null;
const reveal = (els) => els.forEach((el) => { if (seenOnce) seenOnce.observe(el); else el.classList.add('in'); });

const kit = {
  root, hero, strip, reel, photo, lines, calm, small, isDark, rnd, clamp, lerp, seg, soft, back, seeded,
  add, fit, gap, margin, sky, wire, garland, bulb, wear, corner, reveal, scenes, wake, run, grow, hangLine, underHat, hangers, hills,
};

export default function decorate(name) {
  if (!hero || !strip || !reel) return;
  const v = new URL(import.meta.url).search;
  const css = document.createElement('link');
  css.rel = 'stylesheet';
  css.href = new URL(`../css/seasons.css${v}`, import.meta.url).href;
  const styled = new Promise((ok, no) => { css.onload = ok; css.onerror = no; });
  document.head.append(css);
  return Promise.all([import(`./seasons/${name}.js${v}`), styled]).then(([m]) => {
    root.dataset.season = name;
    m.default(kit);
    wake();
  });
}
