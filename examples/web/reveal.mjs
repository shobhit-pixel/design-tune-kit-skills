/** Interruptible, optional reveal. The target state remains usable if cancelled. */
const running = new WeakMap();
export function setVisible(el, visible) {
  const previous = running.get(el);
  const start = Number(getComputedStyle(el).opacity);
  previous?.cancel();
  el.style.opacity = visible ? '1' : '0';
  el.toggleAttribute('inert', !visible);
  el.setAttribute('aria-hidden', String(!visible));
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || !el.animate) return;
  const anim = el.animate([{ opacity: start }, { opacity: visible ? 1 : 0 }],
    { duration: 180, easing: 'ease-out' });
  running.set(el, anim);
  anim.finished.catch(() => {}).finally(() => {
    if (running.get(el) === anim) running.delete(el);
  });
}
