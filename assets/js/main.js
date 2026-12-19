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
document.querySelectorAll('video').forEach((v) => {
  v.addEventListener('play', () => {
    document.querySelectorAll('video').forEach((o) => { if (o !== v) o.pause(); });
  });
});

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
    video.pause();
    video.removeAttribute('src');
    video.load();
  });
}
