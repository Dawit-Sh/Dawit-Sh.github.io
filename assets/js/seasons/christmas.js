// Christmas: Santa over the village, penguins building a snowman, a toy train; frost, icicles and ice cubes
export default function christmas(k) {
  const { add, $, $$, still, rnd, pick, scene, rope, air, wrap, dot, pic, duo, follow, wear } = k;

  // ---------- The hero ----------
  const back = $('.hero-bg');
  add(back, 'xm-aurora').innerHTML = '<i></i><i></i>';
  duo(back, 'forest', { cls: 'xm-forest' }).forEach((f) => { f.style.width = 'auto'; f.style.minWidth = '100%'; });
  add(back, 'xm-frost');
  add(back, 'xm-frost r');
  rope({
    strip: 'garland', thick: 46, sag: 46, y: 6, swag: 400,
    glow: ['#ffc24a', '#ff5a4a', '#ffe9b8', '#5fc3ff'], glowEvery: 5, glowY: 4,
    every: 148,
    hang: [{ id: 'bauble-red', w: 44, drop: 16 }, { id: 'bauble-gold', w: 34, drop: 30 }, { id: 'bauble-green', w: 46, drop: 12 }, { id: 'bauble-blue', w: 38, drop: 26 }, { id: 'bauble-ruby', w: 40, drop: 18 }],
  });
  const strip = $('.strip');
  add(strip, 'xm-cap');
  k.glint(add(strip, 'xm-ice'), 'icicles');
  wear('hat', { w: 28, css: 'left:-1px;top:-11px;transform:rotate(-12deg)' }, { w: 128, css: 'left:31%;top:-11.5%;transform:rotate(-4deg)' });

  // ---------- Ice and snow on the page ----------
  const rows = $$('.rk-row');
  rows.forEach((r) => add(r, 'xm-cubes'));
  follow(rows);

  // ---------- Snow that lies on things: drawn for each button, card and film from its own width and round corners ----------
  // It follows the corners, thins out where they get steep and hangs a little over the edge.
  const wave = (seed) => {                                   // smooth hills, the same every time for the same thing
    const n = (i) => { const v = Math.sin(i * 127.1 + seed * 311.7) * 43758.5453; return v - Math.floor(v); };
    return (x) => { const i = Math.floor(x); const f = x - i; const u = f * f * (3 - 2 * f); return n(i) * (1 - u) + n(i + 1) * u; };
  };
  function cap(cv, w, h, round, seed) {
    const r = Math.min(round, h / 2, w / 2);
    const d = Math.min(3, Math.max(2, devicePixelRatio || 1));
    const T = Math.min(13, 5 + w * .026);                    // how deep it lies, and how far it hangs
    const D = Math.min(9, 3.4 + w * .017);
    const up = Math.ceil(T * 1.5) + 2;
    const tall = up + Math.ceil(r + D) + 6;
    cv.width = w * d;
    cv.height = tall * d;
    cv.style.cssText = `top:${-up}px;width:${w}px;height:${tall}px`;
    const c = cv.getContext('2d');
    c.scale(d, d);
    const a = wave(seed);
    const b = wave(seed + 40);
    const x0 = r * (1 - Math.sin(1.02)) + .5;                // it holds on the corner up to about 58 degrees
    const x1 = w - x0;
    const edge = (x) => { const q = x < r ? r - x : x > w - r ? x - (w - r) : 0; return r - Math.sqrt(Math.max(0, r * r - q * q)); };
    const hills = Math.max(26, Math.min(58, w * .16));
    const drips = Math.max(13, Math.min(27, w * .085));
    const slope = Math.min(34, w * .2);
    const ends = (x) => Math.sin(Math.max(0, Math.min(1, Math.min(x - x0, x1 - x) / slope)) * Math.PI / 2) ** .8;
    const top = (x) => up + edge(x) - T * ends(x) * (.62 + .62 * a(x / hills) + .16 * a(x / 11 + 9));
    const low = (x) => up + edge(x) + 1 + D * ends(x) * (.12 + 1.05 * b(x / drips) ** 1.7);
    const shape = new Path2D();
    shape.moveTo(x0, up + edge(x0));
    for (let x = x0; x <= x1; x += .5) shape.lineTo(x, top(x));
    for (let x = x1; x >= x0; x -= .5) shape.lineTo(x, low(x));
    shape.closePath();
    c.save();
    c.shadowColor = 'rgba(12, 28, 56, .5)';
    c.shadowBlur = 3.5 * d;
    c.shadowOffsetY = 1.6 * d;
    c.fillStyle = '#fff';
    c.fill(shape);
    c.restore();
    c.save();
    c.clip(shape);
    for (let x = x0 - 1; x < x1 + 1; x += 1 / d) {           // white where the sky reaches it, blue underneath and on the side away from the light
      const t = top(x);
      const l = low(x);
      const lean = Math.max(0, Math.min(1, (top(x + 2) - top(x - 2)) / 3)) * 26;
      const tone = (v) => `rgb(${255 - v * 1.25 - lean}, ${255 - v * .68 - lean * .7}, ${255 - v * .2 - lean * .2})`;
      const g = c.createLinearGradient(0, t, 0, l + .01);
      [[0, 4], [.22, 0], [.55, 9], [.82, 30], [1, 52]].forEach(([stop, v]) => g.addColorStop(stop, tone(v)));
      c.fillStyle = g;
      c.fillRect(x, t - 1, 1 / d + .2, l - t + 2);
    }
    const q = wave(seed + 90);
    for (let i = 0; i < w * .7; i++) {                       // a few crystals
      const x = x0 + (x1 - x0) * q(i * 7.3);
      c.fillStyle = q(i * 5.7 + 2) > .5 ? 'rgba(255, 255, 255, .8)' : 'rgba(150, 185, 225, .3)';
      c.fillRect(x, top(x) + (low(x) - top(x)) * q(i * 3.1 + 5), .7, .7);
    }
    c.restore();
  }
  let laid = 0;
  function lay(on, shape = on) {
    const cv = add(on, 'xm-snow', '', 'canvas');
    const seed = ++laid * 3.7;
    new ResizeObserver(() => {
      const w = shape.offsetWidth;
      const r = parseFloat(getComputedStyle(shape).borderTopLeftRadius) || 0;
      cv.hidden = !w || r < 4;                               // nothing on what is hidden, or runs from edge to edge
      if (cv.hidden) return;
      cap(cv, w, shape.offsetHeight, r, seed);
      if (shape === on) return;
      cv.style.left = `${shape.offsetLeft}px`;
      cv.style.top = `${shape.offsetTop + parseFloat(cv.style.top)}px`;
    }).observe(shape);
  }
  $$('.btn:not(.ghost)').forEach((b) => lay(b));
  $$('.card, .first, .res-reel, .intro-vid, .brief').forEach((e) => lay(e, e.matches('.brief') ? e : $('.fr, video, img', e) || e));

  // ---------- Snow, in three depths ----------
  const flake = [dot(24, [[0, 'rgba(255,255,255,1)'], [.45, 'rgba(255,255,255,.95)'], [1, 'rgba(255,255,255,0)']]), dot(48, [[0, 'rgba(255,255,255,.75)'], [1, 'rgba(255,255,255,0)']])];
  let dim = 1;
  air({
    count: (w, h) => Math.min(130, (w * h) / 11000),
    make: (w, h) => { const z = Math.random() ** 2; return { x: rnd(0, w), y: rnd(-20, h), z: .12 + z * .5, r: 2.2 + z * 9, v: 14 + z * 34, s: rnd(0, 6.3), far: z > .72 }; },
    move: (p, dt, t, w, h) => { dim = k.isDark() ? .5 : 1; p.y += p.v * dt; p.x += Math.sin(t * .35 + p.s) * 9 * dt + 5 * dt; wrap(p, w, h); },
    draw: (c, p) => { c.globalAlpha = (p.far ? .5 : .95) * dim; c.drawImage(flake[p.far ? 1 : 0], p.x - p.r, p.y - p.r, p.r * 2, p.r * 2); },
  });

  // ---------- Santa flies over the village: a present down each chimney, and that house lights up ----------
  // each house: where its chimney is (% across, % up) and how wide it is (% from, % to)
  const HOUSES = [[2.3, 64.9, -2.9, 4.8], [12.6, 62.6, 7.9, 15], [23, 74.7, 18.5, 25.3], [35.5, 62.6, 29.3, 38.3], [48.3, 67.2, 43.6, 50.7], [59.2, 77.4, 54.8, 61.4], [71.1, 63.1, 65, 74], [82.6, 64.1, 77.9, 85], [93.8, 62.5, 88.2, 96.5]];
  scene('#work', (s) => {
    s.add('xm-moon', 'right:15%;top:19%;width:calc(var(--u)*84);aspect-ratio:1');
    const town = s.add('xm-village');
    duo(town, 'village');
    const edge = HOUSES.map(([, , a], i) => (i ? (HOUSES[i - 1][3] + a) / 2 : 0)).concat(100);
    const lit = HOUSES.map((_, i) => {                               // the same picture with its lights on, one soft slice a house
      const a = edge[i] - 2.5;
      const w = edge[i + 1] + 2.5 - a;
      const e = add(town, 'xm-house', `left:${a}%;width:${w}%`);
      ['day', 'night'].forEach((n) => { pic(e, `village-${n}-lit`, { cls: `sn-${n}` }).style.cssText += `;width:${10000 / w}%;left:${(-a / w) * 100}%`; });
      return e;
    });
    if (still) lit.forEach((e) => e.classList.add('lit'));
    const u = s.u;
    const sled = s.add('xm-sled', `top:calc(var(--u)*${s.phone ? 14 : 8})`);
    const bob = add(sled, 'xm-bob');
    // the reins, then the reindeer in pairs, Rudolph in front
    bob.innerHTML = '<svg viewBox="0 0 560 170" style="inset:0;width:100%;height:100%" fill="none" stroke-linecap="round"><path d="M142 78C200 92 240 84 282 82S380 84 420 74M142 80C210 104 250 98 290 88S390 92 430 80" stroke="#8a1a12" stroke-width="2.4"/><path d="M142 78C200 92 240 84 282 82" stroke="#f0b84a" stroke-width="1" stroke-dasharray="1 7"/></svg>';
    pic(bob, 'sleigh', { w: 168, fps: 7, css: 'left:0;top:0' });
    const deer = [[232, 26, .2], [212, 40, .7], [330, 18, .45], [308, 34, .95]];
    deer.forEach(([x, y, p]) => pic(bob, 'deer', { w: 112, fps: 11, phase: p, css: `left:calc(var(--u)*${x});top:calc(var(--u)*${y})` }));
    pic(bob, 'rudolph', { w: 116, fps: 11, phase: .3, css: `left:calc(var(--u)*428);top:calc(var(--u)*18)` });
    if (still) { sled.style.left = '18%'; return null; }
    sled.style.transform = `translateX(${-600 * u}px)`;

    const drop = async (i, late) => {
      const [cx, cy] = HOUSES[i];
      const x = town.offsetLeft - town.offsetWidth / 2 + (cx / 100) * town.offsetWidth;
      const floor = s.h - (cy / 100) * town.offsetHeight;
      if (x < 0 || x > s.w) { s.wait(late).then(() => lit[i].classList.add('lit')); return; }
      const from = s.phone ? 70 : 96;
      const g = s.pic('gift', { w: 27 });
      const n = i % 4;
      g.firstChild.style.animation = 'none';
      g.firstChild.style.transform = `translateX(${-n * 25}%)`;
      g.style.opacity = 0;
      const X = x - 13 * u;
      const lead = 74 * u;
      await s.wait(late);
      g.style.opacity = 1;
      const fr = Array.from({ length: 13 }, (_, j) => { const t = j / 12; return { transform: `translate(${X - lead * (1 - t) ** 1.5}px, ${from * u + (floor - from * u - 14 * u) * t * t}px) rotate(${(1 - t) * -70}deg) scale(${t > .9 ? 1 - (t - .9) * 6 : 1})` }; });
      await s.run(g, fr, { ms: 2100 });
      g.remove();
      for (let j = 0; j < 7; j++) {
        const p = s.add('xm-puff', `left:${x - 7 * u}px;top:${floor - 8 * u}px`);
        const a = rnd(-2.7, -.4);
        const r = rnd(16, 40) * u;
        s.run(p, [{ transform: 'scale(.3)', opacity: 1 }, { transform: `translate(${Math.cos(a) * r}px, ${Math.sin(a) * r}px) scale(${rnd(.7, 1.3)})`, opacity: .9, offset: .4 }, { transform: `translate(${Math.cos(a) * r * 1.3}px, ${Math.sin(a) * r * .5}px) scale(.4)`, opacity: 0 }], { ms: rnd(1100, 1900), ease: 'ease-out' }).then(() => p.remove());
      }
      lit[i].classList.add('lit');
    };
    return async () => {
      for (;;) {
        const speed = (s.phone ? 62 : 104);                       // pixels a second
        const from = -600 * u;
        const to = s.w + 80;
        const ms = ((to - from) / speed) * 1000;
        const x0 = town.offsetLeft - town.offsetWidth / 2;
        HOUSES.forEach(([cx], i) => {
          const x = x0 + (cx / 100) * town.offsetWidth;
          drop(i, Math.max(0, ((x - 74 * u - 70 * u - from) / speed) * 1000));
        });
        await s.run(sled, [{ transform: `translateX(${from}px)` }, { transform: `translateX(${to}px)` }], { ms });
        await s.wait(9000);
      }
    };
  });

  // ---------- Penguins build a snowman by the pond ----------
  scene('#formats', (s) => {
    const u = s.u;
    const W = s.w;
    const G = 46;                                                   // the height of the ground, in units
    const cx = W * (s.phone ? .56 : .5);
    const at = (x, up = 0) => `left:${x}px;bottom:calc(var(--u)*${G + up})`;
    duo(s.el, 'forest', { cls: 'sn-land sn-soft' }).forEach((f) => { f.style.height = '82%'; f.style.width = 'auto'; f.style.bottom = `calc(var(--u)*${G - 10})`; f.style.opacity = .8; });
    s.add('xm-ground');
    s.add('xm-pond', `left:${W * .72}px;bottom:calc(var(--u)*14);width:${W * .22}px;height:calc(var(--u)*38)`);
    // the snowman, in layers that share one frame
    const man = s.add('', `${at(cx - 105 * u, -16)};width:calc(var(--u)*210);aspect-ratio:420/490`);
    s.add('xm-shadow', `left:${cx - 62 * u}px;bottom:calc(var(--u)*${G - 6});width:calc(var(--u)*124);height:calc(var(--u)*16);opacity:0`).id = 'xm-sh';
    const part = {};
    ['armr', 'arml', 'base', 'body', 'scarf', 'head', 'hat'].forEach((n) => { part[n] = pic(man, `snowman-${n}`, { w: 210, css: 'position:absolute;inset:0' }); });
    part.head.style.transformOrigin = part.hat.style.transformOrigin = '50% 38%';
    part.arml.style.transformOrigin = '36% 51%';
    part.armr.style.transformOrigin = '64% 50%';
    s.el.append(man);
    const skater = s.pic('penguin-skate', { w: 74, fps: 6 });
    skater.style.bottom = `calc(var(--u)*30)`;
    if (still) { skater.style.left = `${W * .8}px`; const p = s.pic('penguin-cheer', { w: 84 }); p.style.cssText += at(cx - 170 * u, -8); return null; }
    Object.values(part).forEach((e) => { e.style.opacity = 0; });
    const helper = add(s.el, '', `${at(0, -12)};width:calc(var(--u)*84);height:calc(var(--u)*110)`);
    const push = pic(helper, 'penguin-push', { w: 84, fps: 9, css: 'position:absolute;left:0;bottom:0' });
    const cheer = pic(helper, 'penguin-cheer', { w: 84, fps: 9, css: 'position:absolute;left:0;bottom:0;opacity:0' });
    helper.style.transform = 'translateX(-200px)';
    // round and round the pond, for ever
    const pond = W * .11;
    const loop = Array.from({ length: 25 }, (_, i) => { const a = (i / 24) * 6.283; return { transform: `translate(${W * .83 - 37 * u + Math.cos(a) * (pond - 44 * u)}px, ${Math.sin(a) * 9 * u}px)` }; });
    s.go(skater, loop, { ms: 21000, loop: Infinity });

    const ball = async (r0, r1, from, to, ms) => {                  // a snowball that grows as it rolls
      const b = s.pic('snowball', { w: r1 * 2, fps: 5 });
      b.style.cssText += `left:0;bottom:calc(var(--u)*${G - 10});transform-origin:50% 100%`;
      await Promise.all([
        s.run(b, [{ transform: `translateX(${from}px) scale(${r0 / r1})` }, { transform: `translateX(${to - r1 * u}px) scale(1)` }], { ms, ease: 'cubic-bezier(.3,.1,.5,1)' }),
        s.run(helper, [{ transform: `translateX(${from - (r0 * .2 + 66) * u + r1 * u}px)` }, { transform: `translateX(${to - (r1 + 66) * u}px)` }], { ms, ease: 'cubic-bezier(.3,.1,.5,1)' }),
      ]);
      return b;
    };
    const pop = (e, from, ms = 1100) => { e.style.opacity = 1; return s.run(e, [{ opacity: 0, transform: from }, { opacity: 1, transform: 'none' }], { ms, ease: 'cubic-bezier(.3,1.35,.5,1)' }); };
    const toss = (e, x, ms = 1500) => {                              // comes flying in an arc and lands with a squash
      e.style.opacity = 1;
      const f = Array.from({ length: 16 }, (_, i) => { const t = i / 15; return { transform: `translate(${-x * (1 - t)}px, ${-(4 * t * (1 - t)) * 96 * u + 70 * u * (1 - t)}px) rotate(${(1 - t) * -200}deg)`, offset: t * .82 }; });
      e.style.transformOrigin = '50% 50%';
      return s.run(e, [...f, { transform: 'scale(1.07,.93)', offset: .88 }, { transform: 'scale(.98,1.03)', offset: .94 }, { transform: 'none' }], { ms });
    };
    return async () => {
      await s.wait(500);
      const b = await ball(16, 45, -60, cx, s.phone ? 7000 : 10500);
      part.base.style.opacity = 1;
      $('#xm-sh', s.el).style.opacity = 1;
      b.remove();
      push.style.opacity = 0;
      cheer.style.opacity = 1;
      await s.run(helper, [{ transform: `translateX(${cx - 111 * u}px)` }, { transform: `translateX(${cx - 178 * u}px)` }], { ms: 1500, ease: 'ease-in-out' });
      await toss(part.body, 190 * u);
      await s.wait(500);
      await toss(part.head, 190 * u);
      part.head.style.transformOrigin = '50% 46%';
      await s.wait(500);
      await Promise.all([pop(part.arml, 'rotate(60deg) scale(.4)'), s.wait(260).then(() => pop(part.armr, 'rotate(-60deg) scale(.4)'))]);
      await pop(part.scarf, `translateY(${-50 * u}px)`);
      await pop(part.hat, `translateY(${-120 * u}px) rotate(-30deg)`, 1500);
      // he's alive: he waves, tips his hat, looks around
      const cool = 'ease-in-out';
      for (;;) {
        s.go(part.armr, [{ transform: 'none' }, { transform: 'rotate(-26deg)' }, { transform: 'rotate(4deg)' }, { transform: 'rotate(-24deg)' }, { transform: 'none' }], { ms: 4200, ease: cool });
        s.go(part.head, [{ transform: 'none' }, { transform: `translateX(${3 * u}px) rotate(5deg)`, offset: .3 }, { transform: `translateX(${-3 * u}px) rotate(-5deg)`, offset: .7 }, { transform: 'none' }], { ms: 6400, ease: cool });
        await s.run(part.hat, [{ transform: 'none' }, { transform: `translate(${3 * u}px,0) rotate(5deg)`, offset: .3 }, { transform: `translate(${-3 * u}px,${-20 * u}px) rotate(-14deg)`, offset: .6 }, { transform: `translate(${-3 * u}px,0) rotate(-5deg)`, offset: .75 }, { transform: 'none' }], { ms: 6400, ease: cool });
        await s.wait(3500);
        // someone comes sliding through
        const l = s.pic('penguin-slide', { w: 108 });
        l.style.cssText += 'left:0;bottom:calc(var(--u)*6)';
        await s.run(l, [{ transform: `translateX(${-150 * u}px) rotate(4deg)` }, { transform: `translateX(${W * .5}px) rotate(-3deg)`, offset: .48 }, { transform: `translateX(${W + 150 * u}px) rotate(5deg)` }], { ms: s.phone ? 5200 : 8200, ease: 'cubic-bezier(.4,.3,.7,.9)' });
        l.remove();
      }
    };
  });

  // ---------- The toy train ----------
  scene('#contact', (s) => {
    const u = s.u;
    duo(s.el, 'forest', { cls: 'sn-land sn-soft' }).forEach((f) => { f.style.height = '92%'; f.style.width = 'auto'; f.style.bottom = 'calc(var(--u)*40)'; });
    s.add('xm-ground');
    s.add('xm-rail', 'bottom:calc(var(--u)*30)');
    const L = 720;
    const train = s.add('xm-train', `left:0;bottom:calc(var(--u)*42);width:calc(var(--u)*${L});aspect-ratio:1740/439`);
    // wheels, in units along the train (0 = its left end)
    const z = L / (6.3 * (1740 / 1840));
    const left = .98 - 3.15 + 3.15 * (1 - 1740 / 1840);
    [-1.85, -1.05, -.45, .35, .95, 1.75, 2.4, 2.95, 3.38].forEach((x, i) => pic(train, 'wheel', { w: i > 5 && i < 7 ? 52 : 40, cls: 'xm-wheel', css: `left:calc(var(--u)*${((x - left) * z - (i === 6 ? 26 : 20)).toFixed(1)});bottom:0` }));
    train.prepend(pic(null, 'train', { w: L, css: 'bottom:calc(var(--u)*6);left:0' }));
    if (still) { train.style.left = `calc(50% - ${(L / 2) * u}px)`; return null; }
    train.style.transform = `translateX(${-L * u - 40}px)`;
    return async () => {
      for (;;) {
        const ms = ((s.w + L * u + 80) / (s.phone ? 56 : 92)) * 1000;
        const go = s.go(train, [{ transform: `translateX(${-L * u - 40}px)` }, { transform: `translateX(${s.w + 40}px)` }], { ms });
        const puff = async () => {
          while (go.playState !== 'finished') {
            const b = train.getBoundingClientRect();
            const x = b.left + b.width * .918;
            if (x > -20 && x < s.w + 20) {
              const p = s.add('xm-smoke', `left:${x - 13 * u}px;bottom:calc(var(--u)*${42 + 150})`);
              s.run(p, [{ transform: 'scale(.35)', opacity: 0 }, { transform: `translate(${-14 * u}px, ${-16 * u}px) scale(.8)`, opacity: .95, offset: .2 }, { transform: `translate(${-70 * u}px, ${rnd(-60, -44) * u}px) scale(${rnd(1.7, 2.3)})`, opacity: 0 }], { ms: 3600, ease: 'ease-out' }).then(() => p.remove());
            }
            await s.wait(620);
          }
        };
        puff();
        await go.finished;
        await s.wait(5000);
      }
    };
  });
}
