import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { SplitText } from 'gsap/SplitText';
import Lenis from 'lenis';
gsap.registerPlugin(ScrollTrigger, SplitText);

const d = document, root = d.documentElement;
root.classList.add('js');
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const finePointer = matchMedia('(pointer: fine)').matches;
const $ = (s, c = d) => c.querySelector(s), $$ = (s, c = d) => [...c.querySelectorAll(s)];

/* ---------- header / menu ---------- */
const hdr = $('.hdr'), mb = $('.menu-btn');
if (hdr && mb) {
  mb.addEventListener('click', () => { const o = hdr.classList.toggle('open'); mb.setAttribute('aria-expanded', o); });
  d.addEventListener('keydown', e => { if (e.key === 'Escape' && hdr.classList.contains('open')) { hdr.classList.remove('open'); mb.setAttribute('aria-expanded', 'false'); mb.focus(); } });
}

/* ---------- forms stay unwired ---------- */
$$('form[data-preview]').forEach(f => f.addEventListener('submit', e => {
  e.preventDefault(); if (!f.reportValidity()) return; const s = $('.form-status', f);
  if (s) { s.hidden = false; s.textContent = 'Preview build: this form is not connected yet, so nothing was sent. On the live site it will go to the team, who reply within 24 hours.'; s.focus(); }
}));

/* ---------- FAQ: animated accordion (native details, keyboard friendly) ---------- */
$$('.faq-list details').forEach(det => {
  const sum = $('summary', det), body = $('.ans', det);
  sum.addEventListener('click', e => {
    if (reduced) return; e.preventDefault();
    if (det.open) {
      const h = body.offsetHeight;
      const an = body.animate([{ height: h + 'px', opacity: 1 }, { height: '0px', opacity: 0 }], { duration: 260, easing: 'cubic-bezier(.22,1,.36,1)' }); const tok = det._t = (det._t || 0) + 1; const done = () => { if (det._t === tok) det.open = false; }; an.onfinish = done; setTimeout(() => { if (det._t === tok && det.open) { an.cancel(); done(); } }, 320);
    } else {
      det._t = (det._t || 0) + 1; det.open = true; const h = body.offsetHeight;
      body.animate([{ height: '0px', opacity: 0 }, { height: h + 'px', opacity: 1 }], { duration: 360, easing: 'cubic-bezier(.22,1,.36,1)' });
    }
  });
});

