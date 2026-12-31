// Enkutatash, the Ethiopian New Year: the year turns over in adey abeba flowers, tibeb weaves itself down the page, girls sing in
// the meadow, coffee is poured by a jebena that two bees carry, and a minibus goes home through Addis Ababa.

// ---------- The Ethiopian calendar. Its first day is worked out from the day count, so it is right in every century ----------
const DAY = 864e5;
const newYear = (y) => (1724221 + 365 * (y - 1) + Math.floor(y / 4) - 2440588) * DAY;            // 1 Meskerem of year y, as a UTC midnight
const addis = (d) => { const t = new Date(d.getTime() + 3 * 36e5); return Date.UTC(t.getUTCFullYear(), t.getUTCMonth(), t.getUTCDate()); };   // the date in Addis Ababa
export function ethiopian(d) {
  const t = addis(d);
  const y = new Date(t).getUTCFullYear() - 7;
  return t >= newYear(y) ? y : y - 1;
}
export function turn(d) {             // which new year to show: the one that has just begun, or the next one
  const y = ethiopian(d);
  if (addis(d) - newYear(y) <= 20 * DAY) return { from: y - 1, to: y, say: `It just turned ${y} in Ethiopia.` };
  const at = newYear(y + 1);
  const soon = at - addis(d) <= 10 * DAY;
  return { from: y, to: y + 1, say: soon ? `It is about to turn ${y + 1} in Ethiopia.` : `On ${new Date(at).getUTCDate()} September it turns ${y + 1} in Ethiopia.` };
}
const GEEZ = '፩፪፫፬፭፮፯፰፱፲፳፴፵፶፷፸፹፺፻፼';
export function geez(n) {             // 2019 is ፳፻፲፱: twenty hundreds, ten, nine
  const two = (x) => (x > 9 ? GEEZ[8 + Math.floor(x / 10)] : '') + (x % 10 ? GEEZ[x % 10 - 1] : '');
  const h = Math.floor(n / 100);
  return (h > 1 ? two(h) : '') + (h ? '፻' : '') + two(n % 100);
}

