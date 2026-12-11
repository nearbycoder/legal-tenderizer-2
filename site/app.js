// Fill this in when the game is on the App Store, e.g. 'https://apps.apple.com/app/id0000000000'.
// Until then the iPhone & iPad card says "Coming soon to the App Store".
const APP_STORE = '';

const $ = id => document.getElementById(id), still = matchMedia('(prefers-reduced-motion: reduce)').matches, rnd = (a, b) => a + Math.random() * (b - a);

// ---------------- Cash on the counter. Click a bundle to throw it into GUSZILLA's mouth.
const cash = $('cash'), gus = $('gus'), TOTAL = 3_960_400_000_000;
let left = TOTAL;
try { left = TOTAL - Math.max(0, Math.floor(+localStorage.bundlesThrown || 0)); } catch {}
const count = () => { $('left').textContent = left.toLocaleString('en-US'); };
count();
const SAY = [
  [1, 'bundles to go. Throw Gus one.'],
  [2, 'bundles to go. Gus would like two years of dinner.'],
  [6, 'bundles to go. Gus feels like a restaurant.'],
  [12, 'bundles to go. The game has a bulldozer.'],
  [20, 'bundles to go. And a giant claw.'],
  [30, 'bundles to go. And a crew who work while you sleep.'],
  [45, 'bundles to go. At this rate you’ll finish in about 125,000 years.'],
  [Infinity, 'bundles to go. Honestly, download the game.'],
];

// Where his mouth is on the screen: the shredder rollers sit about 74% of the way down the picture.
function mouth() {
  const r = gus.getBoundingClientRect();
  return [r.left + r.width / 2, r.top + r.height * .74, r.width / 600];
}
function shreds(x, y, k) {
  for (let i = 0; i < 18; i++) {
    const s = document.createElement('i'), a = rnd(0, Math.PI * 2), v = rnd(60, 190) * k, spin = rnd(-600, 600);
    s.className = 'shred';
    s.style.background = ['#8fce4a', '#6fb436', '#b7e67a', '#fff0cf'][i % 4];
    document.body.append(s);
    const at = t => `translate(${x + Math.cos(a) * v * t * 1.6}px, ${y + Math.sin(a) * v * t + 420 * k * t * t}px) rotate(${spin * t}deg)`;
    s.animate([0, .25, .5, .75, 1].map(t => ({ transform: at(t), opacity: t < .7 ? 1 : 0 })), { duration: rnd(700, 1200) }).finished.then(() => s.remove());
  }
}
function feed(b) {
  if (b.classList.contains('gone')) return;
  const r = b.getBoundingClientRect(), [x, y, k] = mouth(), f = document.createElement('div');
  const x0 = r.left + r.width / 2, y0 = r.top + r.height / 2, spin = rnd(-300, 300);
  f.className = 'flying';
  f.style.cssText = `width:${r.width}px;height:${r.height}px;background-image:${b.style.backgroundImage}`;
  document.body.append(f);
  b.classList.add('gone');
  b.classList.remove('new');
  const at = t => `translate(${x0 + (x - x0) * t - r.width / 2}px, ${y0 + (y - y0) * t - 520 * k * t * (1 - t) - r.height / 2}px) rotate(${spin * t}deg) scale(${1 - .6 * t})`;
  f.animate(Array.from({ length: 13 }, (_, i) => ({ transform: at(i / 12) })), { duration: still ? 1 : 620 }).finished.then(() => {
    f.remove();
    if (!still) {
      shreds(x, y, k);
      gus.classList.remove('chomp'); void gus.offsetWidth; gus.classList.add('chomp');
    }
    left--;
    count();
    const n = TOTAL - left;
    $('say').textContent = SAY.find(([upTo]) => n < upTo)[1];
    try { localStorage.bundlesThrown = TOTAL - left; } catch {}
  });
  setTimeout(() => { b.classList.remove('gone'); b.classList.add('new'); }, rnd(2600, 5000));
}
function stack() {
  const w = Math.max(80, Math.min(180, innerWidth * .12)), rows = innerWidth < 640 ? [2, 1] : [3, 2, 1], all = [];
  for (const side of [-1, 1])
    rows.forEach((n, y) => {
      for (let i = 0; i < n; i++) {
        const b = document.createElement('button'), x = (i + .5 + y * .42) * w * .92 - w * .12;
        b.type = 'button';
        b.className = 'bundle';
        b.setAttribute('aria-label', 'Throw a bundle to Gus');
        b.tabIndex = -1;
        b.style.cssText = `--w:${w}px;left:${side < 0 ? x : innerWidth - x}px;bottom:${y * w * .27 - w * .1}px;background-image:url(img/cash${(i + y + (side > 0)) % 3}.webp)`;
        b.onclick = () => feed(b);
        all.push(b);
      }
    });
  cash.replaceChildren(...all);
}
stack();
let wide = innerWidth;
addEventListener('resize', () => { if (innerWidth !== wide) { wide = innerWidth; stack(); } });

// A few bills drifting down behind the gang.
if (!still) {
  const rain = document.createElement('div');
  rain.className = 'rain';
  rain.setAttribute('aria-hidden', 'true');
  for (let i = 0; i < 14; i++) {
    const b = document.createElement('i');
    b.style.cssText = `left:${rnd(0, 100)}%;--dx:${rnd(-80, 80)}px;--r:${rnd(-540, 540)}deg;animation-duration:${rnd(9, 18)}s;animation-delay:${-rnd(0, 18)}s;scale:${rnd(.6, 1.2)}`;
    rain.append(b);
  }
  $('stage').prepend(rain);
}

