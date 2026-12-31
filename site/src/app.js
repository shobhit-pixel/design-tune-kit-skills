(() => {
  const root = document.documentElement;
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const store = { get: () => { try { return localStorage.getItem('dtk-theme'); } catch { return null; } }, set: (v) => { try { localStorage.setItem('dtk-theme', v); } catch { /* storage unavailable */ } } };
  const themeButton = $('#theme');
  const isDark = () => root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
  const label = () => { themeButton.setAttribute('aria-label', isDark() ? 'Light theme' : 'Dark theme'); themeButton.classList.toggle('dark', isDark()); };
  // A page restored by Back may be showing the theme it was left with.
  addEventListener('pageshow', () => { if (store.get()) root.dataset.theme = store.get(); label(); });
  if (store.get()) root.dataset.theme = store.get();
  themeButton.addEventListener('click', () => {
    const next = isDark() ? 'light' : 'dark';
    store.set(next); // saved at once, so leaving the page mid-transition keeps the choice
    const swap = () => { root.dataset.theme = next; label(); };
    if (!document.startViewTransition || matchMedia('(prefers-reduced-motion: reduce)').matches) { swap(); return; }
    // The new theme spreads out from the switch.
    const r = themeButton.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
    const end = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
    root.classList.add('theme-switch');
    const transition = document.startViewTransition(swap);
    transition.ready.then(() => root.animate({ clipPath: [`circle(0 at ${x}px ${y}px)`, `circle(${end}px at ${x}px ${y}px)`] }, { duration: 700, easing: 'cubic-bezier(.4,0,.2,1)', pseudoElement: '::view-transition-new(root)' })).catch(() => {});
    transition.finished.finally(() => root.classList.remove('theme-switch'));
  });
  label();

  // Native progress and motion; nothing blocks scrolling or keyboard navigation.
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const progress = $('.reading-progress');
  let frame = 0;
  const paintProgress = () => {
    frame = 0;
    const height = document.documentElement.scrollHeight - innerHeight;
    const value = height > 0 ? Math.max(0, Math.min(1, scrollY / height)) : 0;
    if (progress) progress.style.setProperty('--read-progress', String(value));
  };
  const queueProgress = () => {
    if (!motion.matches && !frame) frame = requestAnimationFrame(paintProgress);
  };
  if (progress) {
    addEventListener('scroll', queueProgress, { passive: true });
    addEventListener('resize', queueProgress, { passive: true });
    if (motion.addEventListener) motion.addEventListener('change', queueProgress);
    queueProgress();
  }

  // On narrow screens the navigation is one scrolling row: keep the current page in view.
  const nav = $('.top nav'), here = $('.top nav [aria-current=page]');
  if (nav && here) nav.scrollLeft = here.offsetLeft - nav.offsetLeft - (nav.clientWidth - here.offsetWidth) / 2;

  // A partly clipped link is not scrolled into view by every browser, so do it on keyboard focus.
  if (nav) nav.addEventListener('focusin', (event) => event.target.scrollIntoView({ block: 'nearest', inline: 'nearest' }));

  const status = $('#copy-status');

  // The command itself copies too. It presses its own button, so both behave the same.
  const press = (pre, x = 0, y = 0) => $('[data-copy]', pre.parentElement)?.dispatchEvent(new MouseEvent('click', { bubbles: true, clientX: x, clientY: y }));
  $$('.cmd pre').forEach((pre) => { pre.title = 'Click to copy'; });
  document.addEventListener('click', (event) => {
    const pre = event.target.closest('.cmd pre');
    if (pre && !String(getSelection())) press(pre, event.clientX, event.clientY); // selecting text by hand still works
  });
  document.addEventListener('keydown', (event) => {
    if ((event.key === 'Enter' || event.key === ' ') && event.target.matches('.cmd pre')) { event.preventDefault(); press(event.target); }
  });
  document.addEventListener('click', async (event) => {
    const button = event.target.closest('[data-copy]');
    if (!button) return;
    const text = button.dataset.copy || $(button.dataset.from || 'pre', button.closest('.cmd')).textContent;
    // Keep the size the button had, so nothing around it moves.
    button.style.width = `${button.offsetWidth}px`;
    clearTimeout(button.reset);
    try { await navigator.clipboard.writeText(text); status.textContent = 'Copied to clipboard.'; button.textContent = 'Copied'; button.classList.add('copied'); }
    catch { status.textContent = 'Copy failed. Select the text and copy it manually.'; button.textContent = 'Copy failed'; }
    button.reset = setTimeout(() => { button.textContent = button.dataset.label || 'Copy'; button.classList.remove('copied'); button.style.width = ''; }, 2500);
  });

  // Reveals only apply to content below the first screen.
  if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const observer = new IntersectionObserver((entries) => entries.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('in'); observer.unobserve(e.target); } }));
    $$('main section').forEach((s) => { if (s.getBoundingClientRect().top > innerHeight) { s.classList.add('reveal'); observer.observe(s); } });
    root.classList.add('js');
  }

  const stage = $('.stage');
  if (stage) $$('[data-set]', stage).forEach((button) => button.addEventListener('click', () => {
    const [key, value] = button.dataset.set.split(':');
    stage.dataset[key] = value;
    $$(`[data-set^="${key}:"]`, stage).forEach((b) => b.setAttribute('aria-pressed', String(b === button)));
  }));

  const list = $('#skills');
  if (list) {
    const cards = $$('.skill', list);
    const apply = () => {
      const words = $('#q').value.toLowerCase().split(/\s+/).filter(Boolean);
      const category = $('#category').value, agent = $('#agent').value;
      let shown = 0;
      cards.forEach((card) => {
        const match = words.every((w) => card.dataset.search.includes(w)) && (!category || card.dataset.category === category);
        card.hidden = !match; if (match) shown += 1;
        $('pre', card).textContent = `npx skills add ${list.dataset.repo} --skill ${card.dataset.name}${agent ? ` --agent ${agent}` : ''}`;
      });
      $('#count').textContent = `${shown} of ${cards.length} skills`;
    };
    ['#q', '#category', '#agent'].forEach((s) => $(s).addEventListener('input', apply));
    if (location.hash) {
      try { $('#q').value = decodeURIComponent(location.hash.slice(1)); } catch { /* invalid fragment: keep the filter blank */ }
    }
    apply();
  }

  const guide = $('#guide');
  if (guide) {
    const data = JSON.parse($('#guide-data').textContent);
    const render = () => {
      const agent = $('#g-agent').value, os = $('#g-os').value, mode = $('#g-mode').value;
      const info = data.agents[agent];
      $('#cmd-skills').textContent = `npx skills add ${data.repo} --skill '*' --agent ${agent}`;
      $('#verify-skills').textContent = info.verify;
      const mcp = mode === 'mcp';
      $('#mcp-steps').hidden = !mcp;
      if (!mcp) return;
      $('#cmd-server').textContent = data.server[os];
      const config = info.mcp ? info.mcp[os] : '';
      $('#mcp-config').hidden = !config; $('#mcp-none').hidden = !!config;
      $('#cmd-mcp').textContent = config || '';
      $('#mcp-note').textContent = info.note;
    };
    ['#g-agent', '#g-os', '#g-mode'].forEach((s) => $(s).addEventListener('input', render));
    render();
  }
})();