/* ---------- quiz ---------- */
$$('[data-quiz]').forEach(q => {
  const steps = $$('.q-step', q), bar = $('.q-bar i', q), count = $('.q-count', q), back = $('.q-back', q), res = $('.q-result', q);
  let i = 0;
  const show = (n, focus = true) => { i = n; steps.forEach((s, k) => { s.hidden = k !== n; }); res.hidden = true; back.hidden = n === 0;
    bar.style.transform = `scaleX(${n / steps.length})`; count.textContent = `Question ${n + 1} of ${steps.length}`;
    const first = $('input:checked', steps[n]) || $('input', steps[n]); if (focus && first) first.focus({ preventScroll: true }); };
  const next = k => setTimeout(() => k < steps.length - 1 ? show(k + 1) : finish(), 220);
  let viaArrow = false;
  q.addEventListener('keydown', e => { if (/^Arrow/.test(e.key)) viaArrow = true;
    if (e.key === 'Enter' && e.target.matches('input[type=radio]')) { e.preventDefault(); if (!e.target.checked) e.target.checked = true; next(steps.indexOf(e.target.closest('.q-step'))); } });
  // pointer, tap, or Space answers and advances; arrow keys only move the choice (Enter confirms)
  steps.forEach((s, k) => $$('input', s).forEach(inp => inp.addEventListener('change', () => { if (viaArrow) { viaArrow = false; return; } next(k); })));
  back.addEventListener('click', () => show(Math.max(0, i - 1)));
  $('.q-restart', q).addEventListener('click', () => { $$('input', q).forEach(x => { x.checked = false; }); show(0); });
  function finish() {
    let ok = 0, scored = 0; const recs = new Set();
    steps.forEach(s => { const v = ($('input:checked', s) || {}).value; const good = s.dataset.good; const svc = s.dataset.svc;
      if (s.dataset.score !== 'no') { scored++; if (v === good) ok++; else if (svc) recs.add(svc); }
      else if (v === 'yes' && svc) recs.add(svc); });
    steps.forEach(s => { s.hidden = true; }); back.hidden = true; res.hidden = false;
    bar.style.transform = 'scaleX(1)'; count.textContent = 'Your result';
    $('.q-score', q).textContent = `${ok} of ${scored}`;
    const ring = $('.q-ring circle.on', q); const C = 2 * Math.PI * 52; ring.style.strokeDasharray = C; ring.style.strokeDashoffset = C * (1 - ok / scored);
    const list = $('.q-recs', q); list.innerHTML = '';
    const map = JSON.parse(q.dataset.services);
    if (!recs.size) list.innerHTML = '<li>Your answers cover the basics. The free audit checks the details you cannot see from the dashboard, like citations and competitors in the 3-pack.</li>';
    // verify + tour point at the same service page: list each service once
    const seen = new Set();
    recs.forEach(k => { const s = map[k]; if (!s || seen.has(s.url)) return; seen.add(s.url); const li = d.createElement('li'); li.innerHTML = `<a href="${s.url}">${s.name}</a><span>${s.why}</span>`; list.appendChild(li); });
    $('.q-headline', q).textContent = ok === scored ? 'Strong foundation' : ok >= scored - 2 ? 'A few gaps worth fixing' : 'Your profile needs attention';
    const cta = $('.q-actions a.btn-primary', q);
    if (cta) {
      const url = new URL('/request-your-free-gbp-audit/', location.origin);
      const flags = [...recs].join(',');
      url.searchParams.set('score', String(ok));          // healthy checks
      url.searchParams.set('of', String(scored));
      url.searchParams.set('flagged', String(recs.size)); // priority areas listed in the banner
      if (flags) url.searchParams.set('flags', flags);
      cta.href = url.pathname + url.search;
    }
    res.focus();
  }
  show(0, false);
});

/* ---------- quiz result -> free audit prefill ---------- */
(function () {
  const box = $('#quiz-prefill');
  if (!box) return;
  const params = new URLSearchParams(location.search);
  if (!params.has('score') && !params.has('flags') && !params.has('flagged')) return;
  const flags = (params.get('flags') || '').split(',').map(s => s.trim()).filter(Boolean);
  const score = (params.get('score') || '').replace(/[^0-9]/g, '');
  const of = (params.get('of') || '').replace(/[^0-9]/g, '');
  const n = flags.length;
  const names = {
    verify: 'Verification / new location',
    suspend: 'Suspension / Stay Verified',
    partner: 'Category and citation consistency',
    tour: '360° virtual tour',
    reviews: '1-star review issues',
    expand: 'Market expansion',
  };
  const msg = $('.quiz-prefill-msg', box);
  if (n === 0) {
    msg.textContent = 'Your answers cover the basics. The free audit checks the details you cannot see from the dashboard, like citations and competitors in the 3-pack.';
  } else {
    $('.quiz-prefill-n', box).textContent = String(n);
    $('.quiz-prefill-unit', box).textContent = n === 1 ? 'priority area' : 'priority areas';
  }
  const ul = $('.quiz-prefill-flags', box);
  ul.innerHTML = flags.map(f => `<li>${names[f] || f}</li>`).join('');
  ul.hidden = n === 0;
  box.hidden = false;
  const hs = $('#a-quiz-score'), hn = $('#a-quiz-flagged'), hf = $('#a-quiz-flags');
  if (hs) hs.value = score;  // healthy checks
  const ho = $('#a-quiz-of'); if (ho) ho.value = of;
  if (hn) hn.value = String(n);
  if (hf) hf.value = flags.join(',');
})();

/* ---------- before / after slider ---------- */
$$('[data-ba]').forEach(ba => {
  const r = $('input[type=range]', ba);
  const set = v => { ba.style.setProperty('--pos', v + '%'); r.setAttribute('aria-valuetext', `${Math.round(v)}% after`); };
  r.addEventListener('input', () => set(r.value)); set(r.value);
});

