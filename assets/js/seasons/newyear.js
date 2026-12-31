// New Year: the year flips over behind the headline and floats up as balloons above the city; fireworks; penguins, champagne, a dance floor
export default function newyear(k) {
  const { add, $, $$, still, rnd, pick, clamp, scene, rope, air, wrap, dot, pic, duo, follow, wear, canvas, onWidth, isDark, isPhone, TEMPO, EASY } = k;

  // The year that is coming, or that has just begun
  const now = new Date();
  const year = now.getMonth() > 5 ? now.getFullYear() + 1 : now.getFullYear();
  const midnight = new Date(year, 0, 1);
  const digits = [...String(year)];
  const before = [...String(year - 1)];

  // ---------- Fireworks: every spark's place is worked out from its age, so a shell is only a list of directions ----------
  const GOLD = [['#fff3cf', '#ffd46b', '#e59a1c'], ['#ffe9f0', '#ff8fae', '#d13b6c'], ['#e9f1ff', '#8fb8ff', '#3e62d8'], ['#fff', '#ffe3a1', '#f0b440']];
  const INK = [['#e9ac2f', '#d08a10', '#a86a08'], ['#e4567f', '#c9355f', '#a01f48'], ['#5f82e6', '#3a57c4', '#24398f'], ['#f0b940', '#dd9a1c', '#b67a10']];
  const SHAPES = {
    ball: () => { const z = rnd(-1, 1); const a = rnd(0, 6.283); const r = Math.sqrt(1 - z * z); return [r * Math.cos(a), r * Math.sin(a)]; },
    ring: (i, n) => { const a = (i / n) * 6.283; return [Math.cos(a), Math.sin(a) * .42]; },
    play: (i, n) => {                 // a play button, because this is a video editor's sky
      const t = (i / n) * 3;
      const P = [[-.62, -.86], [.9, 0], [-.62, .86], [-.62, -.86]];
      const [a, b] = [P[Math.floor(t)], P[Math.floor(t) + 1]];
      const f = t % 1;
      return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f];
    },
  };
  function sky(host, cls) {
    const cv = add(host, cls, '', 'canvas');
    let c, w, h;
    const size = () => { w = host.clientWidth; h = host.clientHeight; c = canvas(cv, w, h, 1.5); };
    size();
    onWidth(size);
    const shells = [];
    const launch = (x, y, o = {}) => {
      const n = o.n || (isPhone() ? 60 : 110);
      const shape = SHAPES[o.shape || 'ball'];
      const set = o.set ?? Math.floor(Math.random() * 4);
      shells.push({ x, y, t: -(o.rise ?? 1.7), r: o.r || rnd(90, 150), set, from: o.from ?? h, long: o.long || 1, sparks: Array.from({ length: n }, (_, i) => [...shape(i, n), i % 3, rnd(.9, 1.06)]) });
    };
    const at = (s, p, t) => {         // shoots out, slows down in the air, then sinks
      const q = 1 - Math.exp(-2.6 * t);
      return [s.x + p[0] * p[3] * s.r * q, s.y + p[1] * p[3] * s.r * q + 11 * s.long * t * t];
    };
    const draw = (dt) => {
      if (!shells.length) return;
      c.clearRect(0, 0, w, h);
      const dark = isDark(host);
      c.globalCompositeOperation = dark ? 'lighter' : 'source-over';
      c.lineCap = 'round';
      for (let i = shells.length - 1; i >= 0; i--) {
        const s = shells[i];
        s.t += dt * .8;
        const col = (dark ? GOLD : INK)[s.set];
        if (s.t < 0) {                // climbing: a spark with a tail
          const p = 1 + s.t / 1.7;
          const y = s.from + (s.y - s.from) * (1 - (1 - p) ** 2.2);
          const x = s.x + Math.sin(p * 5) * 3;
          const g = c.createLinearGradient(x, y, x, y + 46);
          g.addColorStop(0, col[1]);
          g.addColorStop(1, 'transparent');
          c.globalAlpha = .9;
          c.strokeStyle = g;
          c.lineWidth = 2;
          c.beginPath();
          c.moveTo(x, y);
          c.lineTo(x, y + 46);
          c.stroke();
          continue;
        }
        const life = 3.4 * s.long;
        const q = s.t / life;
        if (q >= 1) { shells.splice(i, 1); continue; }
        if (s.t < .5 && dark) {
          const r = s.r * 1.1;
          const g = c.createRadialGradient(s.x, s.y, 0, s.x, s.y, r);
          g.addColorStop(0, col[1]);
          g.addColorStop(1, 'transparent');
          c.globalAlpha = .34 * (1 - s.t / .5);
          c.fillStyle = g;
          c.fillRect(s.x - r, s.y - r, r * 2, r * 2);
        }
        for (let m = 0; m < 3; m++) {
          c.strokeStyle = col[q > .55 ? Math.min(2, m + 1) : m];
          c.lineWidth = (dark ? 2.3 : 3) * (1 - q * .5);
          c.globalAlpha = clamp((1 - q) * 1.7) * (q > .5 ? .55 + .45 * Math.sin(s.t * 22 + m * 2) : 1);
          c.beginPath();
          for (const p of s.sparks) {
            if (p[2] !== m) continue;
            const a = at(s, p, s.t);
            const b = at(s, p, Math.max(0, s.t - .13 - .16 * q));
            c.moveTo(a[0] + .01, a[1]);
            c.lineTo(b[0], b[1]);
          }
          c.stroke();
        }
      }
      c.globalAlpha = 1;
      if (!shells.length) c.clearRect(0, 0, w, h);
    };
    return { launch, draw, cv, get w() { return w; }, get h() { return h; } };
  }

  // ---------- The hero: a split-flap board as wide as the page ----------
  const hero = $('.hero');
  const back = $('.hero-bg');
  add(back, 'ny-rays');
  const board = add(back, 'ny-board');
  const flaps = digits.map((d, i) => {
    const f = add(board, 'ny-flap');
    let shown = still ? d : before[i];
    const half = (cls, t) => { const e = add(f, cls); add(e, '', '', 'b').textContent = t; return e; };
    const top = half('t', shown);
    const low = half('l', shown);
    return {
      f,
      async to(next, slow = 900) {    // the upper half falls forward and lands as the lower half
        const ms = slow / TEMPO;
        const a = half('t ny-fall', shown);
        const b = half('l ny-land', next);
        top.firstChild.textContent = next;
        shown = next;
        a.animate([{ transform: 'rotateX(0)', filter: 'brightness(1)' }, { transform: 'rotateX(-90deg)', filter: 'brightness(.86)' }], { duration: ms * .5, easing: 'cubic-bezier(.5,0,.9,.5)', fill: 'both' });
        await b.animate([{ transform: 'rotateX(90deg)', filter: 'brightness(.94)' }, { transform: 'rotateX(0)', offset: .62 }, { transform: 'rotateX(13deg)', offset: .78 }, { transform: 'rotateX(0)', filter: 'brightness(1)' }], { duration: ms * .85, delay: ms * .5, easing: 'ease-out', fill: 'both' }).finished;
        low.firstChild.textContent = next;
        a.remove();
        b.remove();
      },
    };
  });
  if (!still) {
    const fire = sky(back, 'ny-sky');
    // only where there are no words: the two sides of the page, and over the words on the right
    const spots = () => {              // x, y and how big
      const m = (innerWidth - 1152) / 2;
      if (isPhone()) return [[innerWidth * .93, .1, 42], [innerWidth * .08, .07, 36]];
      const words = $('.lede').getBoundingClientRect();
      const top = back.getBoundingClientRect().top;
      const room = words.top - $('.fr').getBoundingClientRect().top;
      const y = (words.top - top - room / 2) / fire.h;
      const big = Math.min(150, room * .42);
      if (m < 60) return [[words.right - big * 1.3, y, big], [words.left + big * 1.2, y, big * .8]];
      const r = Math.min(150, m * .52);
      return [[m * .46, .3, r], [innerWidth - m * .46, .24, r], [words.left + words.width / 2, y, big], [m * .46, .56, r], [innerWidth - m * .46, .52, r]];
    };
    const volley = async (n = 7) => {
      const list = spots();
      for (let i = 0; i < n; i++) {
        const [x, y, r] = list[i % list.length];
        fire.launch(x, y * fire.h + rnd(-24, 24), { r: r * rnd(.8, 1), from: fire.h * .78, shape: i === 2 ? 'play' : pick(['ball', 'ball', 'ring']) });
        await wait(rnd(900, 1500) * EASY);  // no more than three a second, or a sky full of them flashes
      }
    };
    let on = true;
    new IntersectionObserver(([e]) => { on = e.isIntersecting; }).observe(hero);
    const wait = (ms) => new Promise((ok) => { setTimeout(async () => { while (!on || document.hidden) await new Promise((r) => { setTimeout(r, 500); }); ok(); }, ms / TEMPO); });
    k.each(back, (dt) => fire.draw(dt), EASY);
    (async () => {
      await wait(2300);
      await Promise.all(flaps.map(async (f, i) => { await wait(i * 420); return f.to(digits[i], i === 3 ? 2100 : 1300); }));   // the whole board turns, the new number last
      volley();
      for (;;) {
        await wait(24000);
        await Promise.all(flaps.map(async (f, i) => {          // the whole board runs through and comes home to the year
          await wait(i * 330);
          for (let n = 0; n < 4; n++) await f.to(String((Number(digits[i]) + 7 + n) % 10), 620);
          return f.to(digits[i], 1300);
        }));
        volley(5);
      }
    })();
  }

  rope({
    strip: 'beads', thick: 15, sag: 34, y: 4, swag: 420, thread: 'rgba(200,152,60,.95)',
    every: 132,
    hang: [{ id: 'star-gold', w: 34, drop: 14 }, { id: 'comb-ivory', w: 46, drop: 5 }, { id: 'star-rose', w: 27, drop: 24 }, { id: 'disco', w: 45, drop: 8 }, { id: 'star-gold', w: 25, drop: 28 }, { id: 'comb-navy', w: 40, drop: 8 }, { id: 'star-gold', w: 31, drop: 18 }, { id: 'comb-rose', w: 44, drop: 6 }],
  });
  k.glint(add($('.strip'), 'ny-fringe'), 'fringe');
  wear('partyhat', { w: 18, css: 'left:6px;top:-15px;transform:rotate(-9deg)' }, { w: 88, css: 'left:37.5%;top:-20%;transform:rotate(-5deg)' });

  const rows = $$('.rk-row');
  rows.forEach((r) => add(r, 'ny-fizz').append(add(null, '', '', 'i')));
  follow(rows);

  // ---------- Foil confetti, sparse ----------
  const foil = [['#f4cf7c', '#c78f24'], ['#fdf0cf', '#dcc083'], ['#e88ba0', '#b94a66'], ['#5a70c4', '#2c3c86']];
  air({
    aside: true,
    count: () => 34,
    make: (w, h) => { const z = Math.random(); return { x: rnd(0, w), y: rnd(-20, h), z: .12 + z * .45, s: 4 + z * 6, v: 13 + z * 20, a: rnd(0, 6), w: rnd(.5, 1.3), b: rnd(0, 6), c: pick(foil), curl: Math.random() < .28 }; },
    move: (p, dt, t, w, h) => { p.a += p.w * dt; p.y += p.v * dt * (1 + .35 * Math.sin(p.a * 2)); p.x += Math.sin(t * .4 + p.b) * 12 * dt; wrap(p, w, h); },
    draw: (c, p) => {
      const f = Math.cos(p.a);
      c.save();
      c.translate(p.x, p.y);
      c.rotate(p.b + p.a * .3);
      c.globalAlpha = .85;
      if (p.curl) {
        c.strokeStyle = p.c[f > 0 ? 0 : 1];
        c.lineWidth = 1.8;
        c.beginPath();
        for (let i = 0; i <= 14; i++) c[i ? 'lineTo' : 'moveTo'](i * p.s * .28 - p.s * 2, Math.sin(i * .95 + p.a) * p.s * .42);
        c.stroke();
      } else {
        c.scale(1, Math.max(.12, Math.abs(f)));
        c.fillStyle = p.c[f > 0 ? 0 : 1];
        c.fillRect(-p.s / 2, -p.s * .8, p.s, p.s * 1.6);
        if (f > .8) { c.globalAlpha = (f - .8) * 4; c.fillStyle = '#fff'; c.fillRect(-p.s / 2, -p.s * .8, p.s * .5, p.s * 1.6); }
      }
      c.restore();
    },
  });

  // ---------- Midnight over the city: the last balloon flies off and the new one comes up ----------
  scene('#work', (s) => {
    const u = s.u;
    const fire = still ? null : sky(s.el, 'ny-sky');
    // the countdown, or a hello once it is over
    const line = s.add('ny-count');
    const cell = {};
    const fill = () => {
      const left = Math.max(0, Math.floor((midnight - Date.now()) / 1000));
      if (!left) { line.classList.add('ny-now'); line.textContent = `Hello, ${year}`; return false; }
      if (!line.firstChild) {
        ['days', 'hours', 'minutes', 'seconds'].forEach((n) => { const e = add(line, 'ny-cell'); cell[n] = add(e, '', '', 'b'); add(e, '', '', 'small').textContent = n; });
        add(line, 'ny-to').textContent = `to ${year}`;
      }
      const v = { days: Math.floor(left / 86400), hours: Math.floor(left / 3600) % 24, minutes: Math.floor(left / 60) % 60, seconds: left % 60 };
      Object.entries(v).forEach(([n, x]) => {
        const text = String(x).padStart(2, '0');
        if (cell[n].textContent === text) return;
        cell[n].textContent = text;
        if (!still) cell[n].animate([{ transform: 'rotateX(80deg)', opacity: .3 }, { transform: 'none', opacity: 1 }], { duration: 420 / EASY, easing: 'cubic-bezier(.2,1.2,.4,1)' });
      });
      return true;
    };
    fill();

    const H = 148;                                                  // how tall a balloon is, in units
    const sizes = digits.map((d) => (H * k.art[`b${d}`].w) / k.art[`b${d}`].h);
    const all = sizes.reduce((a, b) => a + b, 0) - 18 * 3;
    let x = -all / 2;
    const balloon = (d, i, at) => {
      const e = s.add('ny-balloon', `left:calc(50% + var(--u)*${at.toFixed(1)});--w:${sizes[i].toFixed(1)}`);
      pic(e, `b${d}`, { w: (H * k.art[`b${d}`].w) / k.art[`b${d}`].h });
      add(e, 'ny-string');
      e.style.setProperty('--late', `${-i * 1.7}s`);
      return e;
    };
    const places = sizes.map((w) => { const at = x; x += w - 18; return at; });
    const flock = digits.map((d, i) => balloon(d, i, places[i]));
    const last = flock[3];

    const city = s.add('ny-city');
    duo(city, 'city');
    // the tower clock shows the reader's own time
    const face = add(city, 'ny-clock');
    const hands = [add(face, 'h'), add(face, 'm')];
    const clock = () => { const d = new Date(); const m = d.getMinutes() + d.getSeconds() / 60; hands[1].style.rotate = `${m * 6}deg`; hands[0].style.rotate = `${((d.getHours() % 12) + m / 60) * 30}deg`; };
    clock();
    if (still) return null;
    setInterval(() => { if (s.live) { fill(); clock(); } }, 1000);
    s.each((dt) => fire.draw(dt / EASY));

    const old = balloon(before[3], 3, places[3]);
    s.el.insertBefore(old, city);
    last.style.visibility = 'hidden';
    const volley = async (n) => {
      for (let i = 0; i < n; i++) {
        const side = i % 2 ? rnd(.68, .93) : rnd(.07, .32);
        const y = rnd(.24, .46);
        fire.launch(s.w * (s.phone ? (i % 2 ? rnd(.8, .95) : rnd(.05, .2)) : side), s.h * y, { r: rnd(74, 128) * (s.phone ? .55 : 1), shape: i === 3 ? 'play' : i % 5 === 4 ? 'ring' : 'ball', long: i % 4 === 1 ? 1.35 : 1 });
        await s.wait(rnd(800, 1500) * EASY);
      }
    };
    return async () => {
      await s.wait(2600);
      // the old number slips its string and drifts away
      old.classList.add('ny-free');
      const a = old.getBoundingClientRect();
      const b = line.getBoundingClientRect();
      const x = Math.max(30 * u, b.right - a.left + 16);             // the wind takes it past the countdown, never over it
      const lost = a.right + x > s.el.getBoundingClientRect().right; // no room beside the words: it is gone before it gets there
      const y = lost ? -Math.max(0, a.top - b.bottom - 12) : -430 * u;
      const free = Math.max(0, a.top - b.bottom - 8);
      s.run(old, lost
        ? [{ transform: 'none', opacity: 1 }, { transform: `translate(${14 * u}px, ${y * .6}px) rotate(7deg)`, opacity: 1, offset: .5 }, { transform: `translate(${30 * u}px, ${y}px) rotate(-4deg)`, opacity: 0 }]
        : [{ transform: 'none' }, { transform: `translate(${x * .3}px, ${-free * .45}px) rotate(9deg)`, offset: .25 }, { transform: `translate(${x}px, ${-free}px) rotate(14deg)`, offset: .6 }, { transform: `translate(${x + 90 * u}px, ${y}px) rotate(4deg)` }], { ms: lost ? 3600 : 7600, ease: 'cubic-bezier(.45,.05,.75,.7)' }).then(() => old.remove());
      await s.wait(2600);
      last.style.visibility = '';
      await s.run(last, [{ transform: `translateY(${330 * u}px) rotate(-7deg)` }, { transform: `translateY(${-16 * u}px) rotate(3deg)`, offset: .72 }, { transform: `translateY(${5 * u}px) rotate(-1deg)`, offset: .88 }, { transform: 'none' }], { ms: 5600, ease: 'cubic-bezier(.25,.5,.4,1)' });
      for (;;) {
        await volley(9);
        await s.wait(9000);
        await Promise.all(flock.map((b, i) => s.run(b, [{ transform: 'none' }, { transform: `translateY(${-20 * u}px) rotate(${i % 2 ? 3 : -3}deg)`, offset: .4 }, { transform: `translateY(${4 * u}px)`, offset: .75 }, { transform: 'none' }], { ms: 3200, delay: i * 420, ease: 'ease-in-out' })));
      }
    };
  });

  // ---------- Champagne: a penguin sits on the cork ----------
  scene('#formats', (s) => {
    const u = s.u;
    const G = 44;
    const cx = s.w * (s.phone ? .38 : .46);
    const BW = 90;                                                   // the bottle, in units
    const BH = (BW * k.art.bottle.h) / k.art.bottle.w;
    const FW = 58;
    const FH = (FW * k.art.flute.h) / k.art.flute.w;
    const put = (x, up = 0) => `left:${x}px;bottom:calc(var(--u)*${G + up})`;
    s.add('ny-table');
    const pals = (s.phone ? [-118] : [-372, -262, -164]).map((x, i) => {
      const p = s.pic(i % 2 ? 'pal-b' : 'pal-a', { w: s.phone ? 84 : 92, fps: 7, phase: i * .37 });
      p.style.cssText += put(cx + x * u, -6 - i * 5);
      return p;
    });
    const n = s.phone ? 3 : 6;
    const glasses = Array.from({ length: n }, (_, i) => {
      const x = cx + ((s.phone ? 74 : 116) + i * (s.phone ? 58 : 74)) * u;
      const g = s.add('ny-glass', `${put(x, -8 - (i % 2) * 9)};width:calc(var(--u)*${FW});height:calc(var(--u)*${FH.toFixed(1)})`);
      pic(g, 'flute', { w: FW });
      const f = pic(g, 'flute-full', { w: FW });
      f.style.clipPath = `inset(${still ? 0 : 88}% 0 0 0)`;
      return { g, f, x: x + (FW / 2) * u, y: s.h - (G - 8 - (i % 2) * 9 + FH * .9) * u };
    });
    const bot = s.add('ny-bottle', `${put(cx - (BW / 2) * u, -8)};width:calc(var(--u)*${BW});height:calc(var(--u)*${BH.toFixed(1)})`);
    pic(bot, 'bottle', { w: BW });
    const RW = 84;
    const ride = pic(bot, 'ride', { w: RW, fps: 5, css: `position:absolute;left:calc(50% - var(--u)*${RW / 2 + 2});bottom:calc(100% - var(--u)*20)` });
    bot.prepend(ride);                                               // the cork goes into the neck, behind its rim
    if (still) return null;
    const foam = s.add('ny-sky', '', 'canvas');
    let c = canvas(foam, s.w, s.h, 1.5);
    const bub = dot(24, [[0, '#fffdf4'], [.4, '#fff0c4'], [.72, '#eebb52'], [.88, 'rgba(206,146,36,.9)'], [1, 'rgba(206,146,36,0)']]);
    const drops = [];
    const mouth = { x: cx, y: s.h - (G - 8 + BH) * u };
    const g = 300 * u;
    const streams = [];
    s.each((dt) => {
      if (!drops.length && !streams.length && !foam.dirty) return;
      c.clearRect(0, 0, s.w, s.h);
      foam.dirty = drops.length + streams.length > 0;
      c.lineCap = 'round';
      for (let i = streams.length - 1; i >= 0; i--) {                // the arc of wine: what left the mouth between then and now
        const a = streams[i];
        a.t += dt;
        const from = Math.max(0, a.t - a.stop);
        const to = Math.min(a.life, a.t);
        if (from >= a.life) { streams.splice(i, 1); continue; }
        [[8, '#d99a26', .5], [5.4, '#f7c95c', .95], [1.8, '#fff6d6', .9]].forEach(([w, col, al]) => {
          c.strokeStyle = col;
          c.globalAlpha = al;
          c.lineWidth = w * u;
          c.beginPath();
          for (let j = 0; j <= 30; j++) {
            const q = from + ((to - from) * j) / 30;
            c[j ? 'lineTo' : 'moveTo'](mouth.x + a.vx * q + Math.sin(q * 17 - a.t * 9) * 1.3 * u, mouth.y + a.vy * q + .5 * g * q * q);
          }
          c.stroke();
        });
      }
      for (let i = drops.length - 1; i >= 0; i--) {
        const d = drops[i];
        d.t += dt;
        const q = d.t / d.life;
        if (q >= 1) { drops.splice(i, 1); continue; }
        const x = d.x + d.vx * d.t;
        const y = d.y + d.vy * d.t + .5 * d.g * d.t * d.t;
        const r = d.r * (d.soft ? 1 - q * .6 : 1);
        c.globalAlpha = d.soft ? 1 - q * q : 1;
        c.drawImage(bub, x - r, y - r, r * 2, r * 2);
      }
      c.globalAlpha = 1;
    });
    const jet = (to) => {                                            // one drop on its way into a glass
      const life = rnd(1.32, 1.42);
      drops.push({ x: mouth.x + rnd(-2, 2) * u, y: mouth.y, vx: (to.x - mouth.x + rnd(-5, 5) * u) / life, vy: (to.y - mouth.y - .5 * g * life * life) / life, g, t: 0, life, r: rnd(2.2, 4.6) * u });
    };
    const spray = () => { const a = rnd(-2.2, -.95); const v = rnd(70, 190) * u; drops.push({ x: mouth.x + rnd(-6, 6) * u, y: mouth.y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, g: g * .8, t: 0, life: rnd(.8, 1.7), r: rnd(3.5, 10) * u, soft: true }); };
    const shakes = 2 * Math.round(Math.min(20, 48 / TEMPO));        // a screen can't show more than that in the time there is
    return async () => {
      for (;;) {
        await s.wait(3600);
        // the pressure builds
        await s.run(bot, Array.from({ length: shakes + 1 }, (_, i) => { const a = (i / shakes) ** 1.5 * 2.6 * (i % 2 ? 1 : -1); return { transform: `rotate(${i === shakes ? 0 : a}deg) translateX(${i === shakes ? 0 : a * .5 * u}px)` }; }), { ms: 3400 });
        // pop
        for (let i = 0; i < 46; i++) spray();
        s.run(ride, [{ transform: 'none' }, { transform: `translateY(${-(mouth.y / u + 190) * u}px) rotate(26deg)` }], { ms: 1900, ease: 'cubic-bezier(.15,.6,.5,1)' });
        await s.wait(420);
        // one long arc after another, a glass at a time
        for (const gl of glasses) {
          const fillUp = s.run(gl.f, [{ clipPath: 'inset(88% 0 0 0)' }, { clipPath: 'inset(0% 0 0 0)' }], { ms: 2900, delay: 1250, ease: 'cubic-bezier(.3,.2,.5,1)' });
          const life = 1.37;
          streams.push({ t: 0, stop: 2.5, life, vx: (gl.x - mouth.x) / life, vy: (gl.y - mouth.y - .5 * g * life * life) / life });
          for (let i = 0; i < 20; i++) { jet(gl); jet(gl); spray(); await s.wait(124); }
          if (gl === glasses[n - 1]) await fillUp;
        }
        // cheers
        const mid = Math.floor(n / 2);
        const tip = (gl, d) => s.run(gl.g, [{ transform: 'none' }, { transform: `translate(${d * 5 * u}px, ${-13 * u}px) rotate(${d * 7}deg)`, offset: .4 }, { transform: `translate(${d * 3 * u}px, ${-13 * u}px) rotate(${d * 5}deg)`, offset: .55 }, { transform: 'none' }], { ms: 2600, ease: 'ease-in-out' });
        tip(glasses[mid], -1);
        tip(glasses[mid - 1], 1);
        s.wait(1040).then(() => { const t = s.add('ny-ting', `left:${(glasses[mid].x + glasses[mid - 1].x) / 2}px;top:${glasses[mid].y - 2 * u}px`); s.run(t, [{ transform: 'scale(0) rotate(0)', opacity: 1 }, { transform: 'scale(1) rotate(40deg)', opacity: 1, offset: .35 }, { transform: 'scale(1.3) rotate(70deg)', opacity: 0 }], { ms: 1300, ease: 'ease-out' }).then(() => t.remove()); });
        // and he comes home by parachute
        const CW = 128;
        const CH = (CW * k.art.chute.h) / k.art.chute.w;
        const ch = s.pic('chute', { w: CW, fps: 6 });
        ch.style.cssText += `left:${cx - (CW / 2) * u}px;top:0`;
        const land = mouth.y - (CH - 6) * u;
        const f = Array.from({ length: 21 }, (_, i) => { const t = i / 20; const a = Math.sin(t * 12.566); return { transform: `translate(${a * 46 * (1 - t) * u}px, ${(-CH * u) + (land + CH * u) * t}px) rotate(${a * 5 * (1 - t)}deg)` }; });
        await s.run(ch, f, { ms: 11500, ease: 'cubic-bezier(.3,.4,.6,1)' });
        await s.wait(500);
        s.run(ride, [{ transform: 'none', opacity: 0 }, { transform: 'none', opacity: 1 }], { ms: 700 });
        await s.run(ch, [{ transform: `translateY(${land}px)`, opacity: 1 }, { transform: `translateY(${land}px)`, opacity: 0 }], { ms: 900, delay: 250 });
        ch.remove();
        // drink up
        await Promise.all(glasses.map((gl, i) => s.run(gl.f, [{ clipPath: 'inset(0% 0 0 0)' }, { clipPath: 'inset(88% 0 0 0)' }], { ms: 4200, delay: i * 500, ease: 'ease-in-out' })));
      }
    };
  });

  // ---------- The dance floor ----------
  scene('#contact', (s) => {
    const u = s.u;
    const floor = s.add('ny-floor');
    const cols = s.phone ? 9 : 18;
    // all the tiles, dim; then five sheets of the same tiles, each with a few of them lit, that fade in and out by turns
    const sheets = Array.from({ length: 6 }, (_, n) => add(floor, n ? 'on' : '', `--cols:${cols};--late:${-n * 2.7}s;--for:${5 + n * 1.3}s`));
    for (let i = 0; i < cols * 4; i++) {
      const css = `grid-area:${Math.floor(i / cols) + 1}/${(i % cols) + 1};--c:${['#f2b84a', '#e06a8a', '#5d7be0', '#fff2cf'][(i * 7 + (i >> 2)) % 4]}`;
      add(sheets[0], '', css, 'i');
      add(sheets[1 + ((i * 37) % 60) % 5], '', css, 'i');
    }
    const beams = add(s.el, 'ny-sky', '', 'canvas');
    const c = canvas(beams, s.w, s.h, 1);
    const B = s.phone ? 150 : 138;
    const ball = s.add('ny-ball', `left:calc(50% - var(--u)*${B / 2});top:calc(var(--u)*18);width:calc(var(--u)*${B})`);
    pic(ball, 'mirror', { w: B, fps: 7 });
    const stamp = ['#ffd98a', '#ff9db5', '#9db9ff', '#ffffff'].map((x) => dot(64, [[0, x], [.55, x], [1, 'rgba(255,255,255,0)']]));
    const spots = Array.from({ length: s.phone ? 26 : 54 }, (_, i) => ({ a: i * 2.399, v: ((i * 61) % 54) / 54, c: stamp[i % 4], r: 10 + ((i * 17) % 9) }));
    const light = (dt, t) => {
      c.clearRect(0, 0, s.w, s.h);
      const cx = s.w / 2;
      const cy = 95 * u;
      const dark = isDark();
      for (const p of spots) {                                       // each mirror throws one spot, and they all go round with the ball
        const a = p.a + t * .16;
        const z = Math.cos(a);
        if (z < .06) continue;
        const x = cx + Math.tan(Math.asin(Math.sin(a) * .93)) * s.w * .24;
        const y = 14 * u + p.v * (s.h - 40 * u);
        if (Math.hypot(x - cx, y - cy) < 82 * u) continue;
        const far = 1 + Math.abs(x - cx) / s.w;
        c.globalAlpha = (dark ? .42 : .6) * Math.min(1, z * 2.2);
        c.save();
        c.translate(x, y);
        c.rotate(Math.atan2(y - cy, x - cx));
        c.drawImage(p.c, -p.r * far * 1.5 * u, -p.r * .7 * u, p.r * far * 3 * u, p.r * 1.4 * u);
        c.restore();
      }
      c.globalAlpha = 1;
    };
    const n = s.phone ? 4 : 7;
    const GAP = 70;
    const conga = s.add('ny-conga', `width:calc(var(--u)*${n * GAP})`);
    for (let i = 0; i < n; i++) pic(conga, i % 2 ? 'pal-b' : 'pal-a', { w: 74, fps: 8, phase: i * .16, css: `position:absolute;left:calc(var(--u)*${i * GAP});bottom:0` });
    if (still) { light(0, 1); conga.style.left = `calc(50% - var(--u)*${(n * GAP) / 2})`; return null; }
    s.each(light);
    const L = n * GAP * u;
    conga.style.transform = `translateX(${-L - 40}px)`;
    return async () => {
      await s.run(ball, [{ transform: `translateY(${-240 * u}px)` }, { transform: `translateY(${8 * u}px)`, offset: .8 }, { transform: 'none' }], { ms: 5200, ease: 'cubic-bezier(.3,.3,.4,1)' });
      for (;;) {
        const mid = (s.w - L) / 2;
        const speed = s.phone ? 40 : 66;
        await s.run(conga, [{ transform: `translateX(${-L - 40}px)` }, { transform: `translateX(${mid}px)` }], { ms: ((mid + L + 40) / speed) * 1000 });
        await s.wait(9000);
        await s.run(conga, [{ transform: `translateX(${mid}px)` }, { transform: `translateX(${s.w + 40}px)` }], { ms: ((s.w + 40 - mid) / speed) * 1000 });
        await s.wait(3500);
      }
    };
  });
}
