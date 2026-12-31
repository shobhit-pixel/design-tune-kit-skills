// Progressive enhancement: without this file, or with reduced motion, all content stays visible.
(() => {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) return;
  const observer = new IntersectionObserver((entries) => {
    for (const entry of entries) if (entry.isIntersecting) { entry.target.classList.add('is-in'); observer.unobserve(entry.target); }
  }, { rootMargin: '0px 0px -10% 0px' });
  document.querySelectorAll('.card').forEach((card) => {
    if (card.getBoundingClientRect().top > innerHeight * 0.9) { card.classList.add('reveal'); observer.observe(card); }
  });
  const bar = document.createElement('div'); bar.className = 'progress'; bar.setAttribute('aria-hidden', 'true'); document.body.prepend(bar);
  const update = () => { const max = document.documentElement.scrollHeight - innerHeight; bar.style.transform = `scaleX(${max ? scrollY / max : 0})`; };
  addEventListener('scroll', update, { passive: true }); update();
})();
