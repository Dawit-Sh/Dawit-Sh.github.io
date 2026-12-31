// Black Friday: a warehouse. Parcels go through an x-ray machine and get their stamp, columns of cartons grow, the truck leaves
export default function blackfriday(k) {
  const { add, $, $$, still, fine, rnd, pick, clamp, scene, rope, air, wrap, dot, pic, duo, follow, rest, wear } = k;

  // ---------- The hero: down the aisle, with a torch in your hand ----------
  const hero = $('.hero');
  const back = $('.hero-bg');
  duo(back, 'aisle', { cls: 'bf-aisle' });
  if (fine) duo(back, 'aisle', { cls: 'bf-aisle bf-torch' });
  const lampLight = (c, w, h, drop, t, me) => {                     // the lamps switch on one after another, in the dark theme
    if (!k.isDark(hero)) return;
    const y = drop + h * .92;
    const on = still ? 1 : clamp((t - (me.at ??= t + .6 + me.i * .012)) * .9);
    const g = c.createRadialGradient(0, y, 0, 0, y, w * .62);
    g.addColorStop(0, `rgba(255,236,180,${.8 * on})`);
    g.addColorStop(.35, `rgba(255,214,110,${.34 * on})`);
    g.addColorStop(1, 'rgba(255,210,90,0)');
    c.fillStyle = g;
    c.fillRect(-w, y - 4, w * 2, w);
  };
  const lamp = { id: 'hang-lamp', w: 58, drop: 6, under: lampLight };
  rope({
    strip: 'tape', sag: still ? 24 : 9, y: 10, swag: 300, thread: 'rgba(140,142,148,.9)',
    get thick() {                                                   // so that every length of tape holds the whole words, once
      const small = k.isPhone() ? .62 : 1;
      return ((innerWidth + 40) / Math.max(1, Math.round(innerWidth / 300 / (small < 1 ? .55 : 1))) + 1) / (10 * small);
    },
    every: 176,
    hang: [lamp, { id: 'hang-parcel', w: 47, drop: 2 }, { id: 'hang-roll', w: 40, drop: 2 }, { ...lamp }, { id: 'hang-gun', w: 29 }],
  });

  // ---------- The numbers ride on a rubber belt ----------
  const strip = $('.strip');
  const belt = add(null, 'bf-belt');
  strip.prepend(belt);
  add(belt, '', '', 'i');
  rest(belt);

  // ---------- The photos: a hard hat by the name, two strips of tape in About ----------
  wear('hat', { w: 31, css: 'left:0;top:-10px;transform:rotate(-7deg)' });
  const photo = $('.about-photo');
  if (photo) {
    const s = add(null, 'sn-photo', '', 'span');
    s.removeAttribute('aria-hidden');
    photo.replaceWith(s);
    s.append(photo);
    pic(s, 'tape-a', { w: 122, cls: 'bf-tape a' });
    pic(s, 'tape-b', { w: 122, cls: 'bf-tape b' });
  }

  // ---------- The ads: a scanner looks at the row under the pointer ----------
  const rows = $$('.rk-row');
  rows.forEach((r) => { add(r, 'bf-scan').innerHTML = '<i></i>'; });
  follow(rows);

  // ---------- Dust in the light ----------
  const mote = dot(16, [[0, 'rgba(255,255,255,1)'], [.3, 'rgba(255,255,255,.7)'], [1, 'rgba(255,255,255,0)']]);
  const moteDay = dot(16, [[0, 'rgba(120,92,52,1)'], [.3, 'rgba(120,92,52,.6)'], [1, 'rgba(120,92,52,0)']]);
  air({
    count: (w, h) => Math.min(46, (w * h) / 30000),
    make: (w, h) => { const z = Math.random(); return { x: rnd(0, w), y: rnd(0, h), z: .06 + z * .22, r: 1 + z * 2.2, v: rnd(-3, 5), s: rnd(0, 6.3) }; },
    move: (p, dt, t, w, h) => { p.y += (p.v + Math.sin(t * .3 + p.s) * 5) * dt; p.x += (4 + Math.sin(t * .21 + p.s) * 8) * dt; wrap(p, w, h); },
    draw: (c, p, t) => { const dark = k.isDark(); c.globalAlpha = (dark ? .34 : .3) * (.55 + .45 * Math.sin(t * .6 + p.s)); c.drawImage(dark ? mote : moteDay, p.x - p.r, p.y - p.r, p.r * 2, p.r * 2); },
  });

  // scraps of packing paper that flutter down
  const paper = (s, x, y, n = 14, wide = 90) => {
    const u = s.u;
    for (let i = 0; i < n; i++) {
      const e = s.add('bf-scrap', `left:${x}px;top:${y}px;background:${pick(['#ffd200', '#c39360', '#f8f5ee', '#1b1b1e', '#e0b784'])}`);
      const a = rnd(-1, 1) * wide * u;
      const up = rnd(18, 60) * u;
      const f = Array.from({ length: 9 }, (_, j) => { const t = j / 8; return { transform: `translate(${a * Math.sqrt(t) + Math.sin(t * 9 + i) * 9 * u}px, ${-up * 4 * t * (1 - t) + t * t * 190 * u}px) rotate3d(${i % 3}, 1, .4, ${t * (300 + i * 40)}deg)`, opacity: t > .8 ? (1 - t) * 5 : 1 }; });
      s.run(e, f, { ms: rnd(3600, 5600), ease: 'ease-out' }).then(() => e.remove());
    }
  };
  // one of a film's frames, or a run through some of them, once
  const film = (s, e, n, from, to, ms) => s.run(e.firstChild, [{ transform: `translateX(${(-100 * from) / n}%)` }, { transform: `translateX(${(-100 * to) / n}%)` }], { ms, ease: `steps(${Math.max(1, to - from)})`, fill: 'none' });

  // ---------- The conveyor: every parcel is x-rayed, then the hamster gives it his stamp ----------
  const GOODS = ['hooks', 'pixar', 'broll', 'drama', 'aiugc', 'ugc', 'talk'];
  scene('#work', (s) => {
    const Z = s.phone ? 1.12 : 1;                                   // one step of the drawings is 100 units
    const u = s.u * Z;
    const W = s.w;
    const top = 46 + 79;                                            // the belt's height
    const up = (n) => `bottom:${((top + n) * u).toFixed(1)}px`;
    duo(s.el, 'racks', { cls: 'bf-racks' }).forEach((e) => { e.style.height = `${440 * u}px`; e.style.bottom = `${-58 * u}px`; });
    const gate = s.phone ? W * .33 : W * .42;
    const boss = gate + (s.phone ? 236 : 262) * u;

    const shade = (x, w, y, h = 16) => s.add('bf-shade', `left:${x - (w / 2) * u}px;bottom:${(y - h / 2) * u}px;width:${w * u}px;height:${h * u}px`);
    shade(boss, 170, top - 73);
    shade(gate, 330, top - 88, 24);
    s.pic('podium', { w: 140 * Z, css: `left:${boss - 70 * u}px;${up(-73.5)}` });
    const ham = s.pic('ham-stamp', { w: 190 * Z, cls: 'bf-breathe', css: `left:${boss - 95 * u}px;${up(56)}` });
    ham.firstChild.style.animation = 'none';
    s.add('bf-frame', `${up(-90.6)};height:${110 * u}px;background-size:${300 * u}px 100%`);
    const run = s.add('bf-run', `${up(-8)};height:${16 * u}px;left:${-150 * u}px;background-size:${150 * u}px 100%`);

    const speed = s.phone ? 27 : 44;                                // pixels a second
    const gap = Math.max(250 * u, (W + 220 * u) / GOODS.length);
    const L = gap * GOODS.length;
    const P = (L / speed) * 1000;
    const spot = (i, t) => ((((t / P + (i + .55) / GOODS.length) % 1) + 1) % 1) * L - 150 * u;
    const boxes = GOODS.map((id, i) => {
      const e = s.add('bf-box', `left:0;${up(-14.5)};width:${150 * u}px`);
      const in_ = add(e, 'bf-jog');
      pic(in_, `box-${id}`, { w: 150 * Z });
      const seal = pic(in_, 'seal', { w: 31 * Z, cls: 'bf-seal' });
      seal.style.opacity = 0;
      return { e, in_, seal, was: null };
    });
    s.pic('scanner', { w: 300 * Z, css: `left:${gate - 150 * u}px;${up(-103.9)}` });
    const glow = ['red', 'green'].map((c) => s.add(`bf-lamp ${c}`, `left:${gate - 40 * u}px;${up(c === 'red' ? 192 : 174)};width:${80 * u}px`));
    const left = gate - 94 * u;
    const screen = s.add('bf-screen', `left:${left}px;${up(-4)};width:${188 * u}px;height:${126 * u}px`);
    const rays = GOODS.map((id) => pic(screen, `xray-${id}`, { w: 150 * Z, cls: 'sn-abs', css: `left:${-left}px;bottom:${-3 * u}px` }));
    const beam = add(screen, 'bf-beam');
    add(screen, 'bf-glass');
    const light = (n) => glow.forEach((g, i) => g.classList.toggle('on', i === n));
    if (still) {
      boxes.forEach((b, i) => { b.e.style.transform = rays[i].style.transform = `translateX(${spot(i, 0)}px)`; if (spot(i, 0) + 75 * u > boss) b.seal.style.opacity = 1; });
      light(1);
      return null;
    }
    const trip = [{ transform: `translateX(${-150 * u}px)` }, { transform: `translateX(${L - 150 * u}px)` }];
    let clock;
    boxes.forEach((b, i) => [b.e, rays[i]].forEach((e) => { clock ||= s.go(e, trip, { ms: P, delay: 0, loop: Infinity }); const a = e === boxes[0].e ? clock : s.go(e, trip, { ms: P, loop: Infinity }); a.currentTime = (P * (i + .55)) / GOODS.length; }));
    const t0 = clock.currentTime;
    s.go(run, [{ transform: 'none' }, { transform: `translateX(${150 * u}px)` }], { ms: (150 * u * 1000) / speed, loop: Infinity });

    const DOWN = 1000;                                              // the stamp lands this long after it starts
    const press = async (b) => {
      film(s, ham, 15, 0, 14, 1900);
      await s.wait(DOWN);
      b.seal.style.opacity = 1;
      s.go(b.seal, [{ transform: 'scale(1.7) rotate(-34deg)', opacity: 0 }, { transform: 'scale(.92) rotate(-9deg)', opacity: 1, offset: .6 }, { transform: 'scale(1) rotate(-12deg)', opacity: 1 }], { ms: 620, ease: 'ease-out' });
      s.go(b.in_, [{ transform: 'none' }, { transform: 'scale(1.045,.9)', offset: .16 }, { transform: 'scale(.98,1.035)', offset: .42 }, { transform: 'scale(1.01,.99)', offset: .7 }, { transform: 'none' }], { ms: 1000, ease: 'ease-out', fill: 'none' });
      paper(s, boss, s.h - (top + 74) * u, 5, 60);
    };
    return () => {
      light(1);
      s.each(() => {
        const t = clock.currentTime - t0;
        boxes.forEach((b, i) => {
          const x = spot(i, t) + 75 * u;
          const cross = (at) => b.was !== null && b.was < at && x >= at && x - b.was < 60;
          if (b.was !== null && x < b.was) b.seal.style.opacity = 0, b.seal.getAnimations().forEach((a) => a.cancel());
          if (cross(gate - 100 * u)) light(0);
          if (cross(gate - 34 * u)) s.go(beam, [{ transform: 'translateX(0)', opacity: 0 }, { opacity: 1, offset: .08 }, { opacity: 1, offset: .92 }, { transform: `translateX(${188 * u}px)`, opacity: 0 }], { ms: 2600, ease: 'ease-in-out' });
          if (cross(gate + 78 * u)) light(1);
          if (cross(boss + 38 * u - (speed * DOWN) / 1000)) press(b);   // the corner that gets the seal is under the stamp
          b.was = x;
        });
      });
      (async () => { for (;;) { await s.wait(rnd(2600, 5200)); await film(s, ham, 15, 14, 14, 150); } })();
    };
  }, { cls: 'bf-hall' });

  // ---------- Scale: the columns grow, and the forklift brings the last one ----------
  scene('#formats', (s) => {
    const u = s.u;
    const W = s.w;
    const U = 78;                                                   // units a step of the drawings
    const G = 46;
    duo(s.el, 'racks', { cls: 'bf-racks bf-far' }).forEach((e) => { e.style.height = `${400 * u}px`; e.style.bottom = `${-49 * u}px`; });
    const say = s.add('bf-say');
    say.innerHTML = 'Ready to <em>scale?</em>';
    const x0 = s.phone ? 14 : W / 2 - 96;
    const step = 68 * u;
    const tall = .571 * U;
    const N = 6;
    const at = (c, r) => [x0 + c * step, (G - .02 * U + r * tall) * u];
    const kinds = ['a', 'b', 'a', 'c', 'a', 'd', 'b', 'a', 'e'];
    s.add('bf-shade', `left:${x0 - 8 * u}px;bottom:${(G - 9) * u}px;width:${N * step + 24 * u}px;height:${18 * u}px`);
    const stack = [];
    let n = 0;
    for (let c = 0; c < N; c++) {
      for (let r = 0; r <= c - (c === N - 1); r++, n++) {
        const [x, y] = at(c, r);
        stack.push([s.pic(`crate-${kinds[(n * 4 + c) % kinds.length]}`, { w: .98 * U, css: `left:${x}px;bottom:${y}px;transform-origin:50% 92%;z-index:${r + 1}` }), c, r]);
      }
    }
    const [lx, ly] = at(N - 1, N - 1);
    const last = s.pic('crate-top', { w: .98 * U, css: `left:${lx}px;bottom:${ly}px;z-index:9` });
    // the forklift; its load hangs over the last column when it stands at 0
    const fork = s.add('bf-fork', `left:${lx + (.49 - .58) * U * u}px;bottom:${(G - .22 * U) * u}px;width:${3.4 * U * u}px;height:${2.742 * U * u}px`);
    add(fork, 'bf-shade', `left:22%;right:2%;bottom:${.12 * U * u}px;height:${.2 * U * u}px`);
    const mast = pic(fork, 'fork-inner', { w: 3.4 * U, cls: 'sn-abs' });
    const lift = add(fork, 'sn-abs', 'inset:0');
    pic(lift, 'fork-forks', { w: 3.4 * U, cls: 'sn-abs', css: 'left:0;bottom:0' });
    const load = pic(lift, 'crate-top', { w: .98 * U, cls: 'sn-abs', css: `left:${(.58 - .49) * U * u}px;bottom:${(.22 + .04) * U * u}px` });
    pic(fork, 'fork-body', { w: 3.4 * U, fps: 3, cls: 'sn-abs bf-hum' });
    [1.5, 2.62].forEach((x) => pic(fork, 'fork-wheel', { w: .56 * U, cls: 'sn-abs bf-wheel', css: `left:${(x - .28) * U * u}px;bottom:${(.412 - .28) * U * u}px` }));
    add(fork, 'bf-blink', `left:${(2 + .56 - .3) * U * u}px;bottom:${2.05 * U * u}px;width:${.6 * U * u}px`);
    const high = ly / u - (G - .22 * U) - (.22 + .04) * U;          // how far up the load must go, in units
    if (still) { fork.style.transform = `translateX(${s.phone ? 30 : 150 * u}px)`; load.style.opacity = 0; return null; }
    stack.forEach(([e]) => { e.style.opacity = 0; });
    last.style.opacity = 0;
    say.style.opacity = 0;
    const out = W - lx + 80 * u;
    fork.style.transform = `translateX(${out}px)`;
    const wheels = $$('.bf-wheel', fork);
    let where = out;
    const drive = (to, ms, ease = 'cubic-bezier(.4,.05,.45,1)') => {
      const a = where;
      where = to;
      wheels.forEach((w) => s.go(w, [{ transform: `rotate(${a / (.25 * U * u)}rad)` }, { transform: `rotate(${to / (.25 * U * u)}rad)` }], { ms, ease }));
      return s.run(fork, [{ transform: `translateX(${a}px)` }, { transform: `translateX(${to}px)` }], { ms, ease });
    };
    let h = 0;
    const raise = (to, ms) => {
      const a = h;
      h = to;
      s.go(mast, [{ transform: `translateY(${-a * .52 * u}px)` }, { transform: `translateY(${-to * .52 * u}px)` }], { ms, ease: 'ease-in-out' });
      return s.run(lift, [{ transform: `translateY(${-a * u}px)` }, { transform: `translateY(${-to * u}px)` }], { ms, ease: 'ease-in-out' });
    };
    const near = 96 * u;                                            // clear of the column
    const land = (e, ms = 1150) => {
      e.style.opacity = 1;
      return s.run(e, [{ opacity: 0, transform: `translateY(${-78 * u}px)`, easing: 'cubic-bezier(.45,0,.85,.6)' }, { opacity: 1, transform: `translateY(${-50 * u}px)`, offset: .3, easing: 'cubic-bezier(.5,0,.9,.7)' }, { transform: 'scale(1.05,.9)', offset: .66 }, { transform: 'scale(.985,1.03)', offset: .82 }, { opacity: 1, transform: 'none' }], { ms });
    };
    return async () => {
      await s.wait(400);
      const order = stack.slice().sort((a, b) => a[2] - b[2] || a[1] - b[1]);
      let done;
      for (const [e, c, r] of order) { done = land(e); await s.wait(r ? 330 : 240); }
      await done;
      s.run(say, [{ opacity: 0, transform: 'translateY(14px)' }, { opacity: 1, transform: 'none' }], { ms: 1500, ease: 'ease-out' });
      for (;;) {
        load.style.opacity = 1;
        await drive(near, s.phone ? 5200 : 7000);
        await raise(high + 11, 5200);
        await s.wait(300);
        await drive(0, 2600, 'ease-in-out');
        await raise(high, 1100);
        last.style.opacity = 1;
        load.style.opacity = 0;
        paper(s, lx + .49 * U * u, s.h - ly - tall * u, 20, s.phone ? 50 : 120);
        s.go(last, [{ transform: 'none' }, { transform: 'scale(1.04,.93)', offset: .3 }, { transform: 'none' }], { ms: 700, ease: 'ease-out' });
        await s.wait(700);
        await raise(high - 5, 500);
        await drive(near, 2600, 'ease-in-out');
        await raise(0, 4200);
        await s.wait(5200);
        await drive(out, 7200, 'cubic-bezier(.55,0,.7,.6)');
        await s.wait(9000);
        // it comes back for that one, and takes it away
        await drive(near, 7000);
        await raise(high - 5, 4800);
        await drive(0, 2600, 'ease-in-out');
        await raise(high, 600);
        last.style.opacity = 0;
        load.style.opacity = 1;
        await raise(high + 11, 1100);
        await drive(near, 2600, 'ease-in-out');
        await raise(0, 5000);
        await drive(out, 7200, 'cubic-bezier(.55,0,.7,.6)');
        await s.wait(3500);
      }
    };
  }, { cls: 'bf-hall' });

  // ---------- The truck is loaded at the dock and drives off through town ----------
  scene('#contact', (s) => {
    const u = s.u;
    const W = s.w;
    const U = 86;
    duo(s.el, 'street', { cls: 'sn-land bf-street' }).forEach((e) => { e.style.height = `${372 * u}px`; });
    const home = s.phone ? -252 * u : W / 2 - 570;                  // the warehouse
    const dock = home + 312 * u;
    const X = dock + (s.phone ? 56 : 122) * u;                   // the truck at the dock
    s.add('bf-shade', `left:${home - 14 * u}px;bottom:${39 * u}px;width:${540 * u}px;height:${20 * u}px`);
    s.pic('dock', { w: 2.05 * U, css: `left:${dock - 18 * u}px;bottom:${42 * u}px` });
    const lane = s.add('', 'inset:0');
    s.pic('depot', { w: 3.8 * U, css: `left:${home}px;bottom:${27 * u}px` });
    const truck = s.add('bf-truck', `left:0;bottom:${39 * u}px;width:${5.6 * U * u}px;height:${2.98 * U * u}px`);
    add(truck, 'bf-shade', `left:3%;right:2%;bottom:${-4 * u}px;height:${20 * u}px`);
    add(truck, 'bf-head', `left:${5.44 * U * u}px;bottom:${.2 * U * u}px;width:${2.6 * U * u}px;height:${1.3 * U * u}px`);
    const sway = add(truck, 'sn-abs', 'inset:0;transform-origin:50% 100%');
    const body = pic(sway, 'truck', { w: 5.6 * U, cls: 'sn-abs bf-idle', css: 'left:0;bottom:0' });
    const wheels = [1.3, 4.52].map((x) => pic(truck, 'truck-wheel', { w: .84 * U, cls: 'sn-abs', css: `left:${(x - .42) * U * u}px;bottom:${(.462 - .42) * U * u}px` }));
    const hx = home + (s.phone ? 246 : 206) * u;
    s.add('bf-shade', `left:${hx + 26 * u}px;bottom:${23 * u}px;width:${84 * u}px;height:${15 * u}px`);
    const ham = s.pic('ham-wave', { w: 1.6 * 84, fps: 8, css: `left:${hx}px;bottom:${22 * u}px` });
    truck.style.transform = `translateX(${X}px)`;
    if (still) return null;
    const wave = (on) => ham.classList.toggle('bf-hold', !on);
    wave(false);
    let where = X;
    const drive = (to, ms, ease) => {
      const a = where;
      where = to;
      wheels.forEach((w) => s.go(w, [{ transform: `rotate(${a / (.4 * U * u)}rad)` }, { transform: `rotate(${to / (.4 * U * u)}rad)` }], { ms, ease }));
      return s.go(truck, [{ transform: `translateX(${a}px)` }, { transform: `translateX(${to}px)` }], { ms, ease });
    };
    const smoke = async (go, every) => {
      while (go.playState !== 'finished') {
        const x = truck.getBoundingClientRect().left;
        if (x > -40 && x < W) {
          const p = s.add('bf-smoke', `left:${x + (.12 * U - 9) * u}px;bottom:${(39 + .36 * U - 9) * u}px`);
          s.run(p, [{ transform: 'scale(.3)', opacity: 0 }, { transform: `translate(${-16 * u}px, ${-5 * u}px) scale(.9)`, opacity: .8, offset: .22 }, { transform: `translate(${rnd(-74, -52) * u}px, ${rnd(-46, -26) * u}px) scale(${rnd(2, 2.8)})`, opacity: 0 }], { ms: 3400, ease: 'ease-out' }).then(() => p.remove());
        }
        await s.wait(every);
      }
    };
    const deliver = async (id) => {                                 // out of the warehouse, over the rollers, into the truck
      const b = pic(lane, `box-${id}`, { w: 1.5 * 68, css: `position:absolute;left:0;bottom:${99 * u}px` });
      await s.run(b, [{ transform: `translateX(${dock - 112 * u}px)` }, { transform: `translateX(${X + 44 * u}px)` }], { ms: s.phone ? 5200 : 6400, ease: 'cubic-bezier(.35,.1,.6,.95)' });
      b.remove();
      s.go(sway, [{ transform: 'none' }, { transform: `translateY(${2.6 * u}px) rotate(-.45deg)`, offset: .22 }, { transform: `translateY(${-1.2 * u}px) rotate(.2deg)`, offset: .5 }, { transform: 'none' }], { ms: 1300, ease: 'ease-out', fill: 'none' });
    };
    return async () => {
      const list = ['talk', 'aiugc', 'drama', 'hooks', 'broll', 'ugc', 'pixar'];
      let n = 0;
      for (;;) {
        await s.wait(500);
        let done;
        for (let i = 0; i < 4; i++) { done = deliver(list[n++ % list.length]); await s.wait(3300); }
        await done;
        await s.wait(1100);
        wave(true);
        body.classList.add('go');
        s.go(sway, [{ transform: 'none' }, { transform: `rotate(-.7deg)`, offset: .3 }, { transform: 'none' }], { ms: 3000, ease: 'ease-in-out', fill: 'none' });
        const off = drive(W + 60 * u, s.phone ? 11000 : 17000, 'cubic-bezier(.5,0,.75,.75)');
        smoke(off, 520);
        await off.finished;
        await s.wait(1500);
        wave(false);
        await s.wait(4000);
        const back2 = drive(X, s.phone ? 11000 : 15000, 'cubic-bezier(.2,.4,.35,1)');   // backs up to the dock again
        await back2.finished;
        body.classList.remove('go');
        s.go(sway, [{ transform: 'none' }, { transform: 'rotate(.6deg)', offset: .3 }, { transform: 'none' }], { ms: 1500, ease: 'ease-out', fill: 'none' });
        await s.wait(1600);
      }
    };
  });
}
