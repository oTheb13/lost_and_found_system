/* Smooth "magnify under the cursor" for any element marked data-zoom.
   The element under the pointer grows a little; its close neighbours grow a hair, so it feels like a lens. */
(() => {
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const touch = matchMedia('(pointer: coarse)').matches;
  if (calm || touch) return;

  const GROW = 0.04;     // extra scale for the hovered item (0.04 = +4%)
  const NEIGHBOUR = 0.3; // how much of GROW nearby items get
  const REACH = 48;      // px around an item where the lens still reaches it
  const EASE = 0.14;     // lower = floatier, higher = snappier

  const items = [...document.querySelectorAll('[data-zoom]')].map(el => ({ el, cur: 1 }));
  if (!items.length) return;

  let mx = -9999, my = -9999, raf = 0;

  function targetFor(r) {
    const dx = Math.max(r.left - mx, 0, mx - r.right);
    const dy = Math.max(r.top - my, 0, my - r.bottom);
    if (dx === 0 && dy === 0) return 1 + GROW;
    const t = 1 - Math.hypot(dx, dy) / REACH;
    return t > 0 ? 1 + GROW * NEIGHBOUR * t * t : 1;
  }

  function frame() {
    let moving = false;
    for (const it of items) {
      const r = it.el.getBoundingClientRect();
      if (r.bottom < -REACH || r.top > innerHeight + REACH) continue;
      const goal = targetFor(r);
      const next = it.cur + (goal - it.cur) * EASE;
      if (Math.abs(goal - next) > 0.0003) moving = true;
      it.cur = Math.abs(goal - next) <= 0.0003 ? goal : next;
      it.el.style.transform = it.cur > 1.0005 ? `scale(${it.cur.toFixed(4)})` : '';
      it.el.style.zIndex = it.cur > 1.01 ? 2 : '';
    }
    raf = moving ? requestAnimationFrame(frame) : 0;
  }
  const wake = () => { if (!raf) raf = requestAnimationFrame(frame); };

  addEventListener('pointermove', e => { mx = e.clientX; my = e.clientY; wake(); }, { passive: true });
  addEventListener('scroll', wake, { passive: true });
  document.addEventListener('pointerleave', () => { mx = my = -9999; wake(); });
  addEventListener('blur', () => { mx = my = -9999; wake(); });
})();
