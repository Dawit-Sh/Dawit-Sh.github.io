// dawitsh.dev: a video editor and creative strategist's portfolio (redesign of 2026-12-16).

// ---------- Theme: light by default, the visitor's choice is remembered ----------
// (stored as 'site-theme': choices saved under the old key, from when dark was the default, start over on light)
const root = document.documentElement;
const themeBtn = document.getElementById('theme-toggle');

function paintThemeButton() {
  const dark = root.dataset.theme !== 'light';
  themeBtn.querySelector('.theme-label').textContent = dark ? 'Light' : 'Dark';
  themeBtn.setAttribute('aria-label', dark ? 'Switch to the light theme' : 'Switch to the dark theme');
  document.querySelector('meta[name="theme-color"]')?.setAttribute('content', getComputedStyle(root).getPropertyValue('--bg').trim() || (dark ? '#0f1012' : '#f7f7f8'));
}

function setTheme(next) {
  root.dataset.theme = next;
  try { localStorage.setItem('site-theme', next); } catch { /* fine: it just won't be remembered */ }
  paintThemeButton();
}

themeBtn?.addEventListener('click', () => {
  const next = root.dataset.theme === 'light' ? 'dark' : 'light';
  const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (still) {
    setTheme(next);
  } else if (document.startViewTransition) {
    document.startViewTransition(() => setTheme(next));
  } else {
    root.classList.add('theming');
    setTheme(next);
    setTimeout(() => root.classList.remove('theming'), 600);
  }
});
if (themeBtn) paintThemeButton();

// ---------- Behind the first screen a holiday's light follows the mouse ----------
const hero = document.querySelector('.hero');
const heroBg = hero?.querySelector('.hero-bg');
if (heroBg && window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
  let frame = 0;
  let mx = 0;
  let my = 0;
  hero.addEventListener('pointermove', (e) => {
    const r = heroBg.getBoundingClientRect();
    mx = e.clientX - r.left;
    my = e.clientY - r.top;
    if (frame) return;
    frame = requestAnimationFrame(() => {
      frame = 0;
      heroBg.style.setProperty('--mx', `${mx}px`);
      heroBg.style.setProperty('--my', `${my}px`);
      hero.classList.add('lit');
    });
  });
  hero.addEventListener('pointerleave', () => {
    cancelAnimationFrame(frame);
    frame = 0;
    hero.classList.remove('lit');
  });
}

// ---------- The top bar marks the section you're reading ----------
const navLinks = [...document.querySelectorAll('.nav a')];
const navTargets = navLinks.map((a) => document.querySelector(a.getAttribute('href'))).filter(Boolean);
if ('IntersectionObserver' in window && navTargets.length) {
  const seen = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      if (!e.isIntersecting) return;
      navLinks.forEach((a) => a.classList.toggle('on', a.getAttribute('href') === `#${e.target.id}`));
    });
  }, { rootMargin: '-45% 0px -50% 0px' });
  navTargets.forEach((s) => seen.observe(s));
}

// ---------- One video plays at a time ----------
// (the silent loop on the intro's cover, data-ambient, neither counts nor gets paused)
document.querySelectorAll('video:not([data-ambient])').forEach((v) => {
  v.addEventListener('play', () => {
    document.querySelectorAll('video:not([data-ambient])').forEach((o) => { if (o !== v) o.pause(); });
  });
});

