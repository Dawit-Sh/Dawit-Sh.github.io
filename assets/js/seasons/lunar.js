// Lunar New Year: a dragon chases its pearl over the old town, a lion takes the green and brings up a scroll, lanterns go down the river
export default function lunar(k) {
  const { add, $, $$, still, rnd, pick, clamp, lerp, scene, rope, air, wrap, dot, pic, duo, load, canvas, seen, glint, wear, url, art, isDark, isPhone } = k;

  // Whose year it is: the one that comes next, or the one that began in the last few days. The browser knows the Chinese calendar.
  const moonYear = (d) => {
    try {
      const y = new Intl.DateTimeFormat('en-u-ca-chinese', { year: 'numeric' }).formatToParts(d).find((p) => p.type === 'relatedYear');
      if (y) return Number(y.value);
    } catch { /* a browser without that calendar: early February is close enough */ }
    return d.getFullYear() - (d.getMonth() < 1 || (d.getMonth() === 1 && d.getDate() < 5) ? 1 : 0);
  };
  const year = moonYear(new Date(Date.now() - 4 * 864e5)) + 1;        // four days back: some browsers are a day out
  const animal = ['Rat', 'Ox', 'Tiger', 'Rabbit', 'Dragon', 'Snake', 'Horse', 'Goat', 'Monkey', 'Rooster', 'Dog', 'Pig'][(year - 4) % 12];
  const pal = art[animal.toLowerCase()] && animal.toLowerCase();       // the goat has a body of its own; the others have their coin

  // a soft light that keeps its colour right to its edge
  const lights = {};
  const halo = (col) => lights[col] || (lights[col] = dot(96, [[0, col], [.22, `${col}8c`], [.55, `${col}2e`], [1, `${col}00`]]));

  // ---------- Silk lanterns from edge to edge ----------
  const swag = 400;
  const even = () => {              // a gap that leaves the last lantern as close to the right edge as the first is to the left
    const f = isPhone() ? .6 : 1;
    const swags = Math.max(1, Math.round(innerWidth / swag / (isPhone() ? .55 : 1)));
    const n = swags * Math.round((innerWidth + 40) / swags / 14);
    let best = 7;
    let least = 99;
    for (let g = isPhone() ? 5 : 7; g <= (isPhone() ? 7 : 9); g++) {
      const a = Math.round(g / 2);
      const off = Math.abs(n - a - (a + g * Math.floor((n - 2 - a) / g)));
      if (off < least) { least = off; best = g; }
    }
    return (best * 14) / f;
  };
  const under = (c, w, h, drop) => {
    const r = w * 1.45;
    c.globalAlpha = isDark() ? .6 : .3;
    c.drawImage(halo('#ff7a35'), -r, drop + h * .34 - r, r * 2, r * 2);
    c.globalAlpha = 1;
  };
  rope({
    strip: 'cord', thick: 7, sag: 22, y: 4, swag,
    get every() { return even(); },
    hang: [{ id: 'lantern-a', w: 38, under }, { id: 'lantern-c', w: 21, under }, { id: 'lantern-b', w: 35, under }, { id: 'lantern-c', w: 21, under }],
  });

  // ---------- The hero, the strip, the photos ----------
  const back = $('.hero-bg');
  pic(back, 'branch-l', { cls: 'ln-branch ln-l' });
  pic(back, 'branch-r', { cls: 'ln-branch ln-r' });
  duo(null, 'hills', { cls: 'ln-far' }).forEach((e) => $('.strip-wrap').prepend(e));
  const strip = $('.strip');
  ['t', 'b'].forEach((n) => glint(add(strip, `ln-trim ${n}`), 'trim'));
  wear('moongate', null, { w: 336, css: 'left:calc(-28px * var(--k, 1));top:calc(-28px * var(--k, 1))' });

  // plum petals let go one at a time, only beside the page
  load('petal').then((im) => {
    const n = art.petal.n;
    const s = art.petal.w;
    air({
      aside: true,
      count: () => 9,
      make: (w, h, first) => ({ x: rnd(0, w), y: first ? rnd(-20, h) : -20, z: rnd(.1, .4), s: rnd(13, 21), v: rnd(15, 26), f: rnd(0, n), w: rnd(2.2, 4.2), r: rnd(0, 6), b: rnd(0, 6) }),
      move: (p, dt, t, w, h) => { p.f += p.w * dt; p.r += .22 * dt; p.y += p.v * dt * (1 + .4 * Math.sin(t * .8 + p.b)); p.x += Math.sin(t * .5 + p.b) * 15 * dt; wrap(p, w, h); },
      draw: (c, p) => {
        c.save();
        c.translate(p.x, p.y);
        c.rotate(p.r);
        c.globalAlpha = .9;
        c.drawImage(im, (Math.floor(p.f) % n) * s, 0, s, s, -p.s / 2, -p.s / 2, p.s, p.s);
        c.restore();
      },
    });
  });

  // ---------- Red envelopes ----------
  $$('.btn:not(.ghost)').forEach((b) => {
    const e = add(null, 'ln-env', '', 'span');
    const img = (id, cls) => { const i = add(null, cls, '', 'img'); i.alt = ''; i.src = url(id); return i; };
    e.append(img('coin-cash', 'ln-coin'), add(null, 'ln-face', '', 'span'));
    add(e, 'ln-flap', '', 'span').append(img('seal', 'ln-seal'));
    b.prepend(e);
  });

  // ---------- Silk that unrolls over an ad, from where the pointer came in ----------
  const rows = $$('.rk-row');
  rows.forEach((r) => {
    ['l', 'r'].forEach((n) => add(add(add(r, `ln-veil ${n}`)), '', '', 'i'));
    r.addEventListener('pointerenter', (e) => r.style.setProperty('--at', `${Math.round(e.clientX - r.getBoundingClientRect().left)}px`));
  });

  // ---------- The coin of the year ----------
  const res = $('#results .head');
  if (res) {
    const z = add(null, 'ln-year');
    res.before(z);
    if (pal) pic(z, pal, { w: 96, fps: 6, cls: 'ln-pal' });
    const gold = add(z, 'ln-gold');
    pic(gold, `coin-${animal.toLowerCase()}`, { w: 124 });
    pic(gold, 'coin-cash', { w: 34, cls: 'ln-cash' });
    pic(gold, 'coin-cash', { w: 27, cls: 'ln-cash' });
    const words = add(z, '', '', 'span');
    words.append('Year of the');
    add(words, '', '', 'b').textContent = animal;
    seen([z], .6);
    k.rest(z);
  }

  // ---------- The dragon ----------
  const FIRE = [['#ffe9b0', '#ffb63e'], ['#ffd0b0', '#ff5a36'], ['#d8ffe6', '#4fc79a'], ['#ffe0ea', '#ff86a8']];
  scene('#work', (s) => {
    const { w, h, u } = s;
    s.add('ln-orb', `--d:${s.phone ? 120 : 132};left:${s.phone ? 12 : 21}%;top:12%`);
    s.duo('hills', { cls: 'ln-land ln-hills' });
    const mist = s.add('ln-mist');
    const cv = s.add('ln-canvas', '', 'canvas');
    s.duo('town', { cls: 'ln-land ln-fade' });
    if (!still) s.go(mist, [{ transform: 'translateX(-9%)' }, { transform: 'translateX(9%)' }], { ms: 46000, ease: 'ease-in-out', loop: Infinity, alt: true });

    const c = canvas(cv, w, h, 1.5);
    const S = (s.phone ? 60 : 58) * u;                    // pixels in one unit of the model
    const LEN = 12.6 * S;
    const STEP = 4.5 * u;
    const N = Math.round(LEN / STEP);
    let part;                                             // the pictures, once they are here
    let cut;                                              // which piece of the skin goes on which slice, and how thick it is there
    const ready = Promise.all(['dragon-head', 'dragon-body', 'dragon-leg', 'dragon-tail', 'pearl'].map(load)).then(([head, body, leg, tail, pearl]) => {
      const shade = document.createElement('canvas');     // the legs on the far side are darker
      shade.width = leg.width;
      shade.height = leg.height;
      const g = shade.getContext('2d');
      g.drawImage(leg, 0, 0);
      g.globalCompositeOperation = 'source-atop';
      g.fillStyle = 'rgba(80,0,16,.36)';
      g.fillRect(0, 0, leg.width, leg.height);
      part = { head, body, leg, shade, tail, pearl };
      const one = body.width / 2.4;
      let at = 0;
      cut = Array.from({ length: N }, (_, i) => {
        const q = i / N;
        const fat = q < .1 ? lerp(.84, 1, q / .1) : 1 - .7 * clamp((q - .22) / .78) ** 1.35;
        const len = (STEP / (S * fat)) * one;
        at = (at + len) % body.width;
        const wide = len * 1.6;
        return { fat, wide, x: clamp(body.width - at, 0, body.width - wide) };
      });
    });

    const d = { x: -200 * u, way: 1, f: 1.2 };
    const track = (x) => h * (s.phone ? .4 : .37) + Math.sin(x / (92 * u) + d.f) * h * .082 + Math.sin(x / (260 * u) + 2 * d.f) * h * .066;
    const slope = (x) => (track(x + 2) - track(x - 2)) / 4;
    const beard = [[.968, .5], [.93, .665]].map((a) => ({ a, p: Array.from({ length: 16 }, (_, i) => ({ x: d.x - i * 12 * u, y: h * .4 })) }));
    const stamp = (im, x, y, a, wide, ax, ay, sx = 0, sw = im.width) => {
      const tall = (wide * im.height) / sw;
      c.save();
      c.translate(x, y);
      c.rotate(a);
      c.drawImage(im, sx, 0, sw, im.height, -ax * wide, -ay * tall, wide, tall);
      c.restore();
    };
    const paint = (t, dt) => {
      if (!part) return;
      c.save();
      if (d.way < 0) { c.translate(w, 0); c.scale(-1, 1); }
      // the pearl teases: it hangs back, then darts on
      const px = d.x + (176 + 24 * Math.sin(t * .55)) * u;
      const py = Math.max(44 * u, track(px) + Math.sin(t * .9) * 15 * u - 8 * u);
      const r = (72 + 7 * Math.sin(t * 1.7)) * u;
      c.globalAlpha = isDark() ? .75 : .6;
      c.drawImage(halo(isDark() ? '#ffb452' : '#ffe08a'), px - r, py - r, r * 2, r * 2);
      c.globalAlpha = 1;
      stamp(part.pearl, px, py, slope(px) * .5, 58 * u, .63, .55);
      // walk back from the neck along the path it has flown
      const P = [];
      let x = d.x;
      for (let i = 0; i < N; i++) {
        const a = Math.atan(slope(x));
        P.push([x, track(x) + Math.sin(t * 1.25 - i * .055) * 3.2 * u * Math.min(1, i / 20), a]);
        x -= Math.cos(a) * STEP;
      }
      const leg = (im, at, ph, dx) => {
        const i = Math.round(at * N);
        const [lx, ly, a] = P[i];
        const f = cut[i].fat;
        stamp(im, lx + dx * u, ly + .12 * S * f, a + .16 * Math.sin(t * 1.05 + ph) + .05, 1.95 * S * f, .41, .2);
      };
      leg(part.shade, .53, 2.6, 16);
      leg(part.shade, .17, .8, 18);
      const end = P[N - 1];
      stamp(part.tail, end[0] + 5 * u, end[1], end[2] + .16 * Math.sin(t * 1.3), 1.75 * S, .95, .52);
      const { body } = part;
      const unit = (S * 2.4) / body.width;
      for (let i = N - 1; i >= 0; i--) {
        const { fat, wide, x: sx } = cut[i];
        const [bx, by, a] = P[i];
        const tall = body.height * unit * fat;
        c.save();
        c.translate(bx, by);
        c.rotate(a);
        c.drawImage(body, sx, 0, wide, body.height, -STEP * .8, -.596 * tall, STEP * 1.6, tall);
        c.restore();
      }
      leg(part.leg, .56, 0, 0);
      leg(part.leg, .2, 3.4, 0);
      const a = P[0][2] * .75 + .05 * Math.sin(t * .9);
      const n = art['dragon-head'].n;
      const fw = part.head.width / n;
      const hw = 3.35 * S;
      const hh = (hw * part.head.height) / fw;
      const [hx, hy] = [P[0][0] + 5 * u, P[0][1] - 2 * u];
      const hold = (fx, fy) => { const ox = (fx - .375) * hw; const oy = (fy - .57) * hh; return [hx + ox * Math.cos(a) - oy * Math.sin(a), hy + ox * Math.sin(a) + oy * Math.cos(a)]; };
      stamp(part.head, hx, hy, a, hw, .375, .57, (Math.floor(t * 7) % n) * fw, fw);
      // two long whiskers trail behind
      beard.forEach((b, j) => {
        [b.p[0].x, b.p[0].y] = hold(...b.a);
        const L = (j ? 6.6 : 9.4) * u;
        for (let i = 1; i < b.p.length; i++) {
          const [p, q] = [b.p[i], b.p[i - 1]];
          const turn = (i / b.p.length) ** .8;         // out from the lip first, then back in a long curl
          const way = (j ? lerp(.75, 3.35, turn) : lerp(-.85, -3.5, turn)) + .3 * Math.sin(t * 1.5 - i * .55 + j * 2);
          p.x += (64 + 170 * Math.cos(way)) * u * dt;
          p.y += 170 * Math.sin(way) * u * dt;
          const gap = Math.hypot(p.x - q.x, p.y - q.y) || 1;
          p.x = q.x + ((p.x - q.x) / gap) * L;
          p.y = q.y + ((p.y - q.y) / gap) * L;
        }
        c.lineCap = 'round';
        [['#9a5a10', 1.2], ['#ffd377', 0]].forEach(([col, more]) => {
          c.strokeStyle = col;
          const mid = (i) => [(b.p[i - 1].x + b.p[i].x) / 2, (b.p[i - 1].y + b.p[i].y) / 2];
          for (let i = 1; i < b.p.length - 1; i++) {
            c.lineWidth = (3.5 * (1 - i / b.p.length) + .5 + more) * u;
            c.beginPath();
            c.moveTo(...(i > 1 ? mid(i) : [b.p[0].x, b.p[0].y]));
            c.quadraticCurveTo(b.p[i].x, b.p[i].y, ...mid(i + 1));
            c.stroke();
          }
        });
      });
      c.restore();
    };

    if (still) {
      d.x = w * .66;
      ready.then(() => { beard.forEach((b) => b.p.forEach((p, i) => { p.x = d.x - i * 12 * u; p.y = track(d.x) + 20 * u; })); for (let i = 0; i < 90; i++) paint(1, .05); c.clearRect(0, 0, w, h); paint(1, .05); });
      return null;
    }

    // soft fireworks far away, only at night
    const shells = [];
    const spark = (dt) => {
      c.globalCompositeOperation = 'lighter';
      c.lineCap = 'round';
      for (let i = shells.length - 1; i >= 0; i--) {
        const e = shells[i];
        e.t += dt;
        const q = e.t / 3.7;
        if (q >= 1) { shells.splice(i, 1); continue; }
        if (q < .22) { c.globalAlpha = .3 * (1 - q / .22); c.drawImage(halo(e.c[1]), e.x - e.r * 1.2, e.y - e.r * 1.2, e.r * 2.4, e.r * 2.4); }
        const go = (v, t) => { const f = 1 - Math.exp(-2.1 * t); return [e.x + v[0] * e.r * f, e.y + v[1] * e.r * f + 6 * u * t * t]; };
        c.globalAlpha = clamp((1 - q) * 1.5) * .85;
        [0, 1].forEach((m) => {
          c.strokeStyle = e.c[m];
          c.lineWidth = (m ? 2.6 : 1.9) * u * (1 - q * .45);
          c.beginPath();
          e.v.forEach((v, j) => {
            if (j % 2 !== m) return;
            const a = go(v, e.t);
            const b = go(v, Math.max(0, e.t - .16 - .3 * q));
            c.moveTo(a[0] + .01, a[1]);
            c.lineTo(...b);
          });
          c.stroke();
        });
      }
      c.globalAlpha = 1;
      c.globalCompositeOperation = 'source-over';
    };
    let flying = false;
    let dirty = false;
    let next = 2;
    s.each((dt, t) => {
      if (flying) d.x += 64 * u * dt * (1 + .2 * Math.sin(t * .5));
      if (isDark() && (next -= dt) < 0) {
        next = rnd(3.6, 6.4);
        const n = s.phone ? 56 : 100;
        shells.push({ x: rnd(.06, .94) * w, y: rnd(.12, .34) * h, r: rnd(58, 104) * u, t: 0, c: pick(FIRE), v: Array.from({ length: n }, () => { const z = rnd(-1, 1); const a = rnd(0, 6.283); const f = Math.sqrt(1 - z * z); return [f * Math.cos(a), f * Math.sin(a)]; }) });
      }
      if (!flying && !shells.length && !dirty) return;
      c.clearRect(0, 0, w, h);
      dirty = flying || shells.length > 0;
      if (shells.length) spark(dt / k.EASY);
      if (flying) paint(t, dt);
    });
    return async () => {
      await ready;
      for (;;) {
        d.x = -210 * u;
        d.f = rnd(0, 6);
        beard.forEach((b) => b.p.forEach((p, i) => { p.x = d.x - i * 12 * u; p.y = track(d.x); }));
        flying = true;
        while (d.x < w + LEN + 110 * u) await s.wait(500);
        flying = false;
        await s.wait(7000);
        d.way *= -1;
      }
    };
  });

  // ---------- The lion takes the green ----------
  scene('#formats', (s) => {
    const { u, w } = s;
    const FLOOR = 40;
    const LW = 300;
    const MOUTH = { x: 243, y: 174 };                      // where it is when he stands up, in units from his corner
    const cx = w * (s.phone ? .1 : .4);                    // his left corner on his spot
    const at = (x, y = 0) => `left:${x}px;bottom:calc(var(--u)*${FLOOR + y})`;
    s.duo('hills', { cls: 'ln-land ln-hills' });
    s.add('ln-stage');
    s.pic('drum', { w: s.phone ? 84 : 118 }).style.cssText += at(w * (s.phone ? .02 : .15), 2);
    const pole = s.pic('crackers', { w: s.phone ? 74 : 92 });
    pole.style.cssText += at(w * (s.phone ? .78 : .77), 2);
    const lion = s.add('ln-lion', `${at(cx, -10)};width:calc(var(--u)*${LW});height:calc(var(--u)*283)`);
    add(lion, 'ln-shade ln-abs', 'position:absolute;left:12%;right:16%;bottom:0');
    const film = {
      walk: pic(lion, 'lion-walk', { w: LW, fps: 6 }),        // six frames at 50 a second: his feet do not slide
      idle: pic(lion, 'lion-idle', { w: LW, fps: 6 }),
      rise: pic(lion, 'lion-rise', { w: LW, cls: 'ln-once' }),
      chew: pic(lion, 'lion-chew', { w: LW, fps: 7 }),
    };
    const show = (n) => Object.entries(film).forEach(([m, e]) => e.classList.toggle('on', m === n));
    const n = art['lion-rise'].n;
    const end = `translateX(${(-100 * (n - 1)) / n}%)`;
    const reel = film.rise.firstChild;
    const stand = (up) => { show('rise'); return s.run(reel, [{ transform: up ? 'none' : end }, { transform: up ? end : 'none' }], { ms: 2100, ease: `steps(${n - 1})` }); };

    const SW = 62;
    const SH = (SW * art.scroll.h) / art.scroll.w;
    const paper = s.add('ln-scroll', `left:${cx + (MOUTH.x - SW / 2) * u}px;bottom:calc(var(--u)*${FLOOR - 10 + MOUTH.y} - var(--u)*${SH.toFixed(1)});height:calc(var(--u)*${SH.toFixed(1)});transform:translateY(0)`);
    const sheet = pic(paper, 'scroll', { w: SW });
    const rod = s.pic('rod', { w: SW, css: `left:${cx + (MOUTH.x - SW / 2) * u}px;bottom:calc(var(--u)*${FLOOR - 10 + MOUTH.y} - var(--u)*${(SH + 6).toFixed(1)})` });
    if (still) {
      reel.style.transform = end;
      show('rise');
      return null;
    }
    const roll = (open, ms) => {
      const y = SH * .93 * u;
      const o = { ms, ease: 'cubic-bezier(.45,.05,.3,1)' };
      const f = (a, b) => [{ transform: `translateY(${open ? a : b}px)` }, { transform: `translateY(${open ? b : a}px)` }];
      s.go(sheet, f(y, 0), o);
      s.go(rod, f(-y, 0), o);
      return s.run(paper, f(-y, 0), o);
    };
    const out = (on) => [paper, rod].forEach((e) => { e.style.visibility = on ? '' : 'hidden'; });
    out(false);

    const GW = 82;
    const GH = (GW * art.cabbage.h) / art.cabbage.w;
    const green = s.add('', `left:${cx + (MOUTH.x - GW * .42) * u}px;bottom:calc(var(--u)*${(FLOOR - 10 + MOUTH.y - GH * .52).toFixed(1)});visibility:hidden`);
    pic(green, 'cabbage', { w: GW });
    // a sky lantern brings it, and flies off when it is gone
    const lift = s.add('ln-lift', `left:${cx + (MOUTH.x - 17) * u}px;bottom:calc(var(--u)*${(FLOOR - 10 + MOUTH.y + GH * .42 + 28).toFixed(1)});visibility:hidden`);
    add(lift, 'ln-glow');
    pic(lift, 'skylantern', { w: 46 });
    add(lift, 'ln-thread');
    const far = w - cx - MOUTH.x * u + 70 * u;
    const hang = (y) => `translate(${26 * u}px,${(y - 42) * u}px)`;       // where it waits, just out of reach
    const both = (f, o) => Promise.all([green, lift].map((e) => s.run(e, f, o)));
    const mouth = [cx + MOUTH.x * u, FLOOR - 10 + MOUTH.y];
    const leaves = Array.from({ length: s.phone ? 7 : 11 }, (_, i) => {
      const e = s.pic('leaf', { w: rnd(22, 32), fps: 7, phase: i * .13 });
      e.style.cssText += `left:${mouth[0] - 14 * u}px;bottom:calc(var(--u)*${mouth[1] - 14});visibility:hidden`;
      return e;
    });
    const toss = () => leaves.forEach((e, i) => {
      const a = -2.9 + (i / (leaves.length - 1)) * 2.7;
      const x = Math.cos(a) * rnd(70, 170) * u;
      const y = Math.sin(a) * rnd(40, 88) * u;
      e.style.visibility = '';
      s.run(e, [{ transform: 'scale(.4)', opacity: 1 }, { transform: `translate(${x}px,${y}px) rotate(${rnd(-90, 90)}deg)`, offset: .3, easing: 'cubic-bezier(.4,0,.7,1)' }, { transform: `translate(${x * 1.35}px,${(mouth[1] - FLOOR - rnd(-6, 20)) * u}px) rotate(${rnd(-160, 160)}deg)`, opacity: 1, offset: .86 }, { transform: `translate(${x * 1.35}px,${(mouth[1] - FLOOR) * u}px) rotate(0)`, opacity: 0 }], { ms: rnd(3800, 5200), delay: i * 60, ease: 'cubic-bezier(.1,.7,.4,1)' }).then(() => { e.style.visibility = 'hidden'; });
    });

    // the firecrackers go off while the scroll is out: small sparks at the end of the string
    const cv = s.add('', `left:${pole.offsetLeft - 60 * u}px;bottom:0;width:${240 * u}px;height:${240 * u}px`, 'canvas');
    const c = canvas(cv, 240 * u, 240 * u, 1.5);
    const bits = [];
    let pop = 0;
    let dirty = false;
    s.each((dt) => {
      if (pop <= 0 && !bits.length && !dirty) return;
      c.clearRect(0, 0, 240 * u, 240 * u);
      dirty = bits.length > 0;
      if ((pop -= dt) > 0 && Math.random() < dt * 5) {
        const x = (60 + (s.phone ? 74 : 92) * .76 + rnd(-6, 6)) * u;
        const y = rnd(112, 178) * u;
        for (let i = 0; i < 13; i++) { const a = rnd(0, 6.283); const v = rnd(14, 60) * u; bits.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 14 * u, t: 0, l: rnd(.8, 1.7), c: pick(['#ffd66e', '#ff8a3c', '#fff1c4', '#e8331f']) }); }
        bits.push({ x, y, vx: 0, vy: 0, t: 0, l: .5, c: '#ffd27a', halo: 34 * u });
      }
      for (let i = bits.length - 1; i >= 0; i--) {
        const b = bits[i];
        b.t += dt;
        const q = b.t / b.l;
        if (q >= 1) { bits.splice(i, 1); continue; }
        c.globalAlpha = 1 - q;
        if (b.halo) { c.drawImage(halo(b.c), b.x - b.halo, b.y - b.halo, b.halo * 2, b.halo * 2); continue; }
        b.vx *= 1 - 1.4 * dt;
        b.vy += 34 * u * dt;
        b.x += b.vx * dt;
        b.y += b.vy * dt;
        c.fillStyle = b.c;
        c.beginPath();
        c.arc(b.x, b.y, 1.9 * u * (1 - q * .5), 0, 7);
        c.fill();
      }
    });

    const from = -cx - (LW + 20) * u;
    const go = (a, b) => { show('walk'); return s.run(lion, [{ transform: `translateX(${a}px)` }, { transform: `translateX(${b}px)` }], { ms: (Math.abs(b - a) / (50 * u)) * 1000 }); };
    show('walk');
    lion.style.transform = `translateX(${from}px)`;
    return async () => {
      for (;;) {
        await go(from, 0);
        show('idle');
        await s.wait(1600);
        [green, lift].forEach((e) => { e.style.visibility = ''; });
        await both([{ transform: `translate(${far}px,${-46 * u}px)` }, { transform: `translate(${far * .66}px,${-22 * u}px)`, offset: .3 }, { transform: `translate(${far * .3}px,${-44 * u}px)`, offset: .64 }, { transform: hang(0) }], { ms: Math.max(8000, (far / (66 * u)) * 1000), ease: 'cubic-bezier(.3,.3,.4,1)' });
        await both([{ transform: hang(0) }, { transform: hang(-7) }, { transform: hang(0) }], { ms: 2600, ease: 'ease-in-out' });
        both([{ transform: hang(0) }, { transform: 'none' }], { ms: 2100, ease: 'ease-in-out' });
        await stand(true);
        toss();
        green.style.visibility = 'hidden';
        s.run(lift, [{ transform: 'none', opacity: 1 }, { transform: `translate(${50 * u}px,${-30 * u}px) rotate(4deg)`, opacity: 1, offset: .45 }, { transform: `translate(${150 * u}px,${-52 * u}px) rotate(-3deg)`, opacity: 0 }], { ms: 7000, ease: 'ease-in' });
        show('chew');
        await s.wait(4200);
        show('rise');
        out(true);
        pop = 6;
        await roll(true, 3400);
        await s.wait(Math.max(9000, 2800 * k.TEMPO));          // long enough to read it
        await roll(false, 2600);
        out(false);
        await stand(false);
        show('idle');
        await s.wait(2400);
        await go(0, w - cx + 30 * u);
        await s.wait(5000);
      }
    };
  });

  // ---------- Lanterns on the river ----------
  scene('#contact', (s) => {
    const { u, w, h } = s;
    const wide = Math.max(w, 1430 * u);
    const tall = (wide * art['river-day'].h) / art['river-day'].w;   // how much of the scene the river picture fills
    const mx = s.phone ? .16 : .3;
    s.add('ln-orb', `--d:${s.phone ? 96 : 92};left:calc(${mx * 100}% - var(--u)*46);top:14%`);
    // sky lanterns go up behind the roofs
    const ups = (s.phone ? [.36, .62, .86] : [.09, .42, .5, .64, .83, .93]).map((x, i) => {
      const e = s.add('ln-up', `left:${x * 100}%;bottom:${Math.round(tall * .5)}px`);
      add(e, 'ln-glow');
      pic(e, 'skylantern', { w: [34, 22, 40, 27, 36, 24][i] });
      return e;
    });
    const river = s.add('ln-land ln-fade', `aspect-ratio:${art['river-day'].w}/${art['river-day'].h}`);
    duo(river, 'river', { css: 'width:100%' });
    s.add('ln-streak', `left:calc(${mx * 100}% - var(--u)*42);bottom:${Math.round(tall * .1)}px;height:${Math.round(tall * .27)}px`);
    const float = (id, wd, x, y, light) => {
      const e = s.add(light ? 'ln-lotus' : 'ln-boat', `left:${x}px;bottom:${Math.round(tall * y)}px;width:calc(var(--u)*${wd})`);
      if (light) add(e, 'ln-glow');
      const bob = add(e);
      pic(bob, id, { w: wd });
      pic(e, id, { w: wd, cls: 'ln-mirror', css: `margin-top:${light ? -7 : -5}%` });
      return { e, bob };
    };
    const BW = s.phone ? 190 : 216;
    const ship = float('boat', BW, w * (still ? .42 : 0), .24);
    if (pal) ship.bob.prepend(pic(null, pal, { w: BW * .3, fps: 6, css: `position:absolute;left:47%;bottom:31%` }));
    const lots = (s.phone ? [[.1, .13, 46], [.52, .19, 34], [.82, .11, 50]] : [[.07, .17, 46], [.2, .1, 60], [.44, .15, 48], [.66, .1, 58], [.8, .19, 40], [.93, .12, 54]]).map(([x, y, wd]) => float('lotus', wd, x * w, y, true));
    if (still) {
      ups.forEach((e, i) => { e.style.transform = `translateY(${-tall * [.42, .3, .5, .36, .46, .28][i]}px)`; });
      return null;
    }
    ups.forEach((e, i) => {
      const y = h - tall * .5 - 56 * u;
      const sway = rnd(10, 26) * (i % 2 ? 1 : -1) * u;
      const a = s.go(e, [{ transform: 'none', opacity: 0 }, { transform: `translate(${sway}px,${-y * .22}px) rotate(2deg)`, opacity: 1, offset: .2 }, { transform: `translate(${-sway * .4}px,${-y * .6}px) rotate(-2deg)`, opacity: 1, offset: .6 }, { transform: `translate(${sway * 1.3}px,${-y}px) rotate(1deg)`, opacity: 0 }], { ms: 42000 + i * 3700, loop: Infinity });
      a.currentTime = 42000 * ((i * .37 + .22) % 1);
    });
    lots.forEach(({ e, bob }, i) => {
      s.go(e, [{ transform: `translateX(${-26 * u}px)` }, { transform: `translateX(${26 * u}px)` }], { ms: 17000 + i * 1900, ease: 'ease-in-out', loop: Infinity, alt: true });
      s.go(bob, [{ transform: 'rotate(-1.6deg)' }, { transform: `translateY(${-2.4 * u}px) rotate(1.6deg)` }], { ms: 3600 + i * 300, ease: 'ease-in-out', loop: Infinity, alt: true });
    });
    s.go(ship.bob, [{ transform: 'rotate(-.9deg)' }, { transform: `translateY(${-2 * u}px) rotate(1.1deg)` }], { ms: 4200, ease: 'ease-in-out', loop: Infinity, alt: true });
    ship.e.style.visibility = 'hidden';
    return async () => {
      for (;;) {
        ship.e.style.visibility = '';
        await s.run(ship.e, [{ transform: `translateX(${-(BW + 30) * u}px)` }, { transform: `translateX(${w + 30 * u}px)` }], { ms: ((w + BW * u) / (34 * u)) * 1000 });
        await s.wait(5000);
      }
    };
  });
}
