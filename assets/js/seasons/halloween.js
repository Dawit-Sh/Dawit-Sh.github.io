// Halloween: a moon in the mist, a film strip that bleeds one drop at a time, dust on the videos that wipes off, and four small stories
export default function halloween(k) {
  const { add, $, $$, still, fine, rnd, pick, clamp, lerp, scene, rope, air, wrap, dot, halo, each, canvas, onWidth, pic, duo, load, rest, follow, wear, isDark, isPhone, speed, TEMPO, EASY } = k;
  // the blood has its own speed. mid(a, b): a at speed 1, b at speed 5, and in between what lies in between
  const BLOOD = speed('--blood');
  const mid = (a, b) => a * (b / a) ** (Math.log(BLOOD) / Math.log(5));

  const sleep = (ms) => new Promise((ok) => { setTimeout(ok, ms); });
  const hash = (n) => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };
  // one frame of a sheet, standing still
  const frame = (e, i, n) => { const m = e.firstChild; m.style.animation = 'none'; m.style.transform = `translateX(${(-i / n) * 100}%)`; };

  // ---------- Behind the headline ----------
  const bg = $('.hero-bg');
  const hero = $('.hero');
  const reel = $('.hero-reel video');
  const place = () => {
    const b = bg.getBoundingClientRect();
    const r = reel.getBoundingClientRect();
    let x = r.left + r.width / 2 - b.left;
    if (!isPhone()) {                 // behind the reel, and never behind the headline: on a narrow window it moves out to the right
      const range = document.createRange();
      const ends = $$('h1, .lede', hero).flatMap((e) => { range.selectNodeContents(e); return [...range.getClientRects()].map((q) => q.right); });
      x = Math.max(x, Math.max(...ends) - b.left + 16 + 320);
    }
    bg.style.setProperty('--rx', `${Math.round(x)}px`);
    bg.style.setProperty('--ry', `${Math.round(r.top + r.height / 2 - b.top)}px`);
  };
  place();
  onWidth(place);
  addEventListener('load', place, { once: true });
  document.fonts?.ready.then(place);
  pic(bg, 'moon', { w: isPhone() ? 440 : 640, cls: 'hw-moon' });
  add(bg, 'hw-fog back');
  pic(bg, 'tree-a', { w: isPhone() ? 460 : 680, cls: 'hw-tree l' });
  pic(bg, 'tree-b', { w: isPhone() ? 460 : 680, cls: 'hw-tree r' });
  add(bg, 'hw-fog');
  const moves = [];
  if (!still) {
    // three bats that circle the moon, out of sight behind the reel for half of the way
    const ring = add(bg, 'hw-orbit');
    [[104, 258, 226, 34, 0, 1], [74, 246, 268, 43, .4, -1], [58, 266, 176, 51, .72, 1]].forEach(([w, rx, ry, sec, at, dir], n) => {
      const q = isPhone() ? .66 : 1;
      const e = pic(ring, 'bat', { w: w * q, fps: 13, least: .28, phase: at });
      const N = 32;
      const path = Array.from({ length: N + 1 }, (_, i) => {
        const a = dir * (i / N + at) * Math.PI * 2;
        const lift = Math.sin(a * 3 + n) * 16;
        return { transform: `translate(${(Math.cos(a) * rx * q - (w * q) / 2).toFixed(1)}px, ${(Math.sin(a) * ry * q + lift).toFixed(1)}px) rotate(${(-dir * Math.sin(a) * 9).toFixed(1)}deg) scale(${(.86 + .14 * Math.sin(a + 1)).toFixed(3)})` };
      });
      moves.push(e.animate(path, { duration: (sec * 1000) / TEMPO, iterations: Infinity }));
    });
    new IntersectionObserver(([e]) => { bg.classList.toggle('sn-off', !e.isIntersecting); moves.forEach((a) => (e.isIntersecting ? a.play() : a.pause())); }).observe(bg);
  }

  // ---------- The rope: webs, lanterns that flicker, a spider that lets itself down ----------
  const lamps = {};
  ['jack', 'jack2'].forEach((id) => load(id).then((i) => { lamps[id] = i; }));
  const lantern = (id) => (c, w, h, drop, t, me) => {   // the dark pumpkin first; the kit then draws the lit one over it, as bright as the candle is
    const f = still ? .85 : clamp(.66 + .2 * Math.sin(t * 2.3 + me.i) + .13 * Math.sin(t * 7.1 + me.i * 3) + .1 * Math.sin(t * 13.7 + me.i));
    c.globalAlpha = f * (isDark() ? .75 : .4);
    c.drawImage(halo('#ff8c1f'), -w * 1.15, drop + h / 2 - w * 1.15, w * 2.3, w * 2.3);
    c.globalAlpha = 1;
    if (lamps[id]) c.drawImage(lamps[id], -w / 2, drop, w, h);
    c.globalAlpha = f;
  };
  const spider = (c, w, h, drop, t, me) => {
    if (still) return;
    const p = ((t * TEMPO + me.i * 1.7) % 26) / 26;            // down, a look around, up again
    const go = p < .3 ? p / .3 : p < .62 ? 1 : p < .86 ? 1 - (p - .62) / .24 : 0;
    me.drop = 5 + 27 * go * go * (3 - 2 * go) + (go === 1 ? Math.sin(t * 1.1 * TEMPO) * 1.4 : 0);
  };
  const thread = 'rgba(150, 128, 168, .75)';
  rope({
    strip: 'cord', thick: 96, swag: 400, sag: 30, y: 6, every: 152, thread, hang: [
      { id: 'jack-lit', w: 46, drop: 4, under: lantern('jack') },
      { id: 'corn', w: 25, drop: 10 },
      { id: 'spider', w: 34, drop: still ? 18 : 5, under: spider },
      { id: 'jack2-lit', w: 42, drop: 5, under: lantern('jack2') },
      { id: 'skull', w: 31, drop: 9 },
    ],
  });

  wear('hat', { w: 35, css: 'left:-4px;top:-13px;transform:rotate(-9deg)' }, { w: 196, css: 'left:18%;top:-31%;transform:rotate(-5deg)' });

  // ---------- The blood ----------
  // One drawing: a wet lip along the strip's lower edge with drips that hang from it, and up to ten moving pieces (a drop, its thread,
  // a splash). The card works out a height for every pixel, so all of it melts together and catches the light like something thick.
  const SHADER = `precision highp float;
uniform vec2 S; uniform float D, T, K, DK, OUT; uniform vec2 E; uniform vec4 P[16]; uniform float C; uniform float SC;
float sf = 0.;
float ha(float n){ return fract(sin(n * 127.1 + 11.7) * 43758.5453); }
vec2 sm(vec2 a, vec2 b, float k){ float h = clamp(.5 + .5 * (b.x - a.x) / k, 0., 1.); vec2 m = mix(b, a, h); m.x -= k * h * (1. - h); return m; }
vec2 cone(vec2 p, float r1, float r2, float h){
  p.x = abs(p.x); float b = clamp((r1 - r2) / h, -.99, .99); float a = sqrt(1. - b * b); float q = dot(p, vec2(-b, a));
  float t = clamp(p.y / h, 0., 1.); float r = mix(r1, r2, t);
  if (q < 0.) return vec2(length(p) - r1, r);
  if (q > a * h) return vec2(length(p - vec2(0., h)) - r2, r);
  return vec2(dot(p, vec2(a, b)) - r1, r); }
vec2 blood(vec2 p){
  float v = p.y - (E.y + (p.x - E.x) * K);
  float x = p.x / SC;
  float th = (8.5 + 2.2 * sin(x * .041) + 1.4 * sin(x * .107 + 1.3)) * SC;
  float mid = (-3. + 1.6 * sin(x * .063 + 2.)) * SC;
  vec2 d = vec2(abs(v - mid) - th, th);
  float id = floor(p.x / C);
  if (v < 110. * SC) for (int i = -1; i < 2; i++) {
    float n = id + float(i); float a = ha(n), b = ha(n + 57.), c = ha(n + 113.);
    if (a > .2) {
      float px = (n + .5 + (b - .5) * .7) * C;
      float ln = (8. + 80. * pow(c, 2.4) + (2. + 6. * c) * sin(T * .22 + b * 40.)) * SC;
      float r = (3.4 + 3.6 * fract(a * 7.3)) * SC;
      float top = E.y + (px - E.x) * K;
      vec2 g = vec2(p.x - px, top + ln - p.y);
      d = sm(d, sm(cone(g, r * .6, r * .72, ln), cone(g, r, r * .55, max(r * .6, min(ln, r * 3.2))), 2.), 11. * SC);
    }
  }
  for (int i = 0; i < 16; i++) {
    vec4 q = P[i];
    if (q.z > 0.) {
      vec2 g = vec2(p.x - q.x, q.y - p.y);
      if (q.w > 0.) d = sm(d, cone(g, q.z, max(.5, fract(q.w) * 10.), floor(q.w)), 7. * SC);
      else { g += sf * vec2(2., -5.); float ry = -q.w; float l = length(g / vec2(q.z, ry)); d = sm(d, vec2(l > 1. ? length(g) * (1. - 1. / l) : (l - 1.) * ry, ry), 3.); }
    }
  }
  return d; }
float hi(vec2 d){ float r = max(1.2, d.y); float t = 1. - clamp(-d.x / r, 0., 1.); return r * sqrt(1. - t * t); }
void main(){
  vec2 p = vec2(gl_FragCoord.x, S.y * D - gl_FragCoord.y) / D;
  if (OUT > .5 && p.y - (E.y + (p.x - E.x) * K) < 130. * SC) discard;
  vec2 d = blood(p);
  float a = smoothstep(.55, -.55, d.x);
  sf = 1.;
  float sh = smoothstep(8., -5., blood(p - vec2(3., 7.)).x) * mix(.3, .55, DK);
  sf = 0.;
  if (a + sh < .004) discard;
  vec3 col = vec3(0.);
  if (a > 0.) {
    float h = hi(d), e = .7;
    vec3 n = normalize(vec3(h - hi(blood(p + vec2(e, 0.))), h - hi(blood(p + vec2(0., e))), e));
    vec3 L = normalize(vec3(-.5, -.72, .62));
    float df = max(dot(n, L), 0.);
    float rim = smoothstep(0., 3.4, -d.x);
    col = mix(vec3(.30, .0, .02), vec3(.60, .015, .045), rim) * (.42 + .95 * df);
    vec3 H = normalize(L + vec3(0., 0., 1.));
    float s = max(dot(n, H), 0.);
    col += vec3(1., .93, .9) * pow(s, 90.) * .95 + vec3(1., .42, .4) * pow(s, 14.) * .17;
    float s2 = max(dot(n, normalize(vec3(-.34, -.06, .94))), 0.);
    col += vec3(1., .84, .82) * pow(s2, 70.) * .5;
    vec3 r = reflect(vec3(0., 0., -1.), n);
    col += vec3(.9, .55, .6) * smoothstep(.5, .72, -r.y) * smoothstep(.98, .8, -r.y) * .16;
    col += vec3(.85, .06, .05) * pow(max(dot(n, normalize(vec3(.45, .8, .3))), 0.), 5.) * .34;
    col = mix(col, col * .86, DK);
  }
  gl_FragColor = vec4(mix(vec3(.13, .0, .09) * sh, col, a), a + sh * (1. - a)); }`;

  const smooth = (t) => { const q = clamp(t); return q * q * (3 - 2 * q); };
  const link = (gl, vs, fs) => {
    const pr = gl.createProgram();
    for (const [type, src] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); gl.attachShader(pr, s); }
    gl.linkProgram(pr);
    return gl.getProgramParameter(pr, gl.LINK_STATUS) ? pr : null;
  };

  // ---------- Blood on the ads: it pools on the line above Ad 1, spills over it and runs down the list, over words and bars ----------
  // A heavy round drop goes ahead and leaves a flat wet streak. It falls almost straight, with small bends, and gathers on
  // every edge before it gets over it. Never across a figure or a play button. It dries and fades, and the rows stay clickable.
  const NODES = 14;
  const BITS = 12;
  const RUN = `precision highp float;
uniform float HT, D, DK, DRY, LINE, DEEP; uniform vec4 N[${NODES}]; uniform vec4 Q[${BITS}]; uniform vec2 QR[${BITS}]; uniform vec4 HD; uniform vec2 HR;
vec2 sm(vec2 a, vec2 b, float k){ float h = clamp(.5 + .5 * (b.x - a.x) / k, 0., 1.); vec2 m = mix(b, a, h); m.x -= k * h * (1. - h); return m; }
vec2 head(vec2 p){
  vec2 e = HD.zw - HD.xy; float h = max(length(e), .01); e /= h; vec2 q = p - HD.xy; q = vec2(abs(dot(q, vec2(-e.y, e.x))), dot(q, e));
  float b = clamp((HR.x - HR.y) / h, -.98, .98); float a = sqrt(1. - b * b); float k = dot(q, vec2(-b, a)); float r = mix(HR.x, HR.y, clamp(q.y / h, 0., 1.));
  if (k < 0.) return vec2(length(q) - HR.x, r);
  if (k > a * h) return vec2(length(q - vec2(0., h)) - HR.y, r);
  return vec2(dot(q, vec2(a, b)) - HR.x, r); }
vec2 seg(vec2 p, vec2 a, vec2 b){ vec2 q = p - a, e = b - a; float t = clamp(dot(q, e) / max(dot(e, e), .001), 0., 1.); return vec2(length(q - e * t), t); }
vec2 blood(vec2 p){
  vec2 d = vec2(1e3, 1.);
  for (int i = 0; i < ${NODES - 1}; i++) { vec4 a = N[i], b = N[i + 1];
    if (a.z > 0. && b.z > 0.) { vec2 s = seg(p, a.xy, b.xy); s.x -= mix(a.z, b.z, s.y); if (s.x < d.x) d = vec2(s.x, mix(a.w, b.w, s.y)); } }
  d = sm(d, head(p), 5.);
  for (int i = 0; i < ${BITS}; i++) if (QR[i].x > 0.) { vec2 s = seg(p, Q[i].xy, Q[i].zw); float r = mix(QR[i].x, QR[i].y, s.y); d = sm(d, vec2(s.x - r, max(1.5, r * .9)), 7.); }
  return d; }
float hi(vec2 d){ float r = max(1.1, d.y); float t = 1. - clamp(-d.x / r, 0., 1.); return r * sqrt(1. - t * t); }
void main(){
  vec2 p = vec2(gl_FragCoord.x, HT * D - gl_FragCoord.y) / D;
  vec2 d = blood(p);
  float left = 1. - smoothstep(0., 1., DRY * 1.7 - .7 * clamp((p.y - LINE) / DEEP, 0., 1.));
  float a = smoothstep(.55, -.55, d.x);
  float sh = smoothstep(5., -3., blood(p - vec2(1.5, 3.)).x) * mix(.24, .5, DK);
  if (a + sh < .004) discard;
  vec3 col = vec3(0.);
  if (a > 0.) {
    float h = hi(d), e = .6;
    vec3 n = normalize(vec3(h - hi(blood(p + vec2(e, 0.))), h - hi(blood(p + vec2(0., e))), e));
    n = normalize(n + vec3(.10 * sin(p.y * .21 + p.x * .3), .07 * sin(p.y * .47 + 2.), 0.));
    vec3 L = normalize(vec3(-.5, -.72, .62));
    float df = max(dot(n, L), 0.), wet = 1. - DRY;
    float rim = smoothstep(0., min(3., d.y + .6), -d.x);
    col = mix(vec3(.30, .0, .02), vec3(.62, .015, .045), rim) * (.44 + .12 * DK + .92 * df);
    float s = max(dot(n, normalize(L + vec3(0., 0., 1.))), 0.);
    col += (vec3(1., .93, .9) * pow(s, 80.) * .95 + vec3(1., .42, .4) * pow(s, 14.) * .15) * wet;
    col += vec3(1., .84, .82) * pow(max(dot(n, normalize(vec3(-.34, -.06, .94))), 0.), 70.) * .4 * wet;
    col += vec3(.85, .06, .05) * pow(max(dot(n, normalize(vec3(.45, .8, .3))), 0.), 5.) * .34;
    col = mix(col, vec3(.29, .012, .022) * (.55 + .6 * df), DRY * .7);
    a *= mix(1., .9, rim * step(d.y, 2.6));
  }
  gl_FragColor = vec4(mix(vec3(.13, .0, .09) * sh, col, a), a + sh * (1. - a)) * left; }`;

  function spills() {
    const list = $('.ranks');
    if (still || !list) return null;
    const box = add($('#results'), 'hw-runs');
    const cv = add(box, '', '', 'canvas');
    const gl = cv.getContext('webgl', { premultipliedAlpha: true, antialias: false, powerPreference: 'low-power' });
    const pr = gl && link(gl, 'attribute vec2 a; uniform vec2 S; void main(){ vec2 q = a / S * 2. - 1.; gl_Position = vec4(q.x, -q.y, 0., 1.); }', RUN);
    if (!pr) { box.remove(); return null; }
    gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.enableVertexAttribArray(gl.getAttribLocation(pr, 'a'));
    gl.vertexAttribPointer(gl.getAttribLocation(pr, 'a'), 2, gl.FLOAT, false, 0, 0);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    const U = Object.fromEntries(['S', 'HT', 'D', 'DK', 'DRY', 'LINE', 'DEEP', 'N', 'Q', 'QR', 'HD', 'HR'].map((n) => [n, gl.getUniformLocation(pr, n)]));
    const PAD = 14;                                             // a little above the line, where the pool lies

    let W, H, D, left, figures, ledges, most;
    const runs = [];
    let quiet = mid(4.6, 1.6) - 1.2;                            // the first one soon after the list comes into view
    let clean = false;
    function measure() {
      const sec = box.offsetParent.getBoundingClientRect();
      const r = list.getBoundingClientRect();
      left = r.left;
      W = r.width;
      H = r.height + PAD;
      box.style.cssText = `left:${r.left - sec.left}px;top:${r.top - sec.top - PAD}px;width:${W}px;height:${H}px`;
      D = Math.min(devicePixelRatio || 1, 2);
      cv.width = Math.round(W * D);
      cv.height = Math.round(H * D);
      gl.viewport(0, 0, cv.width, cv.height);
      most = isPhone() ? 2 : 3;
      const at = (q) => ({ l: q.left - r.left, r: q.right - r.left, t: q.top - r.top + PAD, b: q.bottom - r.top + PAD });
      // what stays clear: the spend, the test, the ROAS, the play buttons, and the red tip of a bar, which means something
      figures = $$('.rk-num, .rk', list).map((e) => at(e.getBoundingClientRect()));
      ledges = $$('li', list).slice(1).map((e) => ({ ...at(e.getBoundingClientRect()), l: 0, r: W }));
      $$('.rk-bar', list).forEach((e) => {
        const q = at(e.getBoundingClientRect());
        ledges.push(q);
        figures.push({ ...q, r: q.l + 10 + (q.r - q.l) * (parseFloat(e.style.getPropertyValue('--t')) / 100) * (parseFloat(e.style.getPropertyValue('--w')) / 100) });
      });
      const range = document.createRange();
      $$('.rk-txt span', list).forEach((e) => {
        const node = e.firstChild;
        const m = /[\d.]+ ROAS/.exec(node?.data || '');
        if (!m) return;
        range.setStart(node, m.index);
        range.setEnd(node, m.index + m[0].length);
        for (const q of range.getClientRects()) figures.push(at(q));
      });
      runs.length = 0;
    }
    measure();

    const STEP = 2;
    const hits = (x, y, room) => figures.some((f) => x > f.l - room && x < f.r + room && y > f.t - 5 && y < f.b + 5);
    function path(x, deep) {                                    // [x, y], one point every STEP
      const pts = [];
      let y = PAD;
      let h = 0;
      let to = 0;
      let turn = rnd(24, 70);
      let slip = false;
      let side = Math.random() < .5 ? -1 : 1;
      let bad = 0;
      while (y < PAD + deep && y < H - 8) {
        pts.push([x, y]);
        if (hits(x, y, 10)) bad++;
        for (const o of runs) if (Math.abs((o.at[Math.round(y)] ?? -99) - x) < 22) bad++;
        if ((turn -= STEP) < 0) {                               // it falls straight, with now and then a small slip to a side: never a zigzag
          slip = !slip;
          if (slip && Math.random() < .6) side = -side;
          turn = slip ? rnd(6, 15) : rnd(34, 96);
          to = slip ? side * rnd(.25, .62) : rnd(-.07, .07);
        }
        if (x < 14) to = Math.abs(to);
        if (x > W - 14) to = -Math.abs(to);
        h += (to - h) * .16;
        x += Math.sin(h) * STEP;
        y += Math.cos(h) * STEP;
      }
      return { pts, bad };
    }
    function start(x) {
      if (runs.length >= most || runs.some((o) => Math.abs(o.x - x) < Math.max(80, W * .12))) return false;
      const sc = isPhone() ? .82 : 1;
      let way;
      for (let i = 0; i < 16; i++) { const p = path(x, Math.min(H, rnd(130, 300))); if (!way || p.bad < way.bad) way = p; if (!way.bad) break; }
      if (way.bad || way.pts.length < 30) return false;
      const { pts } = way;
      const at = [];
      pts.forEach(([px, py]) => { at[Math.round(py)] = px; at[Math.round(py) + 1] = px; });
      const stops = [];                                         // it gathers on an edge before it gets over it
      for (let i = 1; i < pts.length; i++) for (const e of ledges) if (pts[i - 1][1] < e.t - 2 && pts[i][1] >= e.t - 2 && pts[i][0] > e.l && pts[i][0] < e.r) stops.push({ s: i * STEP, hold: mid(.8, .2) * rnd(.5, 1.5), full: 0 });
      // the pool on the line, uneven, and the short drips that hang from it beside the long one
      const wide = [Math.min(x - 3, rnd(16, 40) * sc), Math.min(W - x - 3, rnd(16, 40) * sc)];
      const pool = Array.from({ length: 7 }, (_, i) => { const k = i / 3 - 1; return [k + (i % 6 ? rnd(-.1, .1) : 0), lerp(1.1, rnd(2, 3.1), 1 - Math.abs(k) ** 2) * sc]; });
      const drips = [];
      for (const k of [-1, 1, Math.random() < .5 ? -.45 : .5]) {
        const o = k * wide[k < 0 ? 0 : 1] * rnd(.5, .72);
        if (Math.abs(o) > 8.5 * sc && Math.random() < .8 && ![0, 14, 28, 40].some((dy) => hits(x + o, PAD + dy, 8))) drips.push({ o, long: rnd(6, Math.random() < .35 ? 34 : 17) * sc, r: rnd(2, 3) * sc, from: rnd(.1, .8) });
      }
      runs.push({ x, pts, at, stops, pool, wide, drips, passed: 0, long: (pts.length - 1) * STEP, deep: pts.at(-1)[1] - PAD, t: 0, d: 0, swell: 0, done: 0, f: rnd(0, 6), r: rnd(4.6, 5.6) * sc, w: rnd(2.1, 2.7) * sc, trail: [] });
      quiet = 0;
      return true;
    }

    function go(a, dt) {
      a.t += dt;
      const born = smooth((a.t - mid(.8, .2)) / mid(2, .6));    // first the pool, then the drop out of it
      let v = 0;
      if (born < 1) a.d = 6 * born;
      else if (a.d < a.long) {
        const stop = a.stops[a.passed];
        if (stop && a.d >= stop.s) {
          stop.hold -= dt;
          a.swell = Math.min(1, a.swell + dt * BLOOD * .9);
          if (stop.hold <= 0) a.passed++;
        } else {
          v = 13 + 40 * Math.max(0, Math.sin(a.t * .8 * BLOOD + a.f)) ** 2 + 44 * a.swell;
          a.d = Math.min(a.long, stop ? stop.s : a.long, a.d + dt * BLOOD * v);
          a.swell = Math.max(0, a.swell - dt * BLOOD * .5);
        }
      } else a.done += dt;
      for (const q of a.stops) if (a.d >= q.s) q.full = Math.min(1, q.full + dt * BLOOD * .8);
      // the streak is wide where the drop was slow and thin where it was fast
      while (a.trail.length * 6 <= a.d) a.trail.push(a.w * lerp(1.4, .68, clamp(v / 75)) * rnd(.88, 1.12));
      a.dry = smooth((a.done - mid(3, .9)) / mid(7, 2));
      a.head = lerp(2.4, a.r, born) * (1 - .24 * (a.d / a.long)) * (1 + .22 * smooth(a.swell)) * (1 - .25 * a.dry);
      return a.dry < 1;
    }

    const nodes = new Float32Array(NODES * 4);
    const bits = new Float32Array(BITS * 4);
    const wides = new Float32Array(BITS * 2);
    function paint(a) {
      const spot = (s) => { const i = Math.min(a.pts.length - 2, Math.floor(s / STEP)); const k = s / STEP - i; return [lerp(a.pts[i][0], a.pts[i + 1][0], k), lerp(a.pts[i][1], a.pts[i + 1][1], k)]; };
      const R = a.head;
      const thin = 1 - .3 * a.dry;
      const wait = (s) => a.stops.reduce((n, q) => n + q.full * 1.5 * Math.exp(-(((s - q.s) / 6) ** 2)), 0);
      const width = (s) => { const i = Math.min(a.trail.length - 1, Math.floor(s / 6)); return lerp(a.trail[i], a.trail[Math.min(a.trail.length - 1, i + 1)], s / 6 - i) * (1 - .16 * clamp((a.d - s) / 160)) * thin + wait(s) * thin; };
      const chain = [];                                         // [x, y, half width, how round its edge is]
      const put = (s) => chain.push([...spot(s), Math.min(R, width(s)), 1.5]);
      for (let s = 0; s < a.d; s += 6) put(s);
      put(a.d);
      const neck = Math.max(0, a.d - R * 2.6);
      const [hx, hy] = spot(neck);
      const [tx, ty] = spot(a.d);
      gl.uniform4f(U.HD, hx, hy, tx, Math.max(ty, hy + .5));   // never both in one spot: it needs a direction
      gl.uniform2f(U.HR, Math.min(R * .5, width(neck)), R);
      const segs = [];                                          // [x0, y0, x1, y1, r0, r1]
      const open = smooth(a.t / mid(2.6, .8));
      const px = (k) => a.x + k * a.wide[k < 0 ? 0 : 1] * open;
      for (let i = 1; i < a.pool.length; i++) segs.push([px(a.pool[i - 1][0]), PAD - .5, px(a.pool[i][0]), PAD - .5, a.pool[i - 1][1] * open * thin, a.pool[i][1] * open * thin]);
      for (const q of a.drips) {
        const g = smooth((a.t - q.from * mid(4, 1.2)) / mid(5, 1.6));
        if (g > 0) segs.push([a.x + q.o * open, PAD, a.x + q.o * open, PAD + q.long * g, q.r * .62 * thin, q.r * (.55 + .45 * g) * thin]);
      }

      gl.uniform1f(U.DRY, a.dry);
      gl.uniform1f(U.DEEP, a.deep);
      const low = Math.max(chain.at(-1)[1] + R, ...segs.map((q) => q[3] + q[5])) + 9;
      const TALL = 14;                                          // in bands: each knows only the blood near it, so it stays cheap
      for (let y0 = 0; y0 < low; y0 += TALL) {
        const y1 = Math.min(low, y0 + TALL);
        const near = (t, b) => b > y0 - 17 && t < y1 + 13;
        let from = chain.findIndex((q) => near(q[1], q[1]));
        let some = [];
        if (from >= 0) { from = Math.max(0, from - 1); some = chain.slice(from, from + NODES); }
        const parts = segs.filter((q) => near(q[1], q[3])).slice(0, BITS);
        if (!some.length && !parts.length) continue;
        nodes.fill(0);
        some.forEach((q, i) => nodes.set(q, i * 4));
        bits.fill(0);
        wides.fill(0);
        parts.forEach((q, i) => { bits.set(q.slice(0, 4), i * 4); wides.set(q.slice(4), i * 2); });
        const x0 = Math.min(...some.map((q) => q[0] - q[2]), ...parts.map((q) => q[0] - q[4])) - 9;
        const x1 = Math.max(...some.map((q) => q[0] + q[2]), ...parts.map((q) => q[2] + q[5])) + 11;
        gl.uniform4fv(U.N, nodes);
        gl.uniform4fv(U.Q, bits);
        gl.uniform2fv(U.QR, wides);
        gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([x0, y0, x1, y0, x0, y1, x1, y0, x1, y1, x0, y1]), gl.DYNAMIC_DRAW);
        gl.drawArrays(gl.TRIANGLES, 0, 6);
      }
    }

    each(box, (dt) => {
      quiet += dt;
      if (quiet > mid(4.6, 1.6) && runs.length < most) {        // no drop came down here for a while: then the line itself bleeds
        quiet = mid(4.6, 1.6) - .3;
        start(rnd(.05, .84) * W);
      }
      for (let i = runs.length - 1; i >= 0; i--) if (!go(runs[i], dt)) runs.splice(i, 1);
      if (!runs.length && clean) return;
      gl.clearColor(0, 0, 0, 0);
      gl.clear(gl.COLOR_BUFFER_BIT);
      clean = !runs.length;
      if (clean) return;
      gl.uniform2f(U.S, W, H);
      gl.uniform1f(U.HT, cv.height / D);
      gl.uniform1f(U.D, D);
      gl.uniform1f(U.DK, isDark() ? 1 : 0);
      gl.uniform1f(U.LINE, PAD);
      runs.forEach(paint);
    });
    return {
      measure,
      over(x) {                                                 // a drop came down on the line: into a pool that lies there, or it makes a new one
        const near = runs.find((o) => Math.abs(o.x - (x - left)) < 60 && !o.done);
        if (near) near.swell = 1;
        return near ? true : start(x - left);
      },
    };
  }

  function bleed() {
    const strip = $('.strip');
    const ranks = $('.ranks li');
    if (!strip || !ranks) return;
    const box = add(hero, 'hw-blood');
    const cv = add(box, '', '', 'canvas');
    const gl = cv.getContext('webgl', { premultipliedAlpha: true, antialias: false, powerPreference: 'low-power' });
    if (!gl) { box.remove(); return; }
    const pr = link(gl, 'attribute vec2 a; uniform vec2 S; void main(){ vec2 q = a / S * 2. - 1.; gl_Position = vec4(q.x, -q.y, 0., 1.); }', SHADER);
    if (!pr) { box.remove(); return; }
    const ads = spills();
    gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(gl.getAttribLocation(pr, 'a'), 2, gl.FLOAT, false, 0, 0);
    gl.enableVertexAttribArray(gl.getAttribLocation(pr, 'a'));
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    const U = Object.fromEntries(['S', 'D', 'T', 'K', 'DK', 'OUT', 'E', 'P', 'C', 'SC'].map((n) => [n, gl.getUniformLocation(pr, n)]));

    let W, H, D, K, ex, ey, sc, spots, walls;
    const edge = (x) => ey + (x - ex) * K;
    function measure() {
      const hb = hero.getBoundingClientRect();
      const st = strip.getBoundingClientRect();
      const m = new DOMMatrix(getComputedStyle(strip).transform);
      const a = Math.atan2(m.b, m.a);
      K = Math.tan(a);
      W = document.documentElement.clientWidth;
      sc = isPhone() ? .74 : 1;
      const half = strip.offsetHeight / 2;
      const cx = st.left + st.width / 2 - Math.sin(a) * half;
      const cy = st.top + st.height / 2 + Math.cos(a) * half - hb.top;
      const top = cy - (Math.abs(K) * W) / 2 - 30;
      // where a drop can go: down to the line above the first ad, or to the top of the reel, but never across a word
      const words = [];
      const tw = document.createTreeWalker($('#results'), NodeFilter.SHOW_TEXT);
      const range = document.createRange();
      const line = ranks.getBoundingClientRect().top - hb.top;
      const say = (node) => { range.selectNodeContents(node); for (const r of range.getClientRects()) if (r.top - hb.top < line) words.push([r.left - 15, r.right + 15, r.top - hb.top - top, r.bottom - hb.top - top]); };
      while (tw.nextNode()) if (tw.currentNode.data.trim()) say(tw.currentNode);
      $$('.hero-reel figcaption').forEach((f) => { const r = f.getBoundingClientRect(); words.push([r.left - 12, r.right + 12, r.top - hb.top - top, r.bottom - hb.top - top]); });
      const rr = reel.getBoundingClientRect();
      const lr = ranks.getBoundingClientRect();
      ex = cx;
      ey = cy - top;
      H = Math.ceil(line - top + 26);
      box.style.top = `${top}px`;
      box.style.height = `${H}px`;
      D = Math.min(devicePixelRatio || 1, 1.5);
      cv.width = Math.round(W * D);
      cv.height = Math.round(H * D);
      gl.viewport(0, 0, cv.width, cv.height);
      spots = [];
      walls = [];
      const thin = [];               // here it slips behind one short line of text: only used where there is no other way down
      for (let x = 10; x < W - 10; x += 6) {
        const e = edge(x) + 20;
        const onReel = x > rr.left - 12 && x < rr.right + 12 && rr.top - hb.top - top > e;
        const land = onReel ? rr.top - hb.top - top : line - top;
        const crossed = words.reduce((n, [l, r, t, b]) => n + (x > l && x < r && b > e && t < land ? b - t : 0), 0);
        if (crossed) { if (crossed < 30 && !onReel && x > lr.left + 14 && x < lr.right - 14) thin.push([x, land, true]); continue; }
        if (onReel) { if (x > rr.left + 22 && x < rr.right - 22) spots.push([x, land]); } else if (x > lr.left + 14 && x < lr.right - 14) spots.push([x, land, true]);
        else if (x < lr.left - 6 || x > lr.right + 6) walls.push([x, land]);
      }
      if (spots.length < 24) spots.push(...thin);
    }
    measure();

    // the moving pieces: [x, y, radius, tail] (tail: whole part is its length, fraction its thinner end; below zero: a flat splash)
    let P = [];
    const tail = (len, r) => Math.max(1, Math.floor(len)) + clamp(r / 10, 0, .98);
    const acts = [];
    const GROW = mid(5, 1.25);                                  // seconds a drop takes to gather and let go
    function drop(x, land, over) {
      const a = { t: 0, r: rnd(7, 9.6) * sc, top: edge(x), v: 0, bits: [-1, .3, 1.1].map((d) => [d * rnd(16, 30), rnd(40, 66), rnd(1, 1.7)]) };
      const L1 = 24 * sc;
      const L2 = 62 * sc;
      a.go = (dt) => {
        a.t += dt;
        const t = a.t;
        if (t < GROW) {                                 // it gathers, gets heavy, and hangs by less and less
          const s = smooth(t / (GROW * .7));
          const q = clamp((t - GROW * .64) / (GROW * .36));
          const len = lerp(3, L1, s) + (L2 - L1) * q * q;
          const r = lerp(2.6 * sc, a.r, s);
          const neck = lerp(lerp(2.4, 4 * sc, s), .5, q ** 1.5);
          const y = a.top + len;
          const cap = Math.min(len, r * 2.1);
          P.push([x, y, r, tail(cap, neck)]);
          if (len > cap + 2) P.push([x, y - cap + 1, Math.max(.5, neck), tail(len - cap, Math.min(6, neck * 1.7 + 1))]);
          a.y = y;
          return true;
        }
        const u = t - GROW;
        const back = clamp(u / mid(1.5, .4));
        if (back < 1) {                                 // the thread pulls back up
          const len = lerp(L2 * .62, 4, 1 - (1 - back) ** 3);
          P.push([x, a.top + len, lerp(.9, 3.4 * sc, back) * (1 - smooth((back - .6) / .4) * .4), tail(len, 1.6)]);
        }
        if (!a.hit) {                                   
          a.v += mid(460, 1500) * dt;
          a.y += a.v * dt;
          if (a.y < land - 3) {
            P.push([x, a.y, a.r * .94, tail(1, a.r * .85)], [x, a.y - a.r * .6, a.r * .52, tail(a.r * 1.1 + Math.min(22, a.v * mid(.045, .026)), .6)]);
            return true;
          }
          a.hit = t;
          a.fed = over && ads?.over(x);
        }
        const s = t - a.hit;                            // a small splash that flattens and sinks away
        const wide = a.r * lerp(1, 2.7, 1 - Math.exp(-s * 9));
        const sunk = smooth(a.fed ? (s - mid(.9, .25)) / mid(1.4, .4) : (s - mid(2, .5)) / mid(5, 1.3));
        const flat = lerp(a.r * .8, 3.4 * sc, 1 - Math.exp(-s * 11)) * (1 - sunk);
        if (flat > .3) P.push([x, land - flat * .85, wide * (1 - .25 * sunk), -flat]);
        for (const [vx, vy, r] of a.bits) {
          const y = -vy * s + 170 * s * s;
          if (y < 0) P.push([x + vx * s, land + y - 2, r * sc, tail(1, 1)]);
        }
        return s < mid(7, 1.8);
      };
      acts.push(a);
    }
    function run(x, land) {                             // in the empty margins one runs down the wall instead
      const a = { t: 0, r: rnd(5, 6.8) * sc, top: edge(x), y: 0 };
      const end = land - rnd(10, 90);
      a.y = a.top + 3;
      a.go = (dt) => {
        a.t += dt;
        const s = smooth(a.t / mid(3, .8));
        if (a.t > mid(2.4, .6) && a.y < end) a.y += dt * BLOOD * (14 + 46 * Math.max(0, Math.sin(a.t * .9 * BLOOD)) ** 2 + 14 * Math.sin(a.t * 2.7 * BLOOD + x));
        else if (a.y >= end) a.done = (a.done || 0) + dt;
        const dry = smooth(((a.done || 0) - mid(2, .5)) / mid(7, 1.6));
        const r = lerp(2.4, a.r, s) * (1 - dry);
        if (r < .5) return false;
        const y0 = lerp(a.top, a.y - 8, dry);
        const len = a.y - y0;
        const cap = Math.min(Math.max(1, len), r * 2.6);
        P.push([x, a.y, r, tail(cap, 1.7 * (1 - dry * .6))]);
        if (len > cap + 2) P.push([x, a.y - cap + 1, 1.7 * (1 - dry * .7), tail(len - cap, 2.1 * (1 - dry * .8))]);
        return true;
      };
      acts.push(a);
    }

    const buf = new Float32Array(64);
    function draw(t) {
      P = P.slice(0, 16);
      buf.fill(0);
      P.forEach((q, i) => buf.set(q, i * 4));
      gl.clearColor(0, 0, 0, 0);
      gl.clear(gl.COLOR_BUFFER_BIT);
      gl.uniform2f(U.S, W, H);
      gl.uniform1f(U.D, D);
      gl.uniform1f(U.T, (t * BLOOD) % 6000);
      gl.uniform1f(U.K, K);
      gl.uniform1f(U.DK, isDark() ? 1 : 0);
      gl.uniform2f(U.E, ex, ey);
      gl.uniform1f(U.C, 31 * sc);
      gl.uniform1f(U.SC, sc);
      gl.uniform4fv(U.P, buf);
      const quad = (x0, x1, y0, y1, slope) => {
        const [a, b] = slope ? [edge(x0), edge(x1)] : [0, 0];
        gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([x0, a + y0, x1, b + y0, x0, a + y1, x1, b + y0, x1, b + y1, x0, a + y1]), gl.DYNAMIC_DRAW);
        gl.drawArrays(gl.TRIANGLES, 0, 6);
      };
      gl.uniform1f(U.OUT, 0);
      quad(0, W, -18 * sc, 130 * sc, true);
      gl.uniform1f(U.OUT, 1);
      for (const [x, y, r, w] of P) {
        const len = w > 0 ? Math.floor(w) : 0;
        if (y + r + 12 > edge(x) + 126 * sc) quad(x - r - 12, x + r + 14, Math.max(edge(x) + 122 * sc, y - len - r - 8), y + (w > 0 ? r : -w) + 12, false);
      }
    }

    if (still) {
      const some = (n) => spots[Math.floor(spots.length * n)] || walls[0];
      const paint = () => {
        P = [];
        [.12, .5, .83].forEach((n, i) => { const s = some(n); if (s) P.push([s[0], edge(s[0]) + (40 + 22 * i) * sc, (7 + i) * sc, tail(18, 3)]); });
        draw(3);
      };
      paint();
      onWidth(() => { measure(); paint(); });
      return;
    }
    let next = .3;
    let n = 0;
    let lastX = 0;
    each(box, (dt, t) => {
      const room = P.length < 12;                       // the card draws sixteen pieces at once: never start more than it can show
      P = [];
      next -= dt;
      if (next <= 0 && room) {
        n++;
        next = rnd(.8, 1.2) * mid(3.1, .75);
        const wall = walls.length > 6 && (n % 4 === 2 || !spots.length);
        const from = wall ? walls : spots;
        let s;
        for (let i = 0; i < 8 && from.length; i++) { s = pick(from); if (Math.abs(s[0] - lastX) > W * .16) break; }
        if (s) { lastX = s[0]; (wall ? run : drop)(...s); }
      }
      for (let i = acts.length - 1; i >= 0; i--) if (!acts[i].go(dt)) acts.splice(i, 1);
      draw(t);
    });
    const again = () => { acts.length = 0; measure(); ads?.measure(); };
    onWidth(again);
    // the page above or below may still settle (fonts, pictures)
    document.fonts?.ready.then(again);
    addEventListener('load', again, { once: true });
  }
  bleed();

  // ---------- Dust and webs on the videos: they were lying in the attic. A pointer wipes them, and after a moment the rest lets go ----------
  let grime;
  function dusty() {                  // the dust itself, made once and laid over every video
    if (grime) return grime;
    const N = 420;
    const e = document.createElement('canvas');
    e.width = e.height = N;
    const c = e.getContext('2d');
    c.fillStyle = 'rgba(196, 184, 176, .34)';
    c.fillRect(0, 0, N, N);
    const tile = (x, y, r, fn) => { for (const a of [-N, 0, N]) for (const b of [-N, 0, N]) if (x + a > -r && x + a < N + r && y + b > -r && y + b < N + r) fn(x + a, y + b); };
    for (let i = 0; i < 70; i++) {    // thicker here, thinner there
      const r = rnd(30, 110);
      const thin = i % 3 === 0;
      tile(rnd(0, N), rnd(0, N), r, (x, y) => {
        const g = c.createRadialGradient(x, y, 0, x, y, r);
        g.addColorStop(0, thin ? 'rgba(0, 0, 0, .26)' : 'rgba(222, 211, 200, .13)');
        g.addColorStop(1, 'rgba(0, 0, 0, 0)');
        c.globalCompositeOperation = thin ? 'destination-out' : 'source-over';
        c.fillStyle = g;
        c.fillRect(x - r, y - r, r * 2, r * 2);
      });
    }
    c.globalCompositeOperation = 'source-over';
    for (let i = 0; i < 2600; i++) {  // specks
      c.fillStyle = `rgba(${pick(['255, 250, 240', '236, 226, 214', '120, 104, 112'])}, ${rnd(.1, .55)})`;
      const r = rnd(.25, 1.1);
      c.beginPath();
      c.arc(rnd(0, N), rnd(0, N), r, 0, 7);
      c.fill();
    }
    c.lineWidth = .7;
    for (let i = 0; i < 34; i++) {    // threads and hairs
      const x = rnd(20, N - 20);
      const y = rnd(20, N - 20);
      c.strokeStyle = `rgba(246, 240, 232, ${rnd(.25, .6)})`;
      c.beginPath();
      c.moveTo(x, y);
      c.bezierCurveTo(x + rnd(-14, 14), y + rnd(-14, 14), x + rnd(-20, 20), y + rnd(-20, 20), x + rnd(-24, 24), y + rnd(-24, 24));
      c.stroke();
    }
    return (grime = e);
  }
  const brush = dot(96, [[0, 'rgba(0, 0, 0, .8)'], [.45, 'rgba(0, 0, 0, .5)'], [1, 'rgba(0, 0, 0, 0)']]);
  function dust(host, video, { light = false, no = 0 } = {}) {
    let cv, c, w, h, web;
    let gone = false;
    let timer = 0;
    let at = null;
    let specks = 0;
    const paint = () => {
      w = video.offsetWidth;
      h = video.offsetHeight;
      if (!w || !h) return;
      const b = host.getBoundingClientRect();
      const r = video.getBoundingClientRect();
      cv.style.cssText = `left:${r.left - b.left - host.clientLeft}px;top:${r.top - b.top - host.clientTop}px;width:${w}px;height:${h}px;border-radius:${getComputedStyle(video).borderRadius}`;
      c = canvas(cv, w, h, 1.5);
      if (!light) {
        c.fillStyle = c.createPattern(dusty(), 'repeat');
        c.save();
        c.translate(-hash(no) * 400, -hash(no + 9) * 400);
        c.fillRect(0, 0, w + 420, h + 420);
        c.restore();
        const g = c.createLinearGradient(0, h, 0, h * .55);      // it settles at the bottom
        g.addColorStop(0, 'rgba(214, 203, 194, .3)');
        g.addColorStop(1, 'rgba(214, 203, 194, 0)');
        c.fillStyle = g;
        c.fillRect(0, 0, w, h);
      }
      if (!web) return;
      const corner = (x, y, size, turn, flip) => {
        c.save();
        c.translate(x, y);
        c.rotate((turn * Math.PI) / 2);
        if (flip) c.transform(0, 1, 1, 0, 0, 0);
        c.shadowColor = 'rgba(30, 12, 42, .75)';
        c.shadowBlur = 3;
        c.shadowOffsetY = 1.5;
        c.globalAlpha = .95;
        c.drawImage(web, -3, -3, size, size);
        c.restore();
      };
      const s = Math.min(w, h) * (light ? .36 : 1);        // on a cover with words and a face: only small ones, in the empty corners
      const f = no % 2;
      if (f) corner(w, 0, s * .78, 1, 0); else corner(0, 0, s * .78, 0, 0);
      if (f) corner(0, h, s * .52, 3, 1); else corner(w, h, s * .52, 2, 0);
      if (!light) { if (f) corner(0, 0, s * .34, 0, 1); else corner(w, 0, s * .36, 1, 1); }
    };
    const clear = () => {
      if (gone) return;
      gone = true;
      clearTimeout(timer);
      cv?.classList.add('gone');
      setTimeout(() => { cv?.remove(); cv = null; }, 1800 / TEMPO + 100);
    };
    const wipe = (x, y) => {
      if (!c || !cv) return;
      const R = light ? 46 : Math.max(34, Math.min(w, h) * .15);
      const from = at || [x, y];
      const n = Math.max(1, Math.ceil(Math.hypot(x - from[0], y - from[1]) / (R * .22)));
      c.globalCompositeOperation = 'destination-out';
      for (let i = 1; i <= n; i++) c.drawImage(brush, lerp(from[0], x, i / n) - R, lerp(from[1], y, i / n) - R, R * 2, R * 2);
      c.globalCompositeOperation = 'source-over';
      at = [x, y];
      if (!still && !light && specks < 14 && Math.random() < .5) {          // a few motes come off and sink
        specks++;
        const m = add(host, 'hw-mote', `left:${cv.offsetLeft + x}px;top:${cv.offsetTop + y}px`);
        m.animate([{ opacity: 0, transform: 'translate(0, 0) scale(.6)' }, { opacity: .9, offset: .2 }, { opacity: 0, transform: `translate(${rnd(-34, 34)}px, ${rnd(50, 110)}px) scale(1)` }], { duration: rnd(1800, 3000) / TEMPO, easing: 'cubic-bezier(.2, .3, .6, 1)' }).finished.then(() => { m.remove(); specks--; }, () => {});
      }
    };
    const soon = (ms) => { if (!timer && !gone) timer = setTimeout(clear, ms); };
    async function sweep() {          // on a touch screen a hand you can't see does it
      if (gone || timer) return;
      timer = 1;
      if (still || !w) { clear(); return; }
      const T = 1500 / TEMPO;
      const t0 = performance.now();
      await new Promise((ok) => {
        const go = (now) => {
          const p = clamp((now - t0) / T);
          wipe(w * (.5 + .42 * Math.sin(p * 11)), h * (.08 + .84 * p));
          if (p < 1 && !gone) requestAnimationFrame(go); else ok();
        };
        requestAnimationFrame(go);
      });
      clear();
    }
    host.addEventListener('pointermove', (e) => {
      if (gone || !cv || e.pointerType !== 'mouse') return;
      const b = cv.getBoundingClientRect();
      if (!still) wipe(e.clientX - b.left, e.clientY - b.top);
      soon(still ? 0 : (light ? 500 : 1300) / EASY);
    }, { passive: true });
    host.addEventListener('pointerleave', () => { at = null; });
    host.addEventListener('pointerdown', () => soon(120), { passive: true });
    host.addEventListener('focusin', () => soon(150));
    $$('video', host).forEach((v) => v.addEventListener('play', () => { if (!v.muted || v === video) clear(); }));
    const near = new IntersectionObserver(([e]) => {
      if (!e.isIntersecting || gone) return;
      near.disconnect();
      if (!video.paused) { gone = true; return; }
      cv = add(host, 'hw-dust', '', 'canvas');
      paint();
      load('web').then((i) => { web = i; if (cv && !at) paint(); });
      onWidth(() => { if (cv) paint(); });
      if (!fine) {
        const io = new IntersectionObserver(([v]) => { if (v.isIntersecting) { io.disconnect(); sleep(1300 / EASY).then(sweep); } }, { threshold: .55 });
        io.observe(host);
      }
    }, { rootMargin: '260px 0px' });
    near.observe(host);
  }
  dust($('.hero-reel'), reel, { no: 0 });
  $$('.grid .card').forEach((card, i) => { const v = $('video', card); if (v) dust(card, v, { no: i + 1 }); });
  [['.intro-vid', 3], ['.film-box', 7]].forEach(([sel, no]) => { const e = $(sel); const v = e && $(':scope > video', e); if (v) dust(e, v, { light: true, no }); });
  $$('.card.more, .brief').forEach((e) => add(e, 'hw-web'));

  // ---------- The ads: a cold breath behind the row ----------
  const rows = $$('.rk-row');
  rows.forEach((row) => { const w = add(row, 'hw-wisp'); [0, 1].forEach(() => add(add(w, '', '', 'i'), '', '', 'b')); });
  follow(rows);

  // ---------- What stands in every scene ----------
  const land = (s, id, up, cls = '', flip = '') => s.duo(id, { w: Math.max(s.w, 1500 * s.u) / s.u, cls: `hw-land ${cls}`, css: `transform:translateX(-50%)${flip};bottom:${up}px` });
  const fog = (s, css, cls = '') => s.add(`hw-fog ${cls}`, css);

  // Crossing the sky on a broom
  function witch(s, w, y) {
    const e = s.add('', `left:0;top:${y}px;opacity:0`);
    const bob = add(e, 'hw-bob', 'position:static');
    pic(bob, 'witch', { w: w / s.u, fps: 11 });
    return async () => {
      e.style.opacity = 1;
      await s.run(e, [{ transform: `translate(${-w - 30}px, 22px)` }, { transform: `translate(${s.w * .5 - w * .5}px, -6px)`, offset: .5 }, { transform: `translate(${s.w + 20}px, 18px)` }], { ms: 9000 + s.w * 11 });
    };
  }

  // ---------- 1. The graveyard of bad ads ----------
  scene('#work', (s) => {
    const U = s.u;
    const m = Math.max((s.h * (s.phone ? .93 : .98)) / 4.48, s.w / 21);
    const X = (x) => s.w / 2 + x * m;                  // m: one step of the 3D world in pixels, so things keep their place at any width
    const moon = 1.95 * m;
    pic(s.add('hw-sky', `left:${X(-.2) - moon / 2}px;top:${Math.max(s.phone ? 16 : 34, moon * .21)}px`), 'moon', { w: moon / U });
    land(s, 'wood', .66 * m, 'hw-far');
    const fly = witch(s, (s.phone ? 1.9 : 2.5) * m, s.phone ? 8 : 12);
    fog(s, `bottom:${.5 * m}px;--tall:${1.9 * m}px;--pace:150s`, 'back');
    const g = s.add('hw-ghost', `left:0;bottom:${1.35 * m}px;opacity:0`);
    const gp = pic(add(g, 'hw-bob', 'position:static'), 'ghost', { w: (1.15 * m) / U, fps: 9 });
    s.duo('yard', { w: (21 * m) / U, cls: 'hw-land', css: 'transform:translateX(-50%)' });
    // the hand, in the free place between two stones
    const hw = .92 * m;
    const hx = X(.02);
    const ground = .8 * m;
    const grave = s.add('hw-grave', `left:${hx - hw / 2}px;bottom:${ground}px;width:${hw}px;height:${(hw * 460) / 320}px`);
    const hand = pic(grave, 'hand', { w: hw / U, fps: 10, css: 'transform:translateY(101%)' });
    s.duo('mound', { w: (1.12 * m) / U, css: `left:${hx - .56 * m}px;bottom:${ground - .24 * m}px` });
    if (!still) {                   // the biggest lanterns breathe
      [[-3.75, .32, 1.3], [3.4, .33, 1.4]].forEach(([x, z, d], i) => {
        const e = s.add('hw-ember', `left:${X(x) - (d * m) / 2}px;bottom:${(z + .9) * m - (d * m) / 2}px;width:${d * m}px;height:${d * m}px`);
        s.go(e, [{ opacity: .3 }, { opacity: .8 }, { opacity: .45 }, { opacity: .9 }, { opacity: .3 }], { ms: 4200 + i * 900, loop: Infinity });
      });
    }
    fog(s, `bottom:0;--tall:${1.05 * m}px;--pace:100s`);
    if (still) {
      hand.style.transform = 'translateY(4%)';
      g.style.cssText += `;opacity:.8;transform:translateX(${X(s.phone ? -2.9 : 3.9)}px)`;
      return null;
    }
    const wave = async () => {
      for (;;) {
        await s.wait(2600);
        await s.run(hand, [{ transform: 'translateY(101%)' }, { transform: 'translateY(66%)', offset: .3, easing: 'ease-in-out' }, { transform: 'translateY(70%)', offset: .5, easing: 'ease-in-out' }, { transform: 'translateY(4%)' }], { ms: 6400 });
        await s.wait(9000);
        await s.run(hand, [{ transform: 'translateY(4%)' }, { transform: 'translateY(101%)' }], { ms: 3600, ease: 'ease-in' });
        await s.wait(9000);
      }
    };
    const haunt = async () => {
      const w = 1.15 * m;
      const places = s.phone ? [[-1.6, .1], [.5, 1.9]] : [[2.6, 5.4], [-1.2, .9], [-7.2, -4.4]];
      for (let i = 0; ; i++) {
        const [a, b] = places[i % places.length];
        const [from, to] = i % 2 ? [b, a] : [a, b];
        gp.style.transform = i % 2 ? 'scaleX(-1)' : '';
        await s.run(g, [{ opacity: 0, transform: `translate(${X(from) - w / 2}px, ${.35 * m}px)` }, { opacity: 1, offset: .25 }, { opacity: 1, offset: .75 }, { opacity: 0, transform: `translate(${X(to) - w / 2}px, 0)` }], { ms: 17000 });
        await s.wait(4000);
      }
    };
    const skies = async () => { for (;;) { await fly(); await s.wait(11000); } };
    return () => { wave(); haunt(); skies(); };
  });

  // ---------- 2. The kitchen: what a good ad is made of goes in, and an ad comes out ----------
  scene('#formats', (s) => {
    const U = s.u;
    const m = (s.h * .92) / 2.72;                      // the cook's picture is 2.67 steps high
    const mid = s.w / 2 + (s.phone ? 10 * U : 0);
    const cw = 2.5 * m;
    const left = mid - cw / 2;
    const top = s.h - 1.0667 * cw - 20 * U;
    land(s, 'wood', 34 * U, 'hw-far hw-faint');
    land(s, 'earth', 0);
    fog(s, `bottom:${34 * U}px;--tall:${170 * U}px;--pace:120s`, 'back');
    const at = (x, y, w) => `left:${left + x * cw - w / 2}px;top:${top + y * cw - w / 2}px;width:${w}px;height:${w}px`;
    const PX = .54;                                     // the middle of the pot, and its mouth, in the picture
    const PY = .53;
    const glow = s.add('hw-glow', at(PX, PY - .05, cw * .95));
    s.add('hw-shadow', `left:${left + .1 * cw}px;bottom:${20 * U}px;width:${cw * .86}px;height:${34 * U}px`);
    pic(s.el, 'cook', { w: cw / U, fps: 9, css: `left:${left}px;top:${top}px` });
    pic(s.el, 'pot', { w: cw / U, css: `left:${left}px;top:${top}px` });
    const inside = s.add('hw-brew', `left:0;right:0;top:0;height:${top + PY * cw}px`);    // ends at the brew: what is lower is under it
    pic(s.el, 'fire', { w: (cw * .56) / U, fps: 9, css: `left:${left + (PX - .28) * cw}px;top:${top + .728 * cw}px` });
    const front = s.add('', 'inset:0');
    pic(s.el, 'cat', { w: 118, fps: 7, css: `left:${mid - cw * .5 - (s.phone ? 104 : 140) * U}px;bottom:${36 * U}px` });
    fog(s, `bottom:0;--tall:${84 * U}px;--pace:90s`);
    const pw = .235 * cw;
    const phone = pic(inside, 'phone', { w: pw / U, css: `position:absolute;left:${left + PX * cw - pw / 2}px;top:${top + PY * cw - pw}px;opacity:0` });
    if (still) {
      phone.style.opacity = 1;
      phone.style.transform = `translateY(${-.17 * cw}px)`;
      return null;
    }
    // bubbles and steam off the brew
    const puff = (big) => {
      const w = (big ? rnd(46, 74) : rnd(26, 44)) * U;
      const e = add(front, 'hw-steam', `${at(PX + rnd(-.14, .14), PY - .03, w)};position:absolute`);
      s.run(e, [{ opacity: 0, transform: 'scale(.5)' }, { opacity: .9, offset: .25 }, { opacity: 0, transform: `translate(${rnd(-26, 26) * U}px, ${rnd(-130, -80) * U}px) scale(${big ? 2.4 : 1.8})` }], { ms: rnd(3600, 5200), ease: 'ease-out' }).then(() => e.remove());
    };
    const pop = () => {
      const w = rnd(9, 19);
      const e = pic(front, 'bubble', { w, css: `position:absolute;left:${left + (PX + rnd(-.15, .15)) * cw}px;top:${top + (PY - .03) * cw}px` });
      s.run(e, [{ opacity: 0, transform: 'scale(.2)' }, { opacity: 1, transform: 'translateY(-3px) scale(1)', offset: .25 }, { opacity: 1, offset: .85 }, { opacity: 0, transform: `translate(${rnd(-16, 16) * U}px, ${rnd(-96, -50) * U}px) scale(1.25)` }], { ms: rnd(3200, 5000), ease: 'ease-out' }).then(() => e.remove());
    };
    const simmer = async () => { for (let i = 0; ; i++) { pop(); if (i % 3 === 0) puff(false); await s.wait(rnd(900, 1700)); } };
    // the ghost brings one thing at a time
    const gw = 104 * U;
    const bw = 58 * U;
    const carrier = s.add('hw-ghost', 'left:0;top:0;opacity:0');
    const gb = add(carrier, 'hw-bob', 'position:static');
    pic(gb, 'ghost', { w: gw / U, fps: 9, css: 'transform:scaleX(-1)' });          // it looks where it goes
    const things = [1, 0, 2, 3];                       // script, hook, clapperboard, microphone
    const bring = async (i) => {
      const from = s.w * .5 + Math.min(s.w * .5, 620 * U);
      const x = left + PX * cw + bw * .75;
      const y = top + rnd(-.01, .06) * cw;
      const item = pic(gb, 'bits', { w: bw / U, css: `position:absolute;left:${-bw * .5}px;top:${gw * .52}px` });
      frame(item, things[i], 4);
      await s.run(carrier, [{ opacity: 0, transform: `translate(${from}px, ${y + 70 * U}px)` }, { opacity: 1, offset: .25 }, { opacity: 1, transform: `translate(${x}px, ${y}px)` }], { ms: 8200, ease: 'cubic-bezier(.3, .1, .3, 1)' });
      await s.wait(500);
      const a = item.getBoundingClientRect();
      const b = s.el.getBoundingClientRect();
      inside.append(item);
      item.style.left = `${a.left - b.left}px`;
      item.style.top = `${a.top - b.top}px`;
      const dx = left + PX * cw - (a.left - b.left) - bw / 2;
      const dy = top + (PY + .02) * cw - (a.top - b.top);
      s.run(carrier, [{ opacity: 1, transform: `translate(${x}px, ${y}px)` }, { opacity: 1, offset: .5 }, { opacity: 0, transform: `translate(${from}px, ${y - 40 * U}px)` }], { ms: 6400, ease: 'cubic-bezier(.5, 0, .7, .6)' });
      await s.run(item, [{ transform: 'translate(0, 0)' }, { transform: `translate(${dx * .7}px, ${-22 * U}px) rotate(-40deg)`, offset: .42, easing: 'ease-in' }, { transform: `translate(${dx}px, ${dy}px) rotate(-120deg)` }], { ms: 2000, ease: 'ease-out' });
      item.remove();
      puff(true);
      puff(false);
      pop();
      pop();
      s.go(glow, [{ opacity: .75 }, { opacity: 1, transform: 'scale(1.14)', offset: .3 }, { opacity: .75 }], { ms: 2600 });
      await s.wait(3600);
    };
    const serve = async () => {
      for (let i = 0; i < 4; i++) { puff(true); await s.wait(380); }
      const up = -.235 * cw;
      s.go(phone, [{ opacity: 0, transform: `translateY(${.1 * cw}px) rotate(-8deg) scale(.7)` }, { opacity: 1, transform: `translateY(${.03 * cw}px) rotate(-5deg) scale(.8)`, offset: .25 }, { opacity: 1, transform: `translateY(${up}px) rotate(3deg)` }], { ms: 3800, ease: 'cubic-bezier(.3, .1, .3, 1)' });
      await s.wait(1700);
      for (let i = 0; i < 10; i++) {
        const e = add(front, 'hw-spark', `position:absolute;left:${left + PX * cw}px;top:${top + (PY - .27) * cw}px`);
        const a = -Math.PI * (i + .5) / 10;
        const r = rnd(80, 128) * U;
        s.run(e, [{ opacity: 0, transform: 'scale(.4)' }, { opacity: 1, transform: `translate(${Math.cos(a) * r * .7}px, ${Math.sin(a) * r * .6}px)`, offset: .4 }, { opacity: 0, transform: `translate(${Math.cos(a) * r}px, ${Math.sin(a) * r * .5 + 34 * U}px) scale(.5)` }], { ms: rnd(2400, 3600), ease: 'ease-out' }).then(() => e.remove());
      }
      await s.wait(2200);
      await s.run(phone, [{ transform: `translateY(${up}px) rotate(3deg)` }, { transform: `translateY(${up - 7 * U}px) rotate(-3deg)` }, { transform: `translateY(${up}px) rotate(3deg)` }], { ms: 5600, ease: 'ease-in-out' });
      await s.run(phone, [{ opacity: 1, transform: `translateY(${up}px) rotate(3deg)` }, { opacity: 0, transform: `translateY(${up - 46 * U}px) rotate(6deg) scale(.9)` }], { ms: 2600, ease: 'ease-in' });
    };
    return async () => {
      simmer();
      await s.wait(900);
      for (;;) {
        for (let i = 0; i < 4; i++) await bring(i);
        await serve();
        await s.wait(5000);
      }
    };
  });

  // ---------- 3. Somebody is home: the lights go on one by one, and the bats leave ----------
  const ROOMS = [[35.3, 72.8], [66.8, 65.3], [46.7, 59.4], [57.3, 59], [67.1, 45.2], [51.1, 44.2]];
  scene('#contact', (s) => {
    const U = s.u;
    const hh = s.h * (s.phone ? .96 : .985);
    const hw = (hh * 1040) / 740;
    const left = s.w / 2 - hw / 2;
    const moon = .4 * hw;
    pic(s.add('hw-sky', `left:${left + hw * .03}px;top:${Math.max(30 * U, moon * .21)}px`), 'moon', { w: moon / U });
    land(s, 'wood', 26 * U, 'hw-far', ' scaleX(-1)');
    land(s, 'earth', 0);
    fog(s, `bottom:${40 * U}px;--tall:${170 * U}px;--pace:140s`, 'back');
    const home = s.add('hw-home', `left:${left}px;bottom:0;width:${hw}px;height:${hh}px`);
    duo(home, 'manor', { w: hw / U });
    const R = .17;                                     // a round piece of the lit picture for each window
    const rooms = ROOMS.map(([x, y]) => {
      const d = hw * R;
      const r = add(home, 'hw-room', `left:${(x / 100) * hw - d / 2}px;top:${(y / 100) * hh - d / 2}px;width:${d}px;height:${d}px`);
      ['day', 'night'].forEach((n) => pic(r, `manor-${n}-lit`, { w: hw / U, cls: `sn-${n}`, css: `position:absolute;left:${d / 2 - (x / 100) * hw}px;top:${d / 2 - (y / 100) * hh}px` }));
      return r;
    });
    const sky = s.add('', 'inset:0');
    fog(s, `bottom:0;--tall:${92 * U}px;--pace:95s`);
    if (still) { rooms.forEach((r) => r.classList.add('lit')); return null; }
    const leave = (i) => {
      const w = rnd(44, 78) * U;
      const x = left + hw * .69;
      const y = s.h - hh * .72;
      const e = pic(sky, 'bat', { w: w / U, fps: 13, least: .28, phase: Math.random(), css: `position:absolute;left:${x - w / 2}px;top:${y}px;opacity:0` });
      const side = i % 3 === 1 ? -1 : 1;
      const far = side * (s.w / 2 + 90 * U);
      s.run(e, [{ opacity: 0, transform: 'scale(.15)' }, { opacity: 1, transform: `translate(${side * 40 * U}px, ${-24 * U}px) scale(.45)`, offset: .14 }, { transform: `translate(${far * .4}px, ${rnd(-70, -20) * U}px) scale(.85)`, offset: .5 }, { opacity: 1, transform: `translate(${far}px, ${rnd(-90, 10) * U}px) scale(1.1)` }], { ms: rnd(9000, 13000), ease: 'cubic-bezier(.4, .1, .7, .8)' }).then(() => e.remove());
    };
    return async () => {
      for (;;) {
        for (const r of rooms) { await s.wait(rnd(900, 1500)); r.classList.add('lit'); }
        await s.wait(1200);
        for (let i = 0; i < 6; i++) { leave(i); await s.wait(rnd(700, 1500)); }
        await s.wait(24000);
        for (const r of [...rooms].reverse()) { r.classList.remove('lit'); await s.wait(rnd(500, 1100)); }
        await s.wait(5000);
      }
    };
  });

  // ---------- The air: a little dust, and dry leaves down the sides ----------
  const mote = dot(16, [[0, 'rgba(255, 244, 224, .95)'], [.4, 'rgba(236, 214, 196, .5)'], [1, 'rgba(236, 214, 196, 0)']]);
  const moteDay = dot(16, [[0, 'rgba(116, 84, 128, .8)'], [.4, 'rgba(136, 104, 146, .4)'], [1, 'rgba(136, 104, 146, 0)']]);
  air({
    count: (w, h) => Math.min(26, (w * h) / 52000),
    make: (w, h) => ({ x: rnd(0, w), y: rnd(0, h), z: rnd(.1, .5), r: rnd(1.4, 3), a: rnd(0, 6.3) }),
    move: (p, dt, t, w, h) => { p.x += (Math.sin(t * .16 + p.a) * 5 + 2) * dt; p.y += (Math.cos(t * .13 + p.a * 2) * 4 - 2) * dt; wrap(p, w, h); },
    draw: (c, p, t) => { c.globalAlpha = (isDark() ? .34 : .3) * (.6 + .4 * Math.sin(t * .5 + p.a)); c.drawImage(isDark() ? mote : moteDay, p.x - p.r, p.y - p.r, p.r * 2, p.r * 2); },
  });
  const LEAF = [['#e2701a', '#a8430c'], ['#c9511a', '#8a2f0c'], ['#e59a2a', '#b06a12'], ['#8a5a9a', '#5c3570']];
  air({
    aside: true,
    count: () => 9,
    make: (w, h, first) => ({ x: rnd(0, w), y: first ? rnd(0, h) : -20, z: rnd(.3, .7), s: rnd(6, 10), a: rnd(0, 6.3), v: rnd(13, 24), col: pick(LEAF) }),
    move: (p, dt, t, w, h) => { p.a += dt * .5; p.x += Math.sin(t * .45 + p.v) * 13 * dt; p.y += p.v * dt * (1 + .4 * Math.sin(p.a * 2)); return p.y < h + 30 && p.y > -400; },
    draw: (c, p) => {
      c.save();
      c.translate(p.x, p.y);
      c.rotate(Math.sin(p.a) * 1.1);
      c.scale(.35 + .65 * Math.abs(Math.cos(p.a * 1.3)), 1);
      c.globalAlpha = .85;
      const g = c.createLinearGradient(-p.s, 0, p.s, 0);
      g.addColorStop(0, p.col[0]);
      g.addColorStop(1, p.col[1]);
      c.fillStyle = g;
      c.beginPath();
      c.moveTo(0, -p.s * 1.3);
      c.bezierCurveTo(p.s, -p.s * .7, p.s * .8, p.s * .5, 0, p.s * 1.2);
      c.bezierCurveTo(-p.s * .8, p.s * .5, -p.s, -p.s * .7, 0, -p.s * 1.3);
      c.fill();
      c.strokeStyle = 'rgba(60, 20, 10, .45)';
      c.lineWidth = .8;
      c.beginPath();
      c.moveTo(0, -p.s * 1.1);
      c.lineTo(0, p.s * 1.7);
      c.stroke();
      c.restore();
    },
  });
}