// ---------- The glow around a player: the film drawn 48 pixels wide on the canvas behind it and blurred by the CSS ----------
// It comes on once the film is really playing and goes when the cover is back. Each picture goes lightly over the last, so the colours glide.
function ambience(wrap, film) {
  const canvas = wrap.querySelector('.glow');
  const paint = canvas.getContext('2d');
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let tick = 0;
  let last = 0;
  let near = false;  // nothing is drawn while the player is off screen
  const put = (alpha) => {
    if (film.readyState < 2) return;
    paint.globalAlpha = alpha;
    paint.drawImage(film, 0, 0, canvas.width, canvas.height);
  };
  const draw = (t) => {
    if (t - last > 45) { last = t; put(0.18); }
    tick = near && !film.paused ? requestAnimationFrame(draw) : 0;
  };
  const run = () => { if (!calm && near && !tick && !film.paused) tick = requestAnimationFrame(draw); };
  film.addEventListener('playing', () => {
    if (!wrap.classList.contains('lit')) { put(1); wrap.classList.add('lit'); }
    run();
  });
  film.addEventListener('seeked', () => { if (film.paused) put(1); });
  film.addEventListener('error', () => wrap.classList.remove('lit'));
  new IntersectionObserver(([e]) => { near = e.isIntersecting; run(); }, { rootMargin: '80px' }).observe(wrap);
}

// ---------- The intro's cover: a thumbnail with a silent loop of me; press it and the intro plays with sound ----------
// Without JavaScript the cover stays hidden and the plain player shows.
const introVid = document.getElementById('intro-vid');
if (introVid) {
  const film = introVid.querySelector(':scope > video');
  const cover = introVid.querySelector('.intro-cover');
  const loop = cover.querySelector('video');
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  cover.hidden = false;
  ambience(introVid, film);
  if (!calm && 'IntersectionObserver' in window) {
    new IntersectionObserver(([e]) => {
      if (e.isIntersecting && !cover.hidden) loop.play().catch(() => { /* the poster stays */ });
      else loop.pause();
    }, { threshold: 0.25 }).observe(cover);
  }
  cover.addEventListener('click', () => {
    cover.classList.add('gone');
    loop.pause();
    film.play().catch(() => { /* fine: the controls are there */ });
    setTimeout(() => { cover.hidden = true; film.focus({ preventScroll: true }); }, 350);
  });
  film.addEventListener('ended', () => {   // back to the cover when it's over
    introVid.classList.remove('lit');
    film.currentTime = 0;
    cover.hidden = false;
    requestAnimationFrame(() => cover.classList.remove('gone'));
    if (!calm) loop.play().catch(() => {});
  });
}