/* ---------- state filter on the coverage map ---------- */
$$('[data-statemap]').forEach(sm => {
  const sel = $('select', sm), dots = $$('circle[data-st]', sm), out = $('.sm-count', sm), list = $('.sm-list', sm), chips = $$('.chip', sm);
  const all = dots.map(c => ({ el: c, st: c.dataset.st, name: c.dataset.city }));
  function apply(st) {
    sel.value = st; chips.forEach(c => c.setAttribute('aria-pressed', c.dataset.st === st));
    let n = 0; const names = [];
    all.forEach(o => { const on = st === 'ALL' || o.st === st; o.el.classList.toggle('off', !on); if (on) { n++; names.push(o.name); } });
    out.textContent = st === 'ALL' ? `${n} cities on the map` : `${n} ${n === 1 ? 'city' : 'cities'} in ${sel.selectedOptions[0].textContent.replace(/ \(\d+\)$/, '')}`;
    list.innerHTML = names.map(x => `<li>${x}</li>`).join('');
  }
  sel.addEventListener('change', () => apply(sel.value));
  chips.forEach(c => c.addEventListener('click', () => apply(c.dataset.st)));
  apply('ALL');
});

/* ---------- tilt cards (pointer); keyboard/touch get the focus lift in CSS ---------- */
if (finePointer && !reduced) {
  $$('[data-tilt]').forEach(card => {
    const max = +card.dataset.tilt || 8;
    card.addEventListener('pointermove', e => { const r = card.getBoundingClientRect(); const x = (e.clientX - r.left) / r.width - 0.5, y = (e.clientY - r.top) / r.height - 0.5;
      card.style.setProperty('--rx', (-y * max).toFixed(2) + 'deg'); card.style.setProperty('--ry', (x * max).toFixed(2) + 'deg');
      card.style.setProperty('--mx', ((x + 0.5) * 100).toFixed(1) + '%'); card.style.setProperty('--my', ((y + 0.5) * 100).toFixed(1) + '%'); });
    card.addEventListener('pointerleave', () => { card.style.setProperty('--rx', '0deg'); card.style.setProperty('--ry', '0deg'); });
  });
  /* cursor-follow glow */
  const glow = d.createElement('div'); glow.className = 'cursor-glow'; glow.setAttribute('aria-hidden', 'true'); d.body.appendChild(glow);
  let gx = innerWidth / 2, gy = innerHeight / 2, tx = gx, ty = gy, on = false;
  addEventListener('pointermove', e => { tx = e.clientX; ty = e.clientY; if (!on) { on = true; glow.classList.add('on'); } }, { passive: true });
  d.addEventListener('pointerleave', () => { on = false; glow.classList.remove('on'); });
  gsap.ticker.add(() => { gx += (tx - gx) * 0.14; gy += (ty - gy) * 0.14; glow.style.transform = `translate3d(${gx}px,${gy}px,0)`; });
}

/* ---------- counters ---------- */
function runCount(el, instant) {
  const end = +el.dataset.count, suf = el.dataset.suffix || '';
  const fmt = v => Math.round(v).toLocaleString('en-US') + suf;
  if (instant) { el.textContent = fmt(end); return; }
  const o = { v: 0 }; gsap.to(o, { v: end, duration: 1.8, ease: 'power3.out', onUpdate: () => { el.textContent = fmt(o.v); } });
}