// ---------------- Wing clips load and play only while they're on screen. Until a clip exists, its still stays up.
const seen = new IntersectionObserver(l => l.forEach(({ target: v, isIntersecting: on }) => {
  v.closest('.wing')?.classList.toggle('lit', on);
  if (v.dataset.none) return;
  if (on && !v.src) {
    v.addEventListener('error', () => { v.dataset.none = 1; v.removeAttribute('src'); v.load(); }, { once: true });
    v.src = v.dataset.src;
  }
  if (on && !still) v.play().catch(() => {}); else v.pause();
}), { rootMargin: '120px' });
document.querySelectorAll('.wing video').forEach(v => seen.observe(v));

// ---------------- Stills for the videos load once they're close, not with the page.
const near = new IntersectionObserver(l => l.forEach(({ target: v, isIntersecting: on }) => { if (on) { v.poster = v.dataset.poster; near.unobserve(v); } }), { rootMargin: '800px 0px' });
document.querySelectorAll('video[data-poster]').forEach(v => near.observe(v));

// ---------------- The cast pull another face when you poke them.
document.querySelectorAll('.face img[data-alt]').forEach(img => {
  const a = img.getAttribute('src'), b = img.dataset.alt, btn = img.parentElement;
  const swap = to => { if (img.getAttribute('src') !== to) img.src = to; };
  btn.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') swap(b); });
  btn.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') swap(a); });
  btn.addEventListener('click', () => {
    swap(img.getAttribute('src') === a ? b : a);
    btn.classList.remove('pop'); void btn.offsetWidth; btn.classList.add('pop');
  });
  btn.addEventListener('pointerenter', () => { new Image().src = b; }, { once: true });
});

// ---------------- The ledger counts up the first time you see it.
const tally = new IntersectionObserver(l => l.forEach(({ target: el, isIntersecting: on }) => {
  if (!on) return;
  tally.unobserve(el);
  if (still) return;
  const to = +el.dataset.to, dp = +(el.dataset.dp || 0), t0 = performance.now(), ms = 1100;
  const tick = t => {
    const k = Math.min(1, (t - t0) / ms), e = 1 - (1 - k) ** 3;
    el.textContent = (to * e).toFixed(dp);
    if (k < 1) requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}), { threshold: .6 });
document.querySelectorAll('[data-to]').forEach(el => tally.observe(el));

// ---------------- The game, in the page.
$('start').onclick = () => {
  if (matchMedia('(pointer: coarse)').matches || /Xbox/.test(navigator.userAgent)) return location.assign('play/'); // phones, tablets and consoles need the whole screen
  const f = Object.assign(document.createElement('iframe'), { src: 'play/', title: 'Legal Tenderizer 2', allow: 'fullscreen; gamepad; autoplay' });
  $('screen').replaceChildren(f);
  const b = Object.assign(document.createElement('button'), { className: 'btn quiet full', textContent: 'Full screen', type: 'button' });
  b.onclick = () => { f.requestFullscreen?.(); f.focus(); };
  if (f.requestFullscreen) $('screen').after(b);
  $('screen').scrollIntoView({ block: 'center' });
  f.onload = () => f.focus();
};

// ---------------- Point at the right download.
const ios = $('ios').querySelector('.btn');
if (APP_STORE) {
  ios.href = APP_STORE;
  ios.textContent = 'Get it on the App Store';
  ios.removeAttribute('aria-disabled');
  $('ios').classList.remove('soon');
} else ios.addEventListener('click', e => e.preventDefault());

const u = navigator.userAgent, ipad = /Macintosh/.test(u) && navigator.maxTouchPoints > 1;
const os = /Xbox/.test(u) ? 'xbox' : /Android/i.test(u) ? 'android' : /iPhone|iPad|iPod/.test(u) || ipad ? 'ios' : /Windows/.test(u) ? 'windows' : /Macintosh/.test(u) ? 'mac' : /Linux/.test(u) ? 'linux' : '';
if (os === 'xbox') { $('get').textContent = 'Play now'; $('get').href = 'play/'; }   // the console runs the web version
const mine = document.querySelector(`[data-os="${os}"]`);
if (mine) {
  mine.classList.add('mine');
  const a = mine.querySelector('.btn');
  if (os === 'ios' && !APP_STORE) {
    $('get').textContent = 'Play in Safari';           // nothing to download yet, so send them to the web version
    $('get').href = '#play';
    $('get').nextElementSibling.textContent = 'Coming soon to the App Store';
    $('get').nextElementSibling.href = '#download';
  } else {
    $('get').href = a.href;
    $('get').textContent = a.textContent;
  }
  if (os === 'android') $('droiddeck').classList.add('mine');
}

// ---------------- One-tap copy for DroidDeck's Add -> GitHub flow.
document.querySelectorAll('[data-copy]').forEach(btn => {
  const label = btn.textContent;
  btn.addEventListener('click', () => {
    const text = btn.dataset.copy;
    const done = () => {
      btn.textContent = 'Copied ' + text;
      btn.classList.add('copied');
      clearTimeout(btn._t);
      btn._t = setTimeout(() => { btn.textContent = label; btn.classList.remove('copied'); }, 2400);
    };
    const fallback = () => {
      const ta = Object.assign(document.createElement('textarea'), { value: text, style: 'position:fixed;opacity:0' });
      document.body.append(ta); ta.select(); try { document.execCommand('copy'); } catch {} ta.remove(); done();
    };
    if (navigator.clipboard?.writeText) navigator.clipboard.writeText(text).then(done, fallback);
    else fallback();
  });
});