// ---------- The film first: a silent preview on the page; a press starts the film from the beginning, with sound ----------
// On a computer it grows into the middle of the screen with its looks beside it. On a phone it plays where it is;
// full screen is the visitor's own choice. Without JavaScript the plain player shows.
const first = document.getElementById('first');
if (first) {
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const wide = matchMedia('(min-width: 861px)');
  const box = first.querySelector('.fr');
  const cover = first.querySelector('.fr-cover');
  const pre = first.querySelector('.fr-pre');
  const full = first.querySelector('.fr-full');
  const hold = first.querySelector('.fr-hold');
  const stage = document.getElementById('stage');
  const big = stage.querySelector('video');
  const bigBox = stage.querySelector('.stage-box');
  const fin = stage.querySelector('.fin');
  const looks = [...stage.querySelectorAll('.lk')];

  // The end of the headline says what the film is showing: "so let's make a podcast clip."
  const SAY = {
    woman: ['the next', 'one.'], doctor: ['an expert', 'one.'], man: ['a little', 'drama.'], clay: ['a clay', 'one.'],
    podcast: ['a podcast', 'clip.'], stick: ['a stick', 'figure one.'], baker: ['a cartoon', 'one.'], boy: ['a video', 'game one.'],
    street: ['a street', 'interview.'], green: ['a green', 'screen one.'], girl: ['a paper', 'one.'],
  };
  const words = [...hero.querySelectorAll('h1 em')];
  let said = 'woman';
  function mark(look) {
    looks.forEach((b) => b.classList.toggle('on', b.dataset.look === look));
    const now = SAY[look] ? look : 'woman';
    if (now === said) return;
    said = now;
    words.forEach((e, i) => {
      e.textContent = SAY[now][i];
      if (!calm) e.animate([{ transform: 'translateY(.14em)', opacity: .2 }, { transform: 'none', opacity: 1 }], { duration: 170, easing: 'ease-out' });
    });
  }

  // The preview: the hook, then 20 frames of every look. It loads after the page is ready, runs while it's on screen and can be paused
  const EACH = 20 / 24;
  const ORDER = ['doctor', 'man', 'clay', 'podcast', 'stick', 'baker', 'boy', 'street', 'green', 'girl'];
  let held = calm;
  let seen = false;
  let busy = false;   // the film itself is playing
  function run() {
    if (seen && !held && !busy) pre.play().then(() => box.classList.add('moving')).catch(() => { /* the cover stays */ });
    else pre.pause();
    hold.classList.toggle('off', held);
    hold.setAttribute('aria-label', held ? 'Play the preview' : 'Pause the preview');
  }
  const start = () => new IntersectionObserver(([e]) => { seen = e.isIntersecting; run(); }, { threshold: .2 }).observe(box);
  if (document.readyState === 'complete') start(); else addEventListener('load', start);
  hold.addEventListener('click', () => { held = !held; run(); });
  const at = (t) => {
    if (busy) return;
    const n = Math.floor((t - ((pre.duration || 235 / 24) - ORDER.length * EACH)) / EACH + .02);
    mark(n < 0 ? 'woman' : ORDER[Math.min(ORDER.length - 1, n)]);
  };
  if (pre.requestVideoFrameCallback) {   // on the very frame of each cut
    const each = (_, frame) => { at(frame.mediaTime); pre.requestVideoFrameCallback(each); };
    pre.requestVideoFrameCallback(each);
  } else pre.addEventListener('timeupdate', () => at(pre.currentTime));

  // The preview's colours on the wall behind it, drawn 18 pixels wide and blurred by the CSS
  const wall = hero.querySelector('.wash');
  const paint = wall.getContext('2d');
  const put = (alpha, from) => { paint.globalAlpha = alpha; paint.drawImage(from, 0, 0, wall.width, wall.height); };
  if (cover.complete) put(1, cover); else cover.addEventListener('load', () => put(1, cover));
  let last = 0;
  const wash = (t) => {
    if (pre.paused) return;
    if (t - last > 60) { last = t; if (wide.matches) put(.12, pre); }
    requestAnimationFrame(wash);
  };
  if (!calm) pre.addEventListener('playing', () => requestAnimationFrame(wash));

  // The first screen is dark on a computer, and the top bar is dark for as long as the film is under it
  const bar = document.querySelector('.top');
  const strip = hero.querySelector('.strip-wrap');
  const dark = (el, on) => { if (on) el.dataset.theme = 'dark'; else delete el.dataset.theme; };
  const under = () => dark(bar, (wide.matches ? strip.getBoundingClientRect().top + 100 : first.getBoundingClientRect().bottom) > 60);
  const head = hero.querySelector('h1');
  const shape = () => { dark(hero, wide.matches); dark(head, wide.matches || !busy); under(); };
  wide.addEventListener('change', shape);
  addEventListener('scroll', under, { passive: true });
  addEventListener('resize', under);
  shape();

  // Where the film is, among its looks. The woman comes back for the ending
  const times = [...looks.map((b) => [+b.dataset.t, b.dataset.look]), [107.3, 'woman']].reverse();
  [big, full].forEach((film) => film.addEventListener('timeupdate', () => mark(times.find(([t]) => film.currentTime >= t - .3)?.[1])));

  const glow = stage.querySelector('.glow');
  const light = glow.getContext('2d');
  let tick = 0;
  function shine() {
    if (big.readyState > 1) { light.globalAlpha = .2; light.drawImage(big, 0, 0, glow.width, glow.height); }
    tick = stage.open ? setTimeout(shine, 60) : 0;
  }

  first.querySelector('.fr-go').addEventListener('click', () => {
    busy = true;
    run();
    if (!wide.matches) {
      first.classList.add('playing');
      shape();                            // the words go under the film, on the page's own colours
      full.hidden = false;
      full.currentTime = 0;
      full.play().catch(() => { /* fine: the controls are there */ });
      scrollBy({ top: first.getBoundingClientRect().top - 66, behavior: calm ? 'auto' : 'smooth' });
      return;
    }
    const a = box.getBoundingClientRect();
    fin.hidden = true;
    stage.showModal();
    root.style.overflow = 'hidden';
    big.currentTime = 0;
    big.play().catch(() => { /* fine: the controls are there */ });
    if (calm) return;
    if (!tick) shine();
    const b = bigBox.getBoundingClientRect();
    bigBox.animate([{ transformOrigin: '0 0', transform: `translate(${a.left - b.left}px, ${a.top - b.top}px) scale(${a.width / b.width}, ${a.height / b.height})` }, { transformOrigin: '0 0', transform: 'none' }],
      { duration: 620, easing: 'cubic-bezier(.3, .1, .1, 1)' });
  });
  const back = () => { busy = false; shape(); mark(); run(); };
  const shut = () => { if (stage.open) stage.close(); };
  stage.addEventListener('close', () => { big.pause(); root.style.overflow = ''; back(); });
  stage.addEventListener('click', (e) => { if (e.target === stage || e.target.classList.contains('stage-in')) shut(); });
  stage.querySelector('.stage-x').addEventListener('click', shut);
  stage.querySelectorAll('a[href="#contact"]').forEach((a) => a.addEventListener('click', shut));
  stage.querySelector('.fin-again').addEventListener('click', () => { big.currentTime = 0; big.play(); });
  looks.forEach((b) => b.addEventListener('click', () => { big.currentTime = +b.dataset.t; big.play(); }));
  big.addEventListener('ended', () => { fin.hidden = false; });
  big.addEventListener('play', () => { fin.hidden = true; });
  full.addEventListener('ended', () => { first.classList.remove('playing'); full.hidden = true; back(); });
}