export default function enkutatash(k) {
  const { add, $, $$, still, rnd, pick, lerp, clamp, scene, rope, air, wrap, dot, each, canvas, onWidth, pic, load, follow, isDark, isPhone, TEMPO, EASY } = k;
  const year = turn(new Date());

  // ---------- Tibeb: a band that weaves itself. A shuttle carries the thread across, there and back, and leaves the pattern behind ----------
  const ROWS = 4;
  async function weave(e, s) {        // s runs the clock of the scene it is in; without one the band has its own
    if (still) { e.classList.add('en-done'); return; }
    const w = e.clientWidth;
    const h = e.clientHeight;
    const ms = clamp(w * 1.5, 1100, 2600);
    const go = (el, f, o) => (s ? s.run(el, f, o) : el.animate(f, { duration: o.ms / TEMPO, easing: o.ease || 'linear', fill: 'both' }).finished.catch(() => {}));
    const thread = add(e, 'en-thread');
    const shuttle = add(e, 'en-shuttle');
    await go(thread, [{ transform: 'scaleX(0)' }, { transform: 'none' }], { ms: ms * .8, ease: 'cubic-bezier(.4,0,.3,1)' });
    for (let i = 0; i < ROWS; i++) {
      const dir = i % 2 ? 1 : -1;
      const row = add(e, 'en-row', `top:${(i / ROWS) * 100}%;height:${100 / ROWS}%`);
      const cloth = add(row, '', `top:${-i * 100}%;height:${ROWS * 100}%`);
      const y = h * ((i + .5) / ROWS) - 5;
      go(shuttle, [{ transform: `translate(${dir < 0 ? -40 : w}px, ${y}px) scaleX(${-dir})` }, { transform: `translate(${dir < 0 ? w : -40}px, ${y}px) scaleX(${-dir})` }], { ms });
      go(cloth, [{ transform: `translateX(${-dir * 100}%)` }, { transform: 'none' }], { ms });
      await go(row, [{ transform: `translateX(${dir * 100}%)` }, { transform: 'none' }], { ms });
    }
    e.classList.add('en-done');
    e.replaceChildren();
  }
  const band = (parent, cls = '') => add(parent, `en-band ${cls}`);

  // the two selvedges of the page
  ['l', 'r'].forEach((side) => add(document.body, `en-side ${side}`));
  // and a band over the sections that have no scene
  const lines = ['#how', '#about', '.foot'].map((sel) => { const e = add(null, 'en-band en-line'); $(sel)?.prepend(e); return e; });
  if (still) lines.forEach((e) => e.classList.add('en-done'));
  else {
    const io = new IntersectionObserver((list) => list.forEach((x) => { if (x.isIntersecting) { io.unobserve(x.target); weave(x.target); } }), { rootMargin: '0px 0px -12% 0px' });
    lines.forEach((e) => io.observe(e));
  }

  // ---------- The year, in flowers ----------
  const DIGITS = [
    'M30 9C14 9 9 28 9 50S14 91 30 91 51 72 51 50 46 9 30 9Z',
    'M13 27L33 9L33 91',
    'M9 30C9 15 18 9 30 9C43 9 51 17 51 30C51 47 31 63 10 91L53 91',
    'M10 21C14 12 22 9 30 9C42 9 50 16 50 28C50 41 41 48 28 48C43 48 52 56 52 70C52 84 42 91 30 91C19 91 12 87 8 77',
    'M40 91L40 9L7 66L55 66',
    'M49 9L17 9L13 46C18 41 24 39 31 39C45 39 52 50 52 65C52 82 43 91 29 91C19 91 12 88 8 79',
    'M47 14C42 10 36 9 31 9C14 9 8 29 8 56C8 80 16 91 31 91C44 91 52 81 52 67C52 53 44 44 31 44C20 44 11 51 9 62',
    'M8 9L52 9C38 35 28 61 24 91',
    'M30 47C18 47 11 39 11 28C11 16 18 9 30 9C42 9 49 16 49 28C49 39 42 47 30 47C16 47 8 56 8 69C8 84 16 91 30 91C44 91 52 84 52 69C52 56 44 47 30 47',
    'M13 86C18 90 24 91 29 91C46 91 52 71 52 44C52 20 44 9 29 9C16 9 8 19 8 33C8 47 16 56 29 56C40 56 49 49 51 38',
  ];
  function plan(d) {                  // where the flowers of a digit sit, one after another along its stroke
    const p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    p.setAttribute('d', DIGITS[d]);
    const L = p.getTotalLength();
    const n = Math.round(L / 11.4);
    const line = Array.from({ length: 61 }, (_, i) => { const q = p.getPointAtLength((L * i) / 60); return [q.x, q.y]; });
    const closed = DIGITS[d].endsWith('Z');
    const spots = Array.from({ length: closed ? n : n + 1 }, (_, i) => {
      const f = i / n;
      const q = p.getPointAtLength(L * f);
      const r = (((i * 7 + d * 3) * 73) % 100) / 100;         // the same little accidents every time
      return { x: q.x + (r - .5) * 3, y: q.y + (((r * 37) % 1) - .5) * 3, f, r, size: 17.5 + r * 5, a: r * 6.28, o: 0 };
    });
    return { line, spots };
  }
  const box = document.createElement('div');
  box.className = 'en-year';
  $('.hero-txt')?.prepend(box);
  const cvBox = add(box, 'en-digits');
  const cv = add(cvBox, '', '', 'canvas');
  const old = [...String(year.from)];
  const now = [...String(year.to)];
  const side = document.createElement('div');
  side.className = 'en-words';
  box.append(side);
  const gz = add(side, 'en-geez');
  const letters = (n) => [...geez(n)].map((ch) => add(gz, `g${GEEZ.indexOf(ch)}`, `--i:${GEEZ.indexOf(ch)}`, 'i'));
  let numerals = letters(still ? year.to : year.from);
  add(side, 'en-hello');
  const say = document.createElement('p');
  say.innerHTML = '<em>Melkam Addis Amet.</em> <span></span>';
  say.lastChild.textContent = year.say;
  side.append(say);

  (async () => {
    const [flower, leafs, petal] = await Promise.all(['bloom', 'sprig', 'petal'].map(load));
    if (!flower) return;
    const F = k.art.bloom;
    const PF = k.art.petal;
    const STEP = 66;                  // from one digit to the next, in digit units; a digit is 60 by 100
    let c, S;
    const size = () => { S = cvBox.clientHeight / 110; c = canvas(cv, cvBox.clientWidth, cvBox.clientHeight, 2); };
    size();
    // a digit that stays is in flower; one that changes has an old plant and a new one
    const plants = now.map((d, i) => {
      const same = old[i] === d;
      const a = plan(+(still || same ? d : old[i]));
      a.spots.forEach((p) => { p.o = 1; });
      return { x: i * STEP, live: a, vine: 1.15, next: same || still ? null : plan(+d) };
    });
    const falling = [];
    let wind = 0;
    const draw = (t) => {
      c.clearRect(0, 0, cvBox.clientWidth, cvBox.clientHeight);
      const dark = isDark(cv);
      for (const P of plants) {
        c.save();
        c.scale(S, S);
        c.translate(P.x + 5, 5);
        const n = P.live.line.length;
        const to = P.vine * (n - 1);
        c.strokeStyle = dark ? '#4d8f35' : '#2f7d2c';
        c.lineWidth = 2.1;
        c.lineCap = c.lineJoin = 'round';
        c.beginPath();
        P.live.line.forEach(([x, y], i) => { if (i <= to) c[i ? 'lineTo' : 'moveTo'](x, y); });
        c.stroke();
        for (const pass of [0, 1]) {
          for (const p of P.live.spots) {
            const grown = clamp((P.vine - p.f) * 7);
            if (!grown) continue;
            const sway = Math.sin(t * 1.5 + (P.x + p.x) * .05) * wind;
            c.save();
            c.translate(p.x + sway * 1.3, p.y);
            if (!pass) {
              if (leafs) { c.rotate(p.a + sway * .1); const w = (15 + p.r * 6) * grown; c.drawImage(leafs, -w / 2, -w * .8, w, w); }
            } else {
              const o = clamp(p.o);
              const w = p.size * grown * lerp(.62, 1.24, o);
              c.rotate((p.r - .5) * .7 + sway * .09);
              const i = Math.round(o * (F.n - 1));
              c.drawImage(flower, i * F.w, 0, F.w, F.h, -w / 2, (-w * F.h) / F.w / 2, w, (w * F.h) / F.w);
            }
            c.restore();
          }
        }
        c.restore();
      }
      for (const p of falling) {
        c.save();
        c.globalAlpha = clamp(p.life * 2);
        c.translate((p.x + 5) * S, (p.y + 5) * S);
        c.rotate(p.a);
        const w = 10 * S;
        c.drawImage(petal, Math.floor(p.t * 9 + p.k) % PF.n * PF.w, 0, PF.w, PF.h, -w / 2, -w / 2, w, w);
        c.restore();
      }
    };
    draw(0);
    onWidth(() => { size(); draw(0); });
    if (still) return;
    // the clock of the year: a list of things that happen, each from one second to another
    let T = 0;
    const acts = [];
    const act = (at, dur, fn) => acts.push({ at, dur, fn });
    const soft = (x) => x * x * (3 - 2 * x);
    let end = 3;
    plants.forEach((P, i) => {
      if (!P.next) return;
      const t0 = end;
      const a = P.live.spots;
      a.forEach((p) => {              // the old flowers let go of a petal and close, one after another
        const at = t0 + (1 - p.f) * 2.6;
        act(at, 1.9, (q) => { p.o = 1 - soft(q); });
        if (petal && p.r > .35) act(at, 0, () => falling.push({ x: P.x + p.x, y: p.y, vx: rnd(-4, 7), a: rnd(0, 6), k: p.r * 12, t: 0, life: rnd(2.2, 3.4) }));
      });
      act(t0 + 3.4, 2.2, (q) => { P.vine = 1.15 * (1 - soft(q)); });                 // the vine draws back
      const N = P.next;
      act(t0 + 5.7, 0, () => { P.live = N; P.vine = 0; });
      act(t0 + 5.75, 3.6, (q) => { P.vine = soft(q) * 1.15; });                     // a new one grows
      N.spots.forEach((p) => act(t0 + 7.4 + p.f * 3.4, 2.4, (q) => { p.o = soft(q); }));   // and opens
      end = t0 + 1.6;
      if (i === now.length - 1) end = t0 + 13.4;
    });
    const last = Math.max(end, ...acts.map((a) => a.at + a.dur));
    act(7.5, 0, () => {             // the old letters are unpicked, the new ones sewn on
      const gone = numerals;
      const a = geez(year.from);
      const b = geez(year.to);
      let keep = 0;
      while (a[keep] === b[keep]) keep++;
      gone.slice(keep).forEach((e, i) => e.animate([{ opacity: 1, transform: 'none' }, { opacity: 0, transform: 'translateY(9px) rotate(8deg)' }], { duration: 1500 / TEMPO, delay: (i * 260) / TEMPO, easing: 'ease-in', fill: 'forwards' }));
      setTimeout(() => {
        gone.forEach((e) => e.remove());
        numerals = letters(year.to);
        numerals.slice(keep).forEach((e, i) => e.animate([{ opacity: 0, transform: 'translateY(-10px) scale(.7)' }, { opacity: 1, transform: 'none' }], { duration: 2000 / TEMPO, delay: (i * 420) / TEMPO, easing: 'cubic-bezier(.2,.8,.3,1)', fill: 'backwards' }));
      }, (1600 + gone.length * 260) / TEMPO);
    });
    let idle = 0;
    each(cv, (dt) => {
      T += dt;
      const busy = T < last + 2 || falling.length;
      const gust = T % 16;            // afterwards a breath of wind now and then, and nothing in between
      wind = busy ? .35 : gust < 6 ? Math.sin((gust / 6) * Math.PI) : 0;
      if (!busy && !wind) { if (idle) return; idle = 1; } else idle = 0;
      for (let i = acts.length - 1; i >= 0; i--) {
        const a = acts[i];
        if (T < a.at) continue;
        const q = a.dur ? clamp((T - a.at) / a.dur) : 1;
        a.fn(q);
        if (q === 1) acts.splice(i, 1);
      }
      for (let i = falling.length - 1; i >= 0; i--) {
        const p = falling[i];
        p.t += dt;
        p.life -= dt;
        p.y += 13 * dt;
        p.x += (p.vx + Math.sin(p.t * 2 + p.k) * 9) * dt;
        p.a += dt * .7;
        if (p.life <= 0) falling.splice(i, 1);
      }
      draw(T);
    }, TEMPO);
  })();

  // ---------- The garland under the top bar ----------
  rope({
    strip: 'garland', thick: 36, sag: 7, y: 12, swag: 300, thread: 'rgba(96,130,50,.95)', every: 150,
    hang: [{ id: 'posy', w: 40, drop: 0 }, { id: 'tassel', w: 14, drop: 6 }, { id: 'posy', w: 32, drop: 6 }, { id: 'tassel', w: 12, drop: 4 }],
  });

  // ---------- Petals, only down the sides ----------
  load('petal').then((im) => im && air({
    aside: true,
    front: true,
    count: () => 16,
    make: (w, h) => { const z = Math.random(); return { x: rnd(0, w), y: rnd(-20, h), z: .15 + z * .4, s: 13 + z * 12, v: 11 + z * 13, a: rnd(0, 6), b: rnd(0, 6), n: rnd(0, 12) }; },
    move: (p, dt, t, w, h) => { p.n += dt * 5; p.a += dt * .25; p.y += p.v * dt * (1 + .4 * Math.sin(t * .8 + p.b)); p.x += Math.sin(t * .5 + p.b) * 14 * dt; wrap(p, w, h); },
    draw: (c, p) => { const A = k.art.petal; c.save(); c.translate(p.x, p.y); c.rotate(p.a); c.drawImage(im, Math.floor(p.n) % A.n * A.w, 0, A.w, A.h, -p.s / 2, -p.s / 2, p.s, p.s); c.restore(); },
  }));

  // ---------- The photos: a woven ring and a woven frame, flowers only on the frame ----------
  const face = $('.mark img');
  if (face) {
    const s = add(null, 'sn-head en-ring', '', 'span');
    face.replaceWith(s);
    s.append(face);
    pic(s, 'ring', { w: 40, cls: 'sn-hat en-hoop' });
  }
  const photo = $('.about-photo');
  if (photo) {
    const s = add(null, 'sn-photo en-frame', '', 'span');
    s.removeAttribute('aria-hidden');
    photo.replaceWith(s);
    s.append(photo);
    add(s, 'en-hemmed');
    pic(s, 'spray', { w: 132, cls: 'sn-bighat en-spray' });
    pic(s, 'spray', { w: 92, cls: 'sn-bighat en-spray en-high' });
  }

  // ---------- Buttons and rows ----------
  $$('.btn').forEach((b) => {
    add(b, 'en-hem', '', 'span');
    if (!b.matches('.ghost')) pic(b, 'bloom', { w: b.matches('.btn-s') ? 24 : 30, cls: 'en-bud' });
  });
  $$('.rk-row').forEach((r) => { const n = add(r, 'en-net'); add(n, '', '', 'i'); });

  // ---------- For the scenes ----------
  const film = (e, on) => e.classList.toggle('en-hold', !on);
  // the land, standing on the band at the foot of its scene. X and Y turn the picture's own units into places
  function ground(s, id, { wide, shift = 0, tall = 600, size = 1 } = {}) {
    const H = Math.max((tall / 2) * s.u * size, (s.w * tall) / 3200);
    const W = (H * 3200) / tall;
    const B = s.phone ? 16 : 26;
    const left = (s.w - W) / 2 - shift * (W / (wide || 21));
    s.duo(id, { cls: 'en-land', css: `width:${W}px;left:${left}px;bottom:${B}px` });
    const strip = band(s.el, 'en-foot');
    return { H, W, B, left, strip, f: H / (tall / 2), X: (x) => left + W / 2 + (x * W) / wide };
  }
  const put = (e, x, bottom) => { e.style.left = `${x}px`; e.style.bottom = `${bottom}px`; return e; };
  // someone small with wings, who goes from flower to flower by curved ways and rests on each
  function flier(s, id, w, spots, { speed = 55, rest = [4000, 9000], fps = 16, first = 0 } = {}) {
    const e = s.add('en-fly');
    const flip = add(e, 'en-flip');
    const p = pic(flip, id, { w, fps });
    const at = (q) => [q[0] * s.w, s.h - q[1] * s.h];
    let i = first % spots.length;
    let [x, y] = at(spots[i]);
    const place = (a, b, r = 0) => `translate(${a.toFixed(1)}px, ${b.toFixed(1)}px) rotate(${r.toFixed(1)}deg)`;
    e.style.transform = place(x, y);
    if (still) return null;
    return async () => {
      await s.wait(rnd(300, 2500));
      for (;;) {
        i = (i + 1 + Math.floor(Math.random() * (spots.length - 1))) % spots.length;
        const [x2, y2] = at(spots[i]);
        const d = Math.hypot(x2 - x, y2 - y);
        const up = Math.min(s.h * .3, d * .28);
        const loop = d > 260 && Math.random() < .4 ? 26 * s.u : 0;                    // sometimes a little loop, for the joy of it
        const n = 36;
        const k1 = rnd(.2, .4);
        const k2 = rnd(.6, .8);
        const f = Array.from({ length: n + 1 }, (_, j) => {
          const q = j / n;
          const m = 1 - q;
          const bx = m ** 3 * x + 3 * m * m * q * lerp(x, x2, k1) + 3 * m * q * q * lerp(x, x2, k2) + q ** 3 * x2;
          const by = m ** 3 * y + 3 * m * m * q * (Math.min(y, y2) - up) + 3 * m * q * q * (Math.min(y, y2) - up * .5) + q ** 3 * y2;
          const w1 = Math.sin(q * Math.PI);
          const a = clamp((q - .4) / .24) * Math.PI * 2;
          return { transform: place(bx + Math.sin(a) * loop, Math.max(14, by + Math.sin(q * 21) * 5 * w1 * s.u - (1 - Math.cos(a)) * loop), Math.sin(q * 13) * 6 * w1) };
        });
        film(p, true);
        flip.style.transform = x2 < x ? 'scaleX(-1)' : 'none';
        await s.run(e, f, { ms: (d / (speed * s.u)) * 1000 + 900, ease: 'cubic-bezier(.4,.05,.5,1)' });
        [x, y] = [x2, y2];
        film(p, id !== 'bee');
        await s.wait(rnd(...rest));
      }
    };
  }
  // a flower that grows out of the grass when you get there
  function stalk(s, x, bottom, w, late) {
    const e = s.pic('stalk', { w, cls: 'en-hold en-stalk' });
    put(e, x, bottom);
    const n = k.art.stalk.n;
    const open = `translateX(${(-(n - 1) / n) * 100}%)`;
    if (still) { e.firstChild.style.transform = open; return; }
    s.run(e.firstChild, [{ transform: 'none' }, { transform: open }], { ms: 5200, delay: late, ease: `steps(${n - 1})` });
  }
  // smoke or steam: a few ribbons that rise, widen, curl and thin out
  function ribbons(c, list, t, u) {
    const dark = isDark();
    c.lineCap = 'round';
    for (const r of list) {
      if (!(r.on > .01)) continue;
      for (let j = 0; j < 15; j++) {
        const q = j / 15;
        const at = (z) => [r.x + Math.sin(z * 5.2 - t * r.v + r.p) * (2 + 13 * z) * u * (r.wide || 1), r.y - z * r.h];
        const [x0, y0] = at(q);
        const [x1, y1] = at(q + 1 / 15);
        const al = Math.sin(Math.min(1, q * 1.12 + .04) * Math.PI) * r.on;
        c.strokeStyle = dark ? '#ffeeda' : '#fff';
        c.lineWidth = (2 + q * 9) * u;
        c.globalAlpha = al * (dark ? .13 : .24);
        c.beginPath();
        c.moveTo(x0, y0);
        c.lineTo(x1, y1);
        c.stroke();
        c.lineWidth = (1 + q * 3) * u;
        c.globalAlpha = al * (dark ? .26 : .55);
        c.stroke();
      }
    }
    c.globalAlpha = 1;
  }

  // ---------- Under the headline: the strip lies over a field in flower ----------
  scene('.strip-wrap', (s) => {
    const g = ground(s, 'field', { wide: 21, tall: 520 });
    const y = (v) => (g.B + v * g.H) / s.h;
    const low = s.phone ? [[.08, y(.2)], [.3, y(.12)], [.55, y(.2)], [.78, y(.12)], [.92, y(.24)]] : [[.1, y(.2)], [.24, y(.1)], [.38, y(.2)], [.52, y(.12)], [.66, y(.22)], [.79, y(.12)], [.9, y(.24)]];
    const all = [flier(s, 'bee', 30, low, { first: 1 }), flier(s, 'butterfly', 34, low, { first: 4, speed: 38, fps: 13, rest: [6000, 12000] })];
    if (!s.phone) all.push(flier(s, 'bee', 25, low, { first: 6, speed: 48 }));
    if (still) { weave(g.strip); return null; }
    return () => { weave(g.strip, s); all.forEach((f) => f()); };
  }, { start: .1 });

  // ---------- The meadow: girls in white dresses go from house to house with flowers, and stop to sing ----------
  scene('#work', (s) => {
    const { u } = s;
    s.add('en-sun');
    const g = ground(s, 'meadow', { wide: 21 });
    const W = s.phone ? 128 : 118 * Math.max(1, g.f * .94);
    const names = ['b', 'a', 'c'];
    const wide = (id) => (W * k.art[id].w) / 198;       // every sheet has the same scale, so nobody grows when she stops, and the little one stays little
    const from = [0, wide('girl-b') * .8, wide('girl-b') * .8 + wide('girl-a') * .86];
    const L = from[2] + wide('girl-c');
    const choir = s.add('en-choir', `width:calc(var(--u)*${L});bottom:${g.B + 12 * u * g.f}px`);
    const kids = names.map((n, i) => {
      const css = `position:absolute;bottom:0;left:calc(var(--u)*${from[i]})`;
      return { walk: pic(choir, `girl-${n}`, { w: wide(`girl-${n}`), fps: 9, phase: i * .31, css }), sing: pic(choir, `sing-${n}`, { w: wide(`sing-${n}`), fps: 7, phase: i * .27, css }) };
    });
    const mode = (sing) => kids.forEach((q) => { q.walk.style.visibility = sing ? 'hidden' : ''; q.sing.style.visibility = sing ? '' : 'hidden'; });
    const vh = s.phone ? 68 * u : Math.max(76, s.w * .05);
    s.duo('verge', { cls: 'en-land', css: `width:${(vh * 3200) / 190}px;left:${(s.w - (vh * 3200) / 190) / 2}px;bottom:${g.B - 1}px` });
    const base = g.B - 6 * u;
    (s.phone ? [.05, .21, .83, .93] : [.095, .15, .27, .43, .62, .74, .86, .905]).forEach((x, i) => stalk(s, x * s.w, base, (s.phone ? 58 : [74, 86, 62, 54, 52, 60, 84, 72][i]) * Math.min(1.25, g.f), 500 + i * 620));
    const y = (v) => (g.B + v * g.H) / s.h;
    const spots = s.phone ? [[.09, y(.34)], [.27, y(.5)], [.5, y(.62)], [.72, y(.5)], [.9, y(.36)]] : [[.11, y(.3)], [.2, y(.52)], [.34, y(.4)], [.45, y(.66)], [.58, y(.44)], [.7, y(.6)], [.8, y(.36)], [.89, y(.32)]];
    const all = [flier(s, 'bee', 32, spots, { first: 0 }), flier(s, 'butterfly', 38, spots, { first: 3, speed: 36, fps: 13, rest: [6000, 13000] }), flier(s, 'bee', 25, spots, { first: 5, speed: 46 }), flier(s, 'butterfly', 28, spots, { first: 6, speed: 32, fps: 11, rest: [7000, 14000] })];
    mode(still);
    const mid = (s.w - L * u) / 2;
    if (still) { choir.style.transform = `translateX(${mid}px)`; weave(g.strip); return null; }
    const out = -L * u - 40;
    choir.style.transform = `translateX(${out}px)`;
    const speed = (s.phone ? 34 : 56) * (s.phone ? 1 : g.f);
    const walk = (a, b) => s.run(choir, [{ transform: `translateX(${a}px)` }, { transform: `translateX(${b}px)` }], { ms: (Math.abs(b - a) / speed) * 1000 });
    return async () => {
      weave(g.strip, s);
      all.forEach((f) => f());
      for (;;) {
        mode(false);
        const stop = mid + rnd(-.08, .08) * s.w * !s.phone;
        await walk(out, stop);
        mode(true);
        await s.wait(17000);
        mode(false);
        await walk(stop, s.w + 40);
        await s.wait(3500);
      }
    };
  });

  // ---------- The coffee: two bees carry the jebena from cup to cup ----------
  scene('#formats', (s) => {
    const { u } = s;
    const wide = 12;
    const g = ground(s, 'buna', { wide, ...(s.phone && { shift: -.32, size: .82 }) });     // a phone sees from the stove to the popcorn
    const one = g.W / wide;                                          // one unit of the picture, in pixels
    const Z = (z, y = 0) => g.B + g.H * (.5 + ((z - .98) * .9397 + y * .342) / (wide * .1875));
    const CUPS = [-1.16, -.58, 0, .58, 1.16];
    // the same cups, full: a slice of picture over each
    const cw = g.W * .25;
    const y0 = Z(.6, -.2);
    const ch = (cw * k.art['cups-day'].h) / k.art['cups-day'].w;
    const full = CUPS.map((x) => {
      const w = one * .58;
      const e = s.add('en-cup', `left:${g.X(x) - w / 2}px;bottom:${y0}px;width:${w}px;height:${ch}px`);
      k.duo(e, 'cups', { css: `position:absolute;left:${-(g.X(x) - w / 2 - g.X(-1.5))}px;top:0;width:${cw}px` });
      e.style.opacity = still ? 1 : 0;
      return e;
    });
    // the jebena: a box around the middle of its belly, so it turns about that
    const jw = 1.36 * one;
    const jh = (jw * k.art.jebena.h) / k.art.jebena.w;
    const lift = s.add('en-lift');
    const pot = add(lift, 'en-pot');
    const px = (v) => `${(v * one).toFixed(1)}px`;
    pic(pot, 'jebena', { css: `position:absolute;width:${jw}px;left:${-jw * .456}px;top:${-jh * .668}px` });
    // where the two of them hold it: by the neck and by the handle
    const pals = [[.02, .62, s.phone ? 54 : 36], [-.44, .3, s.phone ? 48 : 32]].map(([x, z, w], i) => {
      const hold = add(pot, 'en-hold-on', `left:${px(x)};top:${px(-z)}`);
      const up = add(hold, 'en-up');
      return { hold, up, p: pic(up, 'bee', { w: w * g.f, fps: 18, phase: i * .5, css: `position:absolute;left:calc(var(--u)*${(-w * g.f) / 2});bottom:0` }) };
    });
    const at = (x, z, y = 0) => `translate(${g.X(x).toFixed(1)}px, ${(s.h - Z(z, y)).toFixed(1)}px)`;
    const HOME = at(-2.78, .5 + .34, -.1);
    lift.style.transform = HOME;
    const steam = s.add('en-cv', '', 'canvas');
    let c = canvas(steam, s.w, s.h, 1.5);
    const wisps = CUPS.map((x, i) => ({ x: g.X(x), y: s.h - Z(.74, -.06), h: 62 * u * g.f, v: .9 + (i % 3) * .13, p: i * 2.1, on: still ? .9 : 0, to: 0 }));
    const spout = { x: g.X(-2.78 + .56), y: s.h - Z(1.36, -.1), h: 66 * u * g.f, v: 1, p: 1, on: .8, to: .8 };
    const incense = { x: g.X(-3.5), y: s.h - Z(.36, -.55), h: 150 * u * g.f, v: .6, p: 3, on: 1, to: 1, wide: 1.5 };
    const all = [...wisps, spout, incense];
    if (still) { ribbons(c, all, 1, u * g.f); pals.forEach((q) => { q.p.style.display = 'none'; }); weave(g.strip); return null; }
    s.each((dt, t) => {
      c.clearRect(0, 0, s.w, s.h);
      all.forEach((r) => { r.on += clamp(r.to - r.on, -dt * .4, dt * .4); });
      ribbons(c, all, t, u * g.f);
    });
    pals.forEach((q) => { q.p.style.opacity = 0; });
    // the thin stream
    const stream = s.add('en-stream', `width:${2.6 * u * g.f}px`);
    const TILT = 52;
    const rad = (TILT * Math.PI) / 180;
    const tip = [.6 * Math.cos(rad) + .47 * Math.sin(rad), -.6 * Math.sin(rad) + .47 * Math.cos(rad)];      // where the spout's mouth is once tilted
    const POUR = 1.42;
    // popcorn: a kernel jumps for joy
    const pop = async () => {
      for (;;) {
        await s.wait(rnd(3200, 8000));
        const e = s.pic('kernel', { w: 15 * g.f, fps: 6 });
        const x = g.X(s.phone ? rnd(2.08, 2.45) : rnd(2.32, 2.92));
        const h = rnd(46, 82) * u * g.f;
        const d = pick([-1, 1]) * rnd(12, 34) * u * g.f;
        put(e, x, Z(.72, -.16));
        await s.run(e, Array.from({ length: 17 }, (_, i) => { const q = i / 16; return { transform: `translate(${d * q}px, ${-h * 4 * q * (1 - q) + 8 * q * u}px) rotate(${q * 220 * Math.sign(d)}deg)`, opacity: q < .04 || q > .97 ? 0 : 1 }; }), { ms: 1700 });
        e.remove();
      }
    };
    const carry = (from, to, ms) => s.run(lift, [{ transform: from }, { transform: to }], { ms, ease: 'cubic-bezier(.45,.05,.35,1)' });
    const tilt = (a, b, ms) => {      // the pot turns, the bees stay upright
      const o = { ms, ease: 'cubic-bezier(.45,.05,.4,1)' };
      pals.forEach((q) => s.run(q.up, [{ transform: `rotate(${-a}deg)` }, { transform: `rotate(${-b}deg)` }], o));
      return s.run(pot, [{ transform: `rotate(${a}deg)` }, { transform: `rotate(${b}deg)` }], o);
    };
    return async () => {
      weave(g.strip, s);
      pop();
      for (;;) {
        await s.wait(2600);
        await Promise.all(pals.map((q, i) => s.run(q.p, [{ transform: `translate(${(i ? -1 : 1) * 90 * u}px, ${-120 * u}px)`, opacity: 0 }, { opacity: 1, offset: .25 }, { transform: 'none', opacity: 1 }], { ms: 3400, delay: i * 700, ease: 'cubic-bezier(.3,.1,.3,1)' })));
        spout.to = 0;
        await s.run(lift, [{ transform: HOME }, { transform: `${HOME} translateY(${-3 * u}px) rotate(2deg)`, offset: .3 }, { transform: `${HOME} rotate(-1deg)`, offset: .5 }, { transform: at(-2.78, 1.42) }], { ms: 3000, ease: 'ease-in-out' });   // it is heavy
        let here = at(-2.78, 1.42);
        for (let i = 0; i < CUPS.length; i++) {
          const over = at(CUPS[i] - tip[0], POUR, -.06);
          await carry(here, over, i ? 1700 : 3600);
          here = over;
          await tilt(0, TILT, 1500);
          const top = s.h - Z(POUR + tip[1], -.06);
          const drop = s.h - Z(.7, -.06) - top;
          stream.style.cssText = `width:${2.6 * u * g.f}px;left:${g.X(CUPS[i]) - 1.3 * u * g.f}px;top:${top}px;height:${drop}px`;
          s.run(full[i], [{ opacity: 0 }, { opacity: 1 }], { ms: 2400, delay: 500, ease: 'ease-in' });
          await s.run(stream, [{ transform: 'translateY(0) scaleY(0)', opacity: 1 }, { transform: 'translateY(0) scaleY(1)', opacity: 1 }], { ms: 420, ease: 'ease-in' });
          await s.wait(2100);
          wisps[i].to = 1;
          tilt(TILT, 0, 1300);
          await s.run(stream, [{ transform: 'translateY(0) scaleY(1)', opacity: 1 }, { transform: `translateY(${drop}px) scaleY(0)`, opacity: 1 }], { ms: 420, ease: 'ease-in' });
          await s.wait(700);
        }
        await carry(here, at(-2.78, 1.42), 4200);
        await carry(at(-2.78, 1.42), HOME, 1900);
        spout.to = .8;
        pals.forEach((q, i) => s.run(q.p, [{ transform: 'none', opacity: 1 }, { opacity: 1, offset: .7 }, { transform: `translate(${(i ? -1 : 1) * 130 * u}px, ${-130 * u}px)`, opacity: 0 }], { ms: 3600, delay: i * 500, ease: 'cubic-bezier(.5,0,.7,.6)' }));
        await s.wait(15000);
        await Promise.all(full.map((e, i) => { wisps[i].to = 0; return s.run(e, [{ opacity: 1 }, { opacity: 0 }], { ms: 2600, delay: i * 900, ease: 'ease-in-out' }); }));      // drunk up
      }
    };
  });

  // ---------- Addis Ababa: the sun comes up over the city, or the chibo burns on the eve; the minibus takes everyone home ----------
  scene('#contact', (s) => {
    const { u } = s;
    const sun = s.add('en-sun sn-day', 'left:58%');
    s.add('en-stars sn-night');
    const g = ground(s, 'addis', { wide: 21 });
    const road = g.B + g.H * .155;
    const BW = 176 * g.f;
    const bus = s.add('en-bus', `width:calc(var(--u)*${BW});bottom:${road}px`);
    const body = add(bus, 'en-body');
    const sheep = pic(body, 'bus-sheep', { w: BW * .27, fps: 5, css: 'position:absolute;left:50.5%;bottom:68.5%' });
    pic(body, 'bus', { w: BW });
    body.append(sheep);
    [.22, .7857].forEach((x) => pic(bus, 'bus-wheel', { w: BW * .1425, cls: 'en-wheel', css: `position:absolute;left:${(x - .0712) * 100}%;bottom:5%` }));
    // the eve
    const eve = s.add('en-eve sn-night');
    const cx = s.w * (s.phone ? .5 : .5);
    const TW = (s.phone ? 118 : 88) * g.f;
    const foot = g.B + g.H * .03;
    const fire = add(eve, 'en-cv sn-abs', '', 'canvas');
    const torch = pic(eve, 'chibo', { w: TW, cls: 'sn-abs' });
    put(torch, cx - (TW * u) / 2, foot);
    const KW = (s.phone ? 136 : 100) * g.f;
    (s.phone ? [['a', -1.45], ['c', .45]] : [['b', -2.35], ['a', -1.4], ['c', .42], ['a', 1.36]]).forEach(([n, x], i) => put(pic(eve, `sing-${n}`, { w: (KW * k.art[`sing-${n}`].w) / 190, fps: 7, phase: i * .23, cls: 'sn-abs' }), cx + x * KW * u, foot - (i % 2) * 3 * u));
    const c = canvas(fire, s.w, s.h, 1);
    const flame = [dot(48, [[0, '#fff3b0'], [.35, 'rgba(255,190,60,.85)'], [1, 'rgba(255,120,20,0)']]), dot(48, [[0, 'rgba(255,170,50,.95)'], [.4, 'rgba(255,96,16,.6)'], [1, 'rgba(210,40,0,0)']])];
    const glow = dot(64, [[0, 'rgba(255,140,40,.5)'], [1, 'rgba(255,110,20,0)']]);
    const top = s.h - foot - ((TW * k.art.chibo.h) / k.art.chibo.w) * u * .86;
    const licks = Array.from({ length: 44 }, () => ({ q: Math.random(), x: rnd(-1, 1), v: rnd(.55, 1), s: rnd(.7, 1.3) }));
    const sparks = Array.from({ length: 16 }, () => ({ q: Math.random(), x: rnd(-1, 1), v: rnd(.16, .3), p: rnd(0, 6) }));
    const burn = (dt, t) => {
      if (!isDark()) return;
      const f = u * g.f * (s.phone ? 1.35 : 1);
      c.globalCompositeOperation = 'source-over';
      c.clearRect(cx - 150 * f, 0, 300 * f, s.h);
      c.globalCompositeOperation = 'lighter';
      const R = (120 + 6 * Math.sin(t * 5.1) + 4 * Math.sin(t * 8.3)) * f;
      c.globalAlpha = .8;
      c.drawImage(glow, cx - R, top - R * .9, R * 2, R * 2);
      for (const p of licks) {
        p.q += dt * p.v;
        if (p.q > 1) { p.q = 0; p.x = rnd(-1, 1); }
        const w = 30 * f * p.s * (1 - p.q * .72);
        c.globalAlpha = Math.sin(Math.min(1, p.q + .12) * Math.PI) * .62;
        c.drawImage(flame[p.q > .34 ? 1 : 0], cx + p.x * 17 * f * (1 - p.q * .8) + Math.sin(t * 3 + p.x * 6 + p.q * 4) * 6 * f * p.q - w / 2, top + 26 * f - p.q * 92 * f - w * .7, w, w * 1.5);
      }
      c.fillStyle = '#ffc65a';
      for (const p of sparks) {
        p.q += dt * p.v;
        if (p.q > 1) { p.q = 0; p.x = rnd(-1, 1); }
        c.globalAlpha = (1 - p.q) * .95;
        c.beginPath();
        c.arc(cx + p.x * 14 * f + Math.sin(p.q * 7 + p.p) * 24 * f * p.q + p.x * 40 * f * p.q, top - p.q * (top - 8), 1.5 * f, 0, 7);
        c.fill();
      }
      c.globalAlpha = 1;
    };
    const y = (v) => (g.B + v * g.H) / s.h;
    const bee = flier(s, 'bee', 30, s.phone ? [[.1, y(.3)], [.4, y(.26)], [.72, y(.32)], [.9, y(.25)]] : [[.14, y(.27)], [.28, y(.33)], [.42, y(.25)], [.64, y(.32)], [.78, y(.26)], [.88, y(.31)]], { first: 1 });
    if (still) { burn(0, 1); bus.style.transform = `translateX(${s.w * (s.phone ? .02 : .13)}px)`; weave(g.strip); return null; }
    s.each((dt, t) => burn(dt / EASY, t / EASY));                        // a fire was already quick
    const L = BW * u;
    bus.style.transform = `translateX(${-L - 30}px)`;
    return async () => {
      weave(g.strip, s);
      bee();
      s.run(sun, [{ transform: `translateY(${g.H * .62}px)`, opacity: .4 }, { transform: 'none', opacity: 1 }], { ms: 16000, ease: 'cubic-bezier(.2,.5,.3,1)' });
      const speed = s.phone ? 38 : 62;
      for (;;) {
        await s.wait(1800);
        // it stops half way, because somebody always wants to get off
        const stop = s.w * (s.phone ? .06 : .16);
        await s.run(bus, [{ transform: `translateX(${-L - 30}px)` }, { transform: `translateX(${stop}px)` }], { ms: ((stop + L + 30) / speed) * 1000, ease: 'cubic-bezier(.2,.2,.4,1)' });
        bus.classList.add('en-stop');
        await s.wait(5200);
        bus.classList.remove('en-stop');
        await s.run(bus, [{ transform: `translateX(${stop}px)` }, { transform: `translateX(${s.w + 30}px)` }], { ms: ((s.w + 30 - stop) / speed) * 1000, ease: 'cubic-bezier(.45,.05,.8,.8)' });
        await s.wait(9000);
      }
    };
  });
}
