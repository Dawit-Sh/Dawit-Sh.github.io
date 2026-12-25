// dawitsh.dev: a video editor and creative strategist's portfolio (redesign of 2026-12-16).

// ---------- Theme: light by default, the visitor's choice is remembered ----------
// (stored as 'site-theme': choices saved under the old key, from when dark was the default, start over on light)
const root = document.documentElement;
const themeBtn = document.getElementById('theme-toggle');

function paintThemeButton() {
  const dark = root.dataset.theme !== 'light';
  themeBtn.querySelector('.theme-label').textContent = dark ? 'Light' : 'Dark';
  themeBtn.setAttribute('aria-label', dark ? 'Switch to the light theme' : 'Switch to the dark theme');
  document.querySelector('meta[name="theme-color"]')?.setAttribute('content', dark ? '#0f1012' : '#f7f7f8');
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

// ---------- Hero grid: the dots light up in red around the mouse ----------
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

// ---------- The film: press the cover and the words squeeze into the left corner while the player grows into their place ----------
// On a phone it plays where it is; full screen is the visitor's own choice. Without JavaScript the cover stays hidden and the plain player shows.
const wrap = document.getElementById('film');
if (wrap) {
  const sec = document.getElementById('formats');
  const film = wrap.querySelector('video');
  const cover = wrap.querySelector('.film-cover');
  const box = wrap.querySelector('.film-box');
  const glow = wrap.querySelector('.glow');
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  const wide = matchMedia('(min-width: 861px)');
  const phone = matchMedia('(hover: none) and (pointer: coarse)').matches && Math.min(screen.width, screen.height) <= 600;
  const words = [...sec.querySelectorAll('.makes h2, .fm h3, .uses h2, .tools li:not(.always) span')];
  const around = [...sec.parentElement.children, ...document.querySelectorAll('body > footer')].filter((el) => el !== sec);
  let moving = false;
  cover.hidden = false;

  const measure = () => ({
    words: words.map((el) => ({ r: el.getBoundingClientRect(), size: parseFloat(getComputedStyle(el).fontSize) })),
    box: box.getBoundingClientRect(),
    glow: glow.getBoundingClientRect(),
    around: around.map((el) => el.getBoundingClientRect().top),
  });
  const seen = () => { const r = sec.getBoundingClientRect(); return r.bottom > 0 && r.top < innerHeight; };
  const wait = (ms) => new Promise((done) => { setTimeout(done, ms); });

  async function lay(open) {
    if (moving || sec.classList.contains('open') === open) return;
    moving = true;
    const inView = seen();
    const move = inView && !still.matches;
    if (move) { sec.classList.add('going'); await wait(150); }
    const a = measure();
    root.style.overflowAnchor = 'none';
    sec.classList.toggle('open', open);
    if (inView) {   // the player ends up in the middle of the screen
      const r = wrap.getBoundingClientRect();
      scrollBy({ top: r.top + r.height / 2 - (innerHeight + 68) / 2, behavior: 'instant' });
    } else {        // out of sight: what's on screen stays put
      const i = around.findIndex((el) => el.getBoundingClientRect().bottom > 0);
      if (i >= 0) scrollBy({ top: around[i].getBoundingClientRect().top - a.around[i], behavior: 'instant' });
    }
    if (move) {
      const b = measure();
      const go = (el, from, delay = 0) => el.animate([{ transform: from, transformOrigin: '0 0' }, { transform: 'none', transformOrigin: '0 0' }],
        { duration: 760, delay, easing: 'cubic-bezier(.3, .1, .1, 1)', fill: 'backwards' });
      words.forEach((el, i) => {
        const p = a.words[i];
        const q = b.words[i];
        go(el, `translate(${p.r.left - q.r.left}px, ${p.r.top - q.r.top}px) scale(${p.size / q.size})`, i * 12);
      });
      around.forEach((el, i) => { if (a.around[i] !== b.around[i]) go(el, `translateY(${a.around[i] - b.around[i]}px)`); });
      [[box, a.box, b.box], [glow, a.glow, b.glow]].forEach(([el, p, q]) => go(el, `translate(${p.left - q.left}px, ${p.top - q.top}px) scale(${p.width / q.width})`));
      sec.classList.remove('going');
      await wait(960);
    }
    root.style.overflowAnchor = '';
    moving = false;
  }

  ambience(wrap, film);

  // A phone: leaving full screen turns it upright and moves the page, so go back to the film. It plays on.
  if (phone) film.addEventListener('fullscreenchange', () => {
    if (document.fullscreenElement === film) return;
    const find = () => wrap.scrollIntoView({ block: 'center', behavior: 'instant' });
    find();
    addEventListener('resize', find);
    setTimeout(() => removeEventListener('resize', find), 1200);
  });

  const shut = async () => {
    if (moving) return;
    film.pause();
    wrap.classList.remove('lit');
    if (document.fullscreenElement === film) await document.exitFullscreen().catch(() => {});
    if (film.webkitDisplayingFullscreen) film.webkitExitFullscreen();
    cover.hidden = false;
    requestAnimationFrame(() => cover.classList.remove('gone'));
    await lay(false);
    film.currentTime = 0;
  };

  cover.addEventListener('click', async () => {
    if (moving) return;
    cover.classList.add('gone');
    film.play().catch(() => { /* fine: the controls are there */ });
    if (wide.matches && !phone) await lay(true); else await wait(350);
    cover.hidden = true;
    film.focus({ preventScroll: true });
  });
  wrap.querySelector('.film-close').addEventListener('click', async () => { await shut(); cover.focus({ preventScroll: true }); });
  sec.addEventListener('keydown', (e) => { if (e.key === 'Escape' && sec.classList.contains('open')) shut(); });
  film.addEventListener('play', () => { if (wide.matches && !phone) lay(true); });   // also when the film was started without the cover
  film.addEventListener('ended', shut);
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

// ---------- Holidays: the homepage dresses up on these days, by the visitor's own date, and undresses by itself ----------
// Each comes on 3 days before and goes 2 days after (Black Friday: its whole week, to Cyber Monday). The drawing is in
// seasons.js, seasons.css and seasons/, which load only on these days. To see one at any time, add ?season=christmas,
// newyear, lunar, enkutatash, halloween or blackfriday to the address; ?season=off shows the page without any.
const LUNAR = ['2027-02-06', '2028-01-26', '2029-02-13', '2030-02-03', '2031-01-23', '2032-02-11', '2033-01-31', '2034-02-19', '2035-02-08', '2036-01-28'];
const dayNo = (y, m, d) => Math.round(Date.UTC(y, m - 1, d) / 864e5);
const leap = (y) => new Date(Date.UTC(y, 1, 29)).getUTCMonth() === 1;
function holidaysOf(y) {   // [name, the day itself, days before, days after]
  const list = [
    ['newyear', dayNo(y, 1, 1), 3, 2],
    ['enkutatash', dayNo(y, 9, leap(y + 1) ? 12 : 11), 3, 2],   // Ethiopian New Year
    ['halloween', dayNo(y, 10, 31), 3, 2],
    ['christmas', dayNo(y, 12, 25), 3, 2],
  ];
  const moon = LUNAR.find((d) => d.startsWith(`${y}-`));
  if (moon) list.push(['lunar', dayNo(...moon.split('-').map(Number)), 3, 2]);
  const nov1 = new Date(Date.UTC(y, 10, 1)).getUTCDay();         // the day after the fourth Thursday of November
  list.push(['blackfriday', dayNo(y, 11, 1 + ((4 - nov1 + 7) % 7) + 21) + 1, 4, 3]);
  return list;
}
function holidayOn(date) {
  const y = date.getFullYear();
  const today = dayNo(y, date.getMonth() + 1, date.getDate());
  const hit = [...holidaysOf(y), ...holidaysOf(y + 1)].find(([, day, before, after]) => today >= day - before && today <= day + after);
  return hit && hit[0];
}
const holiday = new URLSearchParams(location.search).get('season') || holidayOn(new Date());
if (/^(christmas|newyear|lunar|enkutatash|halloween|blackfriday)$/.test(holiday || '')) {
  import('./seasons.js?v=20261225h').then((m) => m.default(holiday)).catch(() => { /* no decorations, no harm */ });
}