// ---------- Addis Ababa time ----------
const nowTime = document.getElementById('now-time');
function addisClock() {
  nowTime.textContent = new Intl.DateTimeFormat('en-US', {
    timeZone: 'Africa/Addis_Ababa', hour: 'numeric', minute: '2-digit',
  }).format(new Date());
}
if (nowTime) {
  addisClock();
  setInterval(addisClock, 15 * 1000);
}

const yearEl = document.getElementById('year');
if (yearEl) yearEl.textContent = new Date().getFullYear();

// ---------- The brief form: posts to the Cloudflare Worker, which emails it to me ----------
const form = document.getElementById('brief');
if (form) {
  const msg = form.querySelector('.msg');
  const button = form.querySelector('button[type="submit"]');
  const startedAt = form.querySelector('input[name="t"]');
  startedAt.value = String(Date.now());

  const say = (text, kind, html) => {
    msg.className = `msg ${kind || ''}`.trim();
    if (html) msg.innerHTML = html; else msg.textContent = text;
  };

  // If the form can't be reached, the brief still gets to me by email.
  const fallback = () => {
    const d = new FormData(form);
    const labels = { name: 'Name', email: 'Email', company: 'Brand', website: 'Website or ad', need: 'What I need', volume: 'Ads a month', message: 'About the ad' };
    const body = Object.entries(labels)
      .map(([k, label]) => (d.get(k) ? `${label}: ${d.get(k)}` : ''))
      .filter(Boolean)
      .join('\n');
    const href = `mailto:hello@dawitsh.dev?subject=${encodeURIComponent('Brief from dawitsh.dev')}&body=${encodeURIComponent(body)}`;
    say('', 'err', `The form couldn't send just now. <a href="${href}">Email it to me instead</a>, it's all filled in.`);
  };

  // A plain form post (no JavaScript) comes back with ?brief=sent or ?brief=error.
  const back = new URLSearchParams(location.search).get('brief');
  if (back === 'sent') say("Thanks, your brief is in. I'll reply by email.", 'ok');
  if (back === 'error') say("That didn't go through. Please check the fields and try again.", 'err');

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (!form.reportValidity()) return;
    button.disabled = true;
    say('Sending…');
    try {
      const res = await fetch(form.action, {
        method: 'POST',
        body: new FormData(form),
        headers: { Accept: 'application/json' },
        signal: AbortSignal.timeout ? AbortSignal.timeout(15000) : undefined,
      });
      const out = await res.json().catch(() => ({}));
      if (res.ok && out.ok) {
        form.reset();
        startedAt.value = String(Date.now());
        say(out.message || "Thanks, your brief is in. I'll reply by email.", 'ok');
      } else if (res.status === 422 || res.status === 403) {
        say(out.message || 'Please check the fields and try again.', 'err');
      } else {
        fallback();
      }
    } catch {
      fallback();
    } finally {
      button.disabled = false;
    }
  });
}

