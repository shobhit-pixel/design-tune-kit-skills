(() => {
  const root = document.documentElement;
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const store = { get: () => { try { return localStorage.getItem('dtk-theme'); } catch { return null; } }, set: (v) => { try { localStorage.setItem('dtk-theme', v); } catch { /* storage unavailable */ } } };
  const themeButton = $('#theme');
  const isDark = () => root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
  const label = () => { themeButton.textContent = isDark() ? 'Light theme' : 'Dark theme'; };
  if (store.get()) root.dataset.theme = store.get();
  themeButton.addEventListener('click', () => { root.dataset.theme = isDark() ? 'light' : 'dark'; store.set(root.dataset.theme); label(); });
  label();

  const status = $('#copy-status');
  document.addEventListener('click', async (event) => {
    const button = event.target.closest('[data-copy]');
    if (!button) return;
    const text = button.dataset.copy || $(button.dataset.from || 'pre', button.closest('.cmd')).textContent;
    try { await navigator.clipboard.writeText(text); status.textContent = 'Copied to clipboard.'; button.textContent = 'Copied'; }
    catch { status.textContent = 'Copy failed. Select the text and copy it manually.'; button.textContent = 'Copy failed'; }
    setTimeout(() => { button.textContent = button.dataset.label || 'Copy'; }, 1600);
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

  // Comparison slider: two stacked captures revealed by a native range input.
  $$('.compare[data-slider]').forEach((box) => {
    const [before, after] = $$('figure', box);
    const range = document.createElement('input');
    range.type = 'range'; range.min = '0'; range.max = '100'; range.value = '50';
    range.setAttribute('aria-label', `Reveal after image: ${$('figcaption', after).textContent.replace(': after', '')}`);
    const update = () => { box.style.setProperty('--cut', `${100 - Number(range.value)}%`); range.setAttribute('aria-valuetext', `${range.value}% after`); };
    range.addEventListener('input', update);
    const hint = document.createElement('p'); hint.className = 'hint'; hint.textContent = 'Drag, or use the arrow keys, to reveal more of the after image.';
    box.classList.add('slider'); box.append(range, hint); update();
    before.classList.add('under'); after.classList.add('over');
  });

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
    if (location.hash) $('#q').value = decodeURIComponent(location.hash.slice(1));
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
