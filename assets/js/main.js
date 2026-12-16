// dawitsh.dev: a video editor and creative strategist's portfolio (2026-12-16), in the split layout of 2026-11-17.

// ---------- Theme: dark by default, the visitor's choice is remembered ----------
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
  try { localStorage.setItem('theme', next); } catch { /* fine: it just won't be remembered */ }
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

// ---------- The section list on the left follows the scroll ----------
const tocLinks = [...document.querySelectorAll('.toc a')];
const sections = tocLinks.map((a) => document.querySelector(a.getAttribute('href'))).filter(Boolean);

// The section you're reading is the last one whose top has passed a marker line that moves down
// the window as you scroll (10% at the top of the page, 90% at the end), so short last sections still win.
function currentSection() {
  const max = document.documentElement.scrollHeight - window.innerHeight;
  const p = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
  const line = window.innerHeight * (0.1 + 0.8 * p);
  let current = sections[0];
  sections.forEach((s) => { if (s.getBoundingClientRect().top <= line) current = s; });
  return current;
}

let tocQueued = false;
function updateToc() {
  tocQueued = false;
  const current = currentSection();
  tocLinks.forEach((a) => a.classList.toggle('on', a.getAttribute('href') === `#${current.id}`));
}
function queueToc() {
  if (tocQueued) return;
  tocQueued = true;
  requestAnimationFrame(updateToc);
}

if (sections.length) {
  window.addEventListener('scroll', queueToc, { passive: true });
  window.addEventListener('resize', queueToc);
  window.addEventListener('load', queueToc);
  updateToc();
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

// ---------- The brief form: writes the brief into an email to me ----------
// No server: the form opens the visitor's mail app with everything filled in.
// Change the address here and in index.html (the "write to me directly" link) together.
const BRIEF_TO = 'hello@dawitsh.dev';
const form = document.getElementById('brief-form');
const out = document.getElementById('form-out');

form?.addEventListener('submit', (e) => {
  e.preventDefault();
  const f = new FormData(form);
  const get = (k) => (f.get(k) || '').toString().trim();

  // name and a valid email are the only must-haves
  let ok = true;
  ['name', 'email'].forEach((k) => {
    const el = form.elements[k];
    const bad = !el.value.trim() || (k === 'email' && !el.checkValidity());
    el.classList.toggle('bad', bad);
    if (bad) ok = false;
  });
  if (!ok) {
    out.textContent = 'Add your name and a working email, then send.';
    form.querySelector('.bad')?.focus();
    return;
  }

  const needs = f.getAll('need').join(', ');
  const lines = [
    `Name: ${get('name')}`,
    `Email: ${get('email')}`,
    get('brand') && `Brand: ${get('brand')}`,
    get('site') && `Website: ${get('site')}`,
    needs && `Needs: ${needs}`,
    get('volume') && `Ads a week: ${get('volume')}`,
    get('start') && `Start: ${get('start')}`,
  ].filter(Boolean);
  lines.push('', get('msg') || '(no brief written yet)');

  const subject = `Brief from ${get('brand') || get('name')}`;
  location.href = `mailto:${BRIEF_TO}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(lines.join('\n'))}`;
  out.innerHTML = `Your mail app should open with the brief filled in. If it doesn't, email <a class="mail" href="mailto:${BRIEF_TO}">${BRIEF_TO}</a>.`;
});

form?.addEventListener('input', (e) => e.target.classList?.remove('bad'));

const yearEl = document.getElementById('year');
if (yearEl) yearEl.textContent = new Date().getFullYear();