// ---------- Results: each ad in the list opens in a player ----------
// Without JavaScript (or without <dialog>), the link just opens the video file.
const player = document.getElementById('player');
if (player && typeof player.showModal === 'function') {
  const video = player.querySelector('video');
  const cap = player.querySelector('.player-cap');
  document.querySelectorAll('.rk-row').forEach((link) => {
    link.addEventListener('click', (e) => {
      e.preventDefault();
      document.querySelectorAll('video').forEach((v) => v !== video && v.pause());
      // the file comes from Cloudflare (media.dawitsh.dev); if that fails, the copy on GitHub plays
      const fallback = link.dataset.fallback;
      video.onerror = fallback ? () => { video.onerror = null; video.src = fallback; video.play().catch(() => {}); } : null;
      video.src = link.getAttribute('href');
      video.poster = link.dataset.poster || '';
      cap.textContent = link.dataset.cap || '';
      player.showModal();
      video.play().catch(() => { /* fine: they can press play */ });
    });
  });
  player.querySelector('.player-x').addEventListener('click', () => player.close());
  player.addEventListener('click', (e) => { if (e.target === player) player.close(); });
  player.addEventListener('close', () => {
    video.onerror = null;
    video.pause();
    video.removeAttribute('src');
    video.load();
  });
}

// ---------- Results: when the list scrolls into view, each bar plays its test, then scales ----------
// The red tip fills first while the figure counts up to the test spend, then the bar grows
// to full length while it counts on to the spend after scale. Without JavaScript, or with
// reduced motion, the chart just shows its final state.
const ranks = document.querySelector('.ranks');
if (ranks && 'IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const money = (s) => {
    const m = /\$([\d.,]+)\s*([KM]?)/.exec(s || '');
    return m ? parseFloat(m[1].replace(/,/g, '')) * ({ K: 1e3, M: 1e6 }[m[2]] || 1) : 0;
  };
  const fmt = (v) => (v >= 1e6 ? `$${(v / 1e6).toFixed(2)}M`
    : v >= 1e5 ? `$${Math.round(v / 1e3)}K`
    : v >= 1e3 ? `$${(v / 1e3).toFixed(1)}K` : `$${Math.round(v)}`);
  const ease = (t) => (t < 0.5 ? 4 * t ** 3 : 1 - (-2 * t + 2) ** 3 / 2);
  const rows = [...ranks.querySelectorAll('.rk-row')].map((row) => {
    const track = row.querySelector('.rk-bar');
    const num = row.querySelector('.rk-num b');
    return {
      track, num, end: num ? num.textContent : '',
      to: money(num && num.textContent), from: money(row.querySelector('.rk-num span')?.textContent),
      tip: (parseFloat(track && track.style.getPropertyValue('--t')) || 0) / 100,
    };
  }).filter((r) => r.track && r.to);
  const paint = (r, p, v) => { r.track.style.setProperty('--p', p.toFixed(4)); r.num.textContent = fmt(v); };
  rows.forEach((r) => paint(r, 0, 0));

  const TEST = 450, HOLD = 150, SCALE = 1500, STAGGER = 220;
  const play = () => {
    const t0 = performance.now();
    const frame = (now) => {
      let busy = false;
      rows.forEach((r, i) => {
        const t = now - t0 - i * STAGGER;
        const w = r.track.firstElementChild?.offsetWidth || 1;
        const tip = Math.min(1, Math.max(r.tip, 2 / w)); // the red tip is never under 2px, as in the CSS
        if (t <= 0) { busy = true; return; }
        if (t < TEST) { const k = ease(t / TEST); paint(r, tip * k, r.from * k); busy = true; return; }
        if (t < TEST + HOLD) { paint(r, tip, r.from); busy = true; return; }
        const k = Math.min(1, (t - TEST - HOLD) / SCALE);
        if (k < 1) { const e = ease(k); paint(r, tip + (1 - tip) * e, r.from + (r.to - r.from) * e); busy = true; return; }
        r.track.style.setProperty('--p', '1'); r.num.textContent = r.end;
      });
      if (busy) requestAnimationFrame(frame);
    };
    requestAnimationFrame(frame);
  };
  const watch = new IntersectionObserver(([e]) => {
    if (e.isIntersecting) { watch.disconnect(); play(); }
  }, { threshold: 0.4 });
  watch.observe(ranks);
}