/* ---------- motion ---------- */
const mm = gsap.matchMedia();
mm.add({ motion: '(prefers-reduced-motion: no-preference)', desktop: '(min-width: 1024px)' }, ctx => {
  const { motion, desktop } = ctx.conditions;
  if (!motion) { $$('[data-count]').forEach(el => runCount(el, true)); root.classList.add('static'); return; }

  const lenis = new Lenis({ duration: 1.1, easing: t => 1 - Math.pow(1 - t, 3), smoothWheel: true });
  window.__lenis = lenis;
  lenis.on('scroll', ScrollTrigger.update);
  gsap.ticker.add(t => lenis.raf(t * 1000)); gsap.ticker.lagSmoothing(0);
  $$('a[href^="#"]').forEach(a => a.addEventListener('click', e => { const id = a.getAttribute('href'); if (id.length > 1 && $(id)) { e.preventDefault(); lenis.scrollTo(id, { offset: -80 }); } }));

  // progress indicator
  gsap.to('.progress i', { scaleX: 1, ease: 'none', scrollTrigger: { start: 0, end: 'max', scrub: 0.3 } });

  // header state
  ScrollTrigger.create({ start: 80, end: 'max', onToggle: s => hdr && hdr.classList.toggle('scrolled', s.isActive) });

  // split-text headings
  const splitIn = h => { const st = SplitText.create(h, { type: 'lines,words', mask: 'lines', linesClass: 'ln' }); gsap.set(h, { opacity: 1 });
    gsap.from(st.words, { yPercent: 110, opacity: 0, duration: 0.9, ease: 'power4.out', stagger: 0.035 }); };
  $$('[data-split]').forEach(h => {
    if (h.closest('.hero') || h.closest('.phero')) { splitIn(h); return; }
    // split lazily, right before the heading scrolls in, to keep startup work small
    gsap.set(h, { opacity: 0 });
    ScrollTrigger.create({ trigger: h, start: 'top 92%', once: true, onEnter: () => splitIn(h) });
  });
  // fade-up groups
  $$('[data-rise]').forEach(g => {
    const kids = g.children.length > 1 && g.hasAttribute('data-stagger') ? g.children : [g];
    gsap.from(kids, { y: 28, opacity: 0, duration: 0.9, ease: 'power3.out', stagger: 0.08, scrollTrigger: { trigger: g, start: 'top 88%', once: true } });
  });
  // scrubbed image reveals
  $$('[data-reveal]').forEach(el => gsap.fromTo(el, { clipPath: 'inset(12% 12% 12% 12% round 28px)', scale: 1.08 }, { clipPath: 'inset(0% 0% 0% 0% round 20px)', scale: 1, ease: 'none',
    scrollTrigger: { trigger: el, start: 'top 90%', end: 'center 55%', scrub: 0.6 } }));
  // parallax depth layers
  $$('[data-depth]').forEach(el => { const k = +el.dataset.depth; gsap.to(el, { yPercent: -k * 20, ease: 'none', scrollTrigger: { trigger: el.closest('section') || el, start: 'top bottom', end: 'bottom top', scrub: true } }); });
  // background glows drift with scroll
  $$('.sec, .phero, .cta').forEach(s => gsap.fromTo(s, { '--gy': '0%' }, { '--gy': '-18%', ease: 'none', scrollTrigger: { trigger: s, start: 'top bottom', end: 'bottom top', scrub: true } }));

  // counters
  $$('[data-count]').forEach(el => ScrollTrigger.create({ trigger: el, start: 'top 98%', once: true, onEnter: () => runCount(el) }));

  // hero progress for WebGL camera
  const hero = $('.hero');
  if (hero) ScrollTrigger.create({ trigger: hero, start: 'top top', end: 'bottom top', scrub: true, onUpdate: s => { window.__heroProgress = s.progress; } });
  if (hero) gsap.to('.hero-copy', { yPercent: -18, opacity: 0.2, ease: 'none', scrollTrigger: { trigger: hero, start: 'top top', end: 'bottom top', scrub: true } });

  // services: horizontal pinned track
  const hs = $('.hscroll');
  if (hs && desktop) {
    const track = $('.htrack', hs);
    const dist = () => track.scrollWidth - innerWidth + 64;
    const tween = gsap.to(track, { x: () => -dist(), ease: 'none', scrollTrigger: { trigger: hs, start: 'top top', end: () => '+=' + dist(), pin: true, scrub: 0.8, invalidateOnRefresh: true, anticipatePin: 1,
      onUpdate: s => { const b = $('.hs-bar i', hs); if (b) b.style.transform = `scaleX(${s.progress})`; } } });
    track.addEventListener('focusin', e => {
      const card = e.target.closest('.tcard');
      if (!card) return;
      const cards = $$('.tcard', track);
      const i = cards.indexOf(card);
      const st = tween.scrollTrigger;
      if (!st || i < 0) return;
      const p = cards.length > 1 ? i / (cards.length - 1) : 0;
      const y = st.start + p * (st.end - st.start);
      if (window.__lenis) window.__lenis.scrollTo(y, { immediate: true });
      else scrollTo(0, y);
    });
  }
  // how we work: pinned steps with scrubbed line
  const pinSteps = $('.pin-steps');
  if (pinSteps && desktop) {
    const items = $$('.steps li', pinSteps);
    const tl = gsap.timeline({ scrollTrigger: { trigger: pinSteps, start: 'top top', end: '+=' + items.length * 360, pin: true, scrub: 0.6 } });
    tl.fromTo($('.steps-line i', pinSteps), { scaleX: 0 }, { scaleX: 1, ease: 'none', duration: items.length });
    items.forEach((li, k) => tl.fromTo(li, { opacity: 0.25, y: 24 }, { opacity: 1, y: 0, duration: 0.6 }, k));
  } else if (pinSteps) {
    gsap.from($$('.steps li', pinSteps), { y: 24, opacity: 0, stagger: 0.1, duration: 0.8, scrollTrigger: { trigger: pinSteps, start: 'top 80%', once: true } });
  }
  // stacked case cards: earlier cards recede in perspective
  const stack = $$('.stack-card');
  stack.forEach((c, k) => { if (k === stack.length - 1) return;
    gsap.to(c, { scale: 0.92, rotateX: 8, opacity: 0.55, ease: 'none', scrollTrigger: { trigger: stack[k + 1], start: 'top bottom', end: 'top 20%', scrub: true } }); });
  // gallery spotlight
  $$('.tours').forEach(g => g.addEventListener('pointermove', e => { const r = g.getBoundingClientRect(); g.style.setProperty('--sx', e.clientX - r.left + 'px'); g.style.setProperty('--sy', e.clientY - r.top + 'px'); }));

  addEventListener('load', () => ScrollTrigger.refresh());
  return () => { lenis.destroy(); };
});