// ---------- The film strip's numbers count up from zero the first time it scrolls into view ----------
// Each figure keeps its own format ($ and M, its decimals, the white +) and ends on its exact text.
// While counting, each is fixed at the width of its final text (measured once the web font is in,
// and again on resize) so the strip doesn't shift; a wider in-between value (0 is wider than 1 in
// this font) just runs into the gap for a moment. Without JavaScript, or with reduced motion, the
// numbers just show.
const strip = document.querySelector('.strip');
if (strip && 'IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const figs = [...strip.querySelectorAll('.strip-in b')].map((b) => {
    const node = [...b.childNodes].find((n) => n.nodeType === 3 && /\d/.test(n.textContent));
    const m = node && /^(\D*)(\d+(?:\.\d+)?)(.*)$/.exec(node.textContent);
    return m && {
      b, node, end: node.textContent, v: 0,
      pre: m[1], to: parseFloat(m[2]), dec: (m[2].split('.')[1] || '').length, post: m[3],
    };
  }).filter(Boolean);
  const show = (f, v) => { f.v = v; f.node.textContent = f.pre + v.toFixed(f.dec) + f.post; };
  let done = false;
  // put the final text back, read every width, then return to the current values (no paint in between)
  const hold = () => {
    if (done) return;
    figs.forEach((f) => { f.b.style.width = ''; f.node.textContent = f.end; });
    const w = figs.map((f) => getComputedStyle(f.b).width);
    figs.forEach((f, i) => { f.b.style.width = w[i]; show(f, f.v); });
  };
  figs.forEach((f) => show(f, 0));
  const DUR = 1500, STAGGER = 110;
  const io = new IntersectionObserver((entries) => {
    if (!entries[0].isIntersecting) return;
    io.disconnect();
    const t0 = performance.now();
    const step = (now) => {
      let running = false;
      figs.forEach((f, i) => {
        const p = Math.min(1, Math.max(0, (now - t0 - i * STAGGER) / DUR));
        if (p < 1) { running = true; show(f, f.to * (1 - (1 - p) ** 3)); } else { f.v = f.to; f.node.textContent = f.end; }
      });
      if (running) requestAnimationFrame(step);
      else { done = true; figs.forEach((f) => { f.b.style.width = ''; }); }
    };
    requestAnimationFrame(step);
  }, { threshold: 0.4 });
  (document.fonts ? document.fonts.ready : Promise.resolve()).then(() => {
    hold();
    addEventListener('resize', hold);
    io.observe(strip);
  });
}

// ---------- Holidays: index.html has picked the day and its colours already; this brings the scenes ----------
const { season, sv } = root.dataset;
if (season) import(`./seasons.js${sv}`).then((m) => m.default(season, sv)).catch(() => { /* no scenes, no harm: the colours are on */ });