/* ---------- WebGL hero, loaded after first paint ---------- */
const canvas = $('#hero-gl');
if (canvas) {
  const conn = navigator.connection || {};
  const lowPower = conn.saveData || (navigator.hardwareConcurrency && navigator.hardwareConcurrency <= 2) || (navigator.deviceMemory && navigator.deviceMemory <= 2);
  const hasGL = (() => { try { const c = d.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch (e) { return false; } })();
  if (hasGL && !lowPower) {
    const start = () => { const s = d.createElement('script'); s.src = '/assets/js/hero.js'; s.async = true;
      s.onload = () => window.__initHero && window.__initHero({ canvas, readout: $('.hud-city'), reduced, lite: innerWidth < 760 || !finePointer })
        .then(r => { if (r) root.classList.add('gl'); });
      d.head.appendChild(s); };
    const idle = window.requestIdleCallback || (f => setTimeout(f, 200));
    const lite = innerWidth < 760 || !finePointer;
    const go = () => idle(start, { timeout: 1500 });
    if (lite) {
      // phones: the static map shows first; the 3D map starts on the first scroll or touch
      let fired = false; const once = () => { if (fired) return; fired = true; ['scroll', 'touchstart', 'pointerdown', 'keydown'].forEach(t => removeEventListener(t, once)); go(); };
      ['scroll', 'touchstart', 'pointerdown', 'keydown'].forEach(t => addEventListener(t, once, { passive: true }));
    } else if (d.readyState === 'complete') go(); else addEventListener('load', go);
  }
}


/* ---------- HUD city cycle (works even if the WebGL hero is skipped) ---------- */
(function () {
  const el = $('.hud-city');
  if (!el) return;
  const names = ['Atlanta, GA', 'Los Angeles, CA', 'Miami, FL', 'New York, NY', 'Chicago, IL', 'Dallas, TX', 'Houston, TX'];
  const coarse = matchMedia('(pointer: coarse)').matches;
  let i = 0, hover = false;
  const stage = $('.hero-stage') || $('.hero');
  if (stage && !coarse) {
    stage.addEventListener('pointerenter', () => { hover = true; });
    stage.addEventListener('pointerleave', () => { hover = false; });
  }
  const tick = () => {
    if (hover || window.__heroPointer) return;
    el.textContent = names[i % names.length];
    i += 1;
  };
  tick();
  setInterval(tick, 2500);
})();
