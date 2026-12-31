// Progressive motion. Every effect is optional: without this file, with reduced motion
// or with motion paused, the pages show the same content, still.
(() => {
  const root = document.documentElement;
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const fine = matchMedia('(pointer: fine)');
  const moving = () => !reduced.matches;
  const watchers = [];
  const apply = () => { root.classList.toggle('fx', moving()); watchers.forEach((fn) => fn()); };
  reduced.addEventListener('change', apply);
  apply();

  // Headline words arrive one after another. The text itself is unchanged.
  if (moving()) $$('.hero h1, .page-intro h1').forEach((heading) => {
    const walker = document.createTreeWalker(heading, NodeFilter.SHOW_TEXT);
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    let index = 0;
    nodes.forEach((node) => node.replaceWith(...node.textContent.split(/(\s+)/).filter(Boolean).map((part) => {
      if (!part.trim()) return document.createTextNode(part);
      const word = document.createElement('b');
      word.className = 'word'; word.textContent = part; word.style.setProperty('--i', index++);
      return word;
    })));
  });

  // Items below the first screen enter in sequence as they are reached.
  if ('IntersectionObserver' in window && moving()) {
    // Content is never hidden beforehand: the animation runs as each item arrives and then leaves no trace.
    let batch = 0, reset = 0;
    const observer = new IntersectionObserver((entries) => entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      observer.unobserve(entry.target);
      if (!moving()) return;
      entry.target.animate([{ opacity: 0, transform: 'perspective(900px) translateY(46px) rotateX(-18deg) scale(.95)', filter: 'blur(8px)' }, { opacity: 1, transform: 'none', filter: 'blur(0)' }], { duration: 800, delay: Math.min(batch++, 8) * 80, easing: 'cubic-bezier(.2,.7,.2,1)', fill: 'backwards' });
      clearTimeout(reset); reset = setTimeout(() => { batch = 0; }, 80);
    }));
    $$('.path-card, .skill, .timeline li, .story-step, .stack tr + tr, #usage .cmd, main h2').forEach((el) => {
      if (el.getBoundingClientRect().top > innerHeight && !el.classList.contains('sr')) observer.observe(el);
    });

    // Numbers count up once.
    const counter = new IntersectionObserver((entries) => entries.forEach(({ isIntersecting, target }) => {
      if (!isIntersecting) return;
      counter.unobserve(target);
      const end = Number(target.textContent), start = performance.now();
      const step = (now) => {
        const t = Math.min(1, (now - start) / 1400);
        target.textContent = String(Math.round(end * (1 - (1 - t) ** 4)));
        if (t < 1 && moving()) requestAnimationFrame(step); else target.textContent = String(end);
      };
      requestAnimationFrame(step);
    }));
    $$('.metric-band strong').filter((el) => /^\d+$/.test(el.textContent)).forEach((el) => counter.observe(el));
  }

  // Cards tilt towards the pointer and carry a spotlight; primary buttons lean towards it.
  if (fine.matches) {
    $$('.path-card, .skill, .stage, .metric-band a, .story-screen').forEach((el) => {
      const depth = el.matches('.skill') ? 5 : 8;
      el.classList.add('tilt');
      el.addEventListener('pointermove', (e) => {
        if (!moving()) return;
        const r = el.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
        el.style.setProperty('--mx', `${x * 100}%`); el.style.setProperty('--my', `${y * 100}%`);
        el.style.setProperty('--rx', `${(0.5 - y) * depth}deg`); el.style.setProperty('--ry', `${(x - 0.5) * depth}deg`);
      });
      el.addEventListener('pointerleave', () => { el.style.removeProperty('--rx'); el.style.removeProperty('--ry'); });
    });
    $$('.hero-actions .button, .page-intro .button').forEach((el) => {
      el.addEventListener('pointermove', (e) => {
        if (!moving()) return;
        const r = el.getBoundingClientRect();
        el.style.translate = `${(e.clientX - r.left - r.width / 2) * 0.2}px ${(e.clientY - r.top - r.height / 2) * 0.35}px`;
      });
      el.addEventListener('pointerleave', () => { el.style.translate = ''; });
    });
  }

  // The hero demo cycles through identities until somebody uses it.
  const stage = $('.stage');
  if (stage) {
    let used = false, shown = true, turn = 0;
    ['pointerdown', 'keydown', 'focusin'].forEach((type) => stage.addEventListener(type, () => { used = true; }));
    new IntersectionObserver(([entry]) => { shown = entry.isIntersecting; }).observe(stage);
    const names = ['studio', 'bakery', 'monitor'];
    setInterval(() => {
      if (used || !shown || !moving() || document.hidden || stage.matches(':hover')) return;
      turn = (turn + 1) % names.length;
      stage.dataset.project = names[turn];
      $$('[data-set^="project:"]', stage).forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.set === `project:${names[turn]}`)));
    }, 4200);
  }

  // Skill names drift past; a second copy, hidden from assistive technology, closes the loop.
  $$('.marquee-track').forEach((track) => {
    [...track.children].forEach((item) => {
      const copy = item.cloneNode(true);
      copy.classList.add('clone'); copy.setAttribute('aria-hidden', 'true'); copy.tabIndex = -1;
      track.append(copy);
    });
  });

  // Scroll story: the sticky screen follows the step being read.
  const screen = $('.story-screen');
  if (screen && 'IntersectionObserver' in window) {
    const observer = new IntersectionObserver((entries) => entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      screen.dataset.step = entry.target.dataset.step;
      $$('.story-step').forEach((s) => s.classList.toggle('active', s === entry.target));
    }), { rootMargin: '-55% 0px -35% 0px' });
    $$('.story-step').forEach((s) => observer.observe(s));
  }

  // Depth field behind every page: three layers that move at different speeds with scroll and pointer.
  (() => {
    const canvas = document.createElement('canvas');
    canvas.className = 'depth'; canvas.setAttribute('aria-hidden', 'true');
    const g = canvas.getContext('2d');
    document.body.prepend(canvas);
    let w = 0, h = 0, frame = 0, px = 0, py = 0, ex = 0, ey = 0, points = [];
    const build = () => {
      const dpr = Math.min(devicePixelRatio || 1, 1.5);
      w = innerWidth; h = innerHeight; canvas.width = w * dpr; canvas.height = h * dpr; g.setTransform(dpr, 0, 0, dpr, 0, 0);
      points = Array.from({ length: Math.min(90, Math.round(w * h / 16000)) }, (_, i) => ({ x: Math.random() * w, y: Math.random() * h, z: [0.25, 0.55, 1][i % 3], p: Math.random() * 6.28 }));
    };
    const draw = (now) => {
      ex += (px - ex) * 0.05; ey += (py - ey) * 0.05;
      g.clearRect(0, 0, w, h);
      const color = getComputedStyle(root).getPropertyValue('--accent').trim();
      g.fillStyle = color; g.strokeStyle = color;
      const at = points.map((q) => ({
        x: ((q.x + Math.sin(now / 4000 + q.p) * 22 * q.z - ex * 60 * q.z) % w + w) % w,
        y: ((q.y - scrollY * q.z * 0.45 + Math.cos(now / 5000 + q.p) * 18 - ey * 40 * q.z) % h + h) % h, z: q.z,
      }));
      at.forEach((a, i) => {
        g.globalAlpha = 0.18 + a.z * 0.3;
        g.beginPath(); g.arc(a.x, a.y, a.z * 2.8, 0, 6.29); g.fill();
        for (let j = i + 3; j < at.length; j += 3) {
          const d = Math.hypot(a.x - at[j].x, a.y - at[j].y);
          if (d < 130) { g.globalAlpha = (1 - d / 130) * 0.22 * a.z; g.beginPath(); g.moveTo(a.x, a.y); g.lineTo(at[j].x, at[j].y); g.stroke(); }
        }
      });
      frame = moving() && !document.hidden ? requestAnimationFrame(draw) : 0;
    };
    const wake = () => { canvas.hidden = !moving(); if (!frame && moving() && !document.hidden) frame = requestAnimationFrame(draw); };
    addEventListener('pointermove', (e) => { px = e.clientX / innerWidth - 0.5; py = e.clientY / innerHeight - 0.5; }, { passive: true });
    addEventListener('resize', build, { passive: true });
    document.addEventListener('visibilitychange', wake);
    watchers.push(wake); build(); wake();
  })();

  // Parallax: headline, demo and footer wordmark travel at their own speeds.
  let ticking = 0;
  const parallax = () => { ticking = 0; root.style.setProperty('--sy', String(moving() ? Math.min(scrollY, 1400) : 0)); };
  addEventListener('scroll', () => { if (!ticking) ticking = requestAnimationFrame(parallax); }, { passive: true });
  watchers.push(parallax); parallax();

  // A pill slides to whichever navigation item is pointed at or focused, and travels between pages.
  const nav = $('.top nav'), here = $('.top nav [aria-current=page]');
  if (nav && here) {
    const pill = document.createElement('i');
    pill.className = 'nav-pill'; pill.setAttribute('aria-hidden', 'true'); nav.append(pill);
    const move = (link) => { pill.style.width = `${link.offsetWidth}px`; pill.style.height = `${link.offsetHeight}px`; pill.style.transform = `translate(${link.offsetLeft}px, ${link.offsetTop}px)`; };
    move(here);
    $$('a', nav).forEach((a) => ['pointerenter', 'focus'].forEach((type) => a.addEventListener(type, () => move(a))));
    nav.addEventListener('pointerleave', () => move(here));
    nav.addEventListener('focusout', () => move(here));
    addEventListener('resize', () => move(here), { passive: true });
  }

  // Selects with a few choices also get sliding tabs. The select stays as the source of truth.
  $$('#category, #g-os, #g-mode').forEach((select) => {
    const field = select.closest('label');
    const tabs = document.createElement('div');
    tabs.className = 'tabs';
    const glider = document.createElement('i'); glider.setAttribute('aria-hidden', 'true'); tabs.append(glider);
    const buttons = [...select.options].map((option) => {
      const b = document.createElement('button'); b.type = 'button'; b.textContent = option.textContent;
      b.addEventListener('click', () => { select.value = option.value; ['input', 'change'].forEach((type) => select.dispatchEvent(new Event(type, { bubbles: true }))); });
      tabs.append(b); return b;
    });
    const sync = () => {
      buttons.forEach((b, i) => b.setAttribute('aria-pressed', String(i === select.selectedIndex)));
      const on = buttons[select.selectedIndex];
      glider.style.width = `${on.offsetWidth}px`; glider.style.height = `${on.offsetHeight}px`; glider.style.transform = `translate(${on.offsetLeft}px, ${on.offsetTop}px)`;
    };
    field.classList.add('vt'); select.tabIndex = -1; field.before(tabs); sync();
    select.addEventListener('input', sync); addEventListener('resize', sync, { passive: true });
  });

  // Changing a choice flips the results in.
  const replay = (els) => moving() && els.forEach((el, i) => el.animate([{ opacity: 0, transform: 'perspective(900px) rotateX(-22deg) translateY(18px)' }, { opacity: 1, transform: 'none' }], { duration: 450, delay: Math.min(i, 8) * 45, easing: 'cubic-bezier(.2,.7,.2,1)', fill: 'backwards' }));
  $$('#guide select').forEach((s) => s.addEventListener('input', () => replay($$('#guide .cmd'))));
  $$('#category, #agent').forEach((s) => s.addEventListener('input', () => replay($$('.skill:not([hidden])').slice(0, 12))));

  // The copied text lifts off its box, lands on the cursor and travels with it for a moment.
  let flying = null;
  const fly = (button, x, y) => {
    const source = button.closest('.cmd')?.querySelector('pre') || button;
    const text = (button.dataset.copy || source.textContent).replace(/\s+/g, ' ').trim();
    flying?.();
    const chip = document.createElement('div');
    chip.className = 'copy-chip'; chip.setAttribute('aria-hidden', 'true');
    const done = document.createElement('b'); done.textContent = 'Copied';
    const what = document.createElement('span'); what.textContent = text.length > 44 ? `${text.slice(0, 43)}…` : text;
    chip.append(done, what); document.body.append(chip);
    const from = source.getBoundingClientRect(), w = chip.offsetWidth, h = chip.offsetHeight;
    let tx = x, ty = y, cx = from.left + from.width / 2 - w / 2, cy = from.top + from.height / 2 - h / 2, frame = 0;
    const place = () => [Math.max(8, Math.min(tx + 14, innerWidth - w - 8)), Math.max(8, Math.min(ty + 18, innerHeight - h - 8))];
    const move = (e) => { tx = e.clientX; ty = e.clientY; };
    addEventListener('pointermove', move, { passive: true });
    const started = performance.now();
    const step = (now) => {
      const t = now - started, [px, py] = place();
      // Lift-off follows an arc; afterwards the chip trails the cursor.
      const k = t < 550 ? 0.06 + (t / 550) * 0.2 : 0.3;
      cx += (px - cx) * k; cy += (py - cy) * k;
      const lift = t < 550 ? Math.sin((t / 550) * Math.PI) * 60 : 0;
      chip.style.transform = `translate(${cx}px, ${cy - lift}px) scale(${1 + lift / 500}) rotate(${(px - cx) * 0.03}deg)`;
      frame = requestAnimationFrame(step);
    };
    frame = requestAnimationFrame(step);
    const stop = () => { cancelAnimationFrame(frame); removeEventListener('pointermove', move); clearTimeout(timer); chip.remove(); flying = null; };
    const timer = setTimeout(() => { chip.classList.add('gone'); setTimeout(stop, 350); }, 1900);
    flying = stop;
  };

  // Copying: the text flies to the cursor and the button bursts. Buttons ripple.
  document.addEventListener('click', (event) => {
    const b = event.target.closest('button, .button');
    if (!b || !moving()) return;
    const r = b.getBoundingClientRect(), x = event.clientX || r.left + r.width / 2, y = event.clientY || r.top + r.height / 2;
    const spark = (cls, styles) => { const s = document.createElement('i'); s.className = cls; s.setAttribute('aria-hidden', 'true'); Object.entries(styles).forEach(([k, v]) => s.style.setProperty(k, v)); document.body.append(s); s.addEventListener('animationend', () => s.remove()); };
    spark('ripple', { left: `${x}px`, top: `${y}px` });
    if (!b.matches('[data-copy]')) return;
    fly(b, x, y);
    for (let i = 0; i < 16; i += 1) spark('burst', { left: `${x}px`, top: `${y}px`, '--a': `${i * 22.5}deg`, '--d': `${38 + (i % 3) * 18}px` });
  });

  // A soft light follows the pointer.
  if (fine.matches) {
    const glow = document.createElement('i'); glow.className = 'glow'; glow.setAttribute('aria-hidden', 'true'); document.body.prepend(glow);
    addEventListener('pointermove', (e) => { glow.style.translate = `${e.clientX}px ${e.clientY}px`; }, { passive: true });
  }

  // Hero backdrop: a small WebGL aurora and warped grid that reacts to the pointer.
  const hero = $('.hero');
  if (!hero) return;
  const canvas = document.createElement('canvas');
  canvas.className = 'hero-gl'; canvas.setAttribute('aria-hidden', 'true');
  const gl = canvas.getContext('webgl', { premultipliedAlpha: true, antialias: false, powerPreference: 'low-power' });
  if (!gl) return;
  const shader = (type, source) => { const s = gl.createShader(type); gl.shaderSource(s, source); gl.compileShader(s); return s; };
  const program = gl.createProgram();
  gl.attachShader(program, shader(gl.VERTEX_SHADER, 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}'));
  gl.attachShader(program, shader(gl.FRAGMENT_SHADER, `
    precision mediump float;
    uniform vec2 size, pointer; uniform float time;
    float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
    float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
      return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
    float fbm(vec2 p){float v=0.,a=.5;for(int i=0;i<4;i++){v+=a*noise(p);p*=2.02;a*=.5;}return v;}
    void main(){
      vec2 uv=gl_FragCoord.xy/size, p=uv*vec2(size.x/size.y,1.);
      float t=time*.09;
      vec2 q=vec2(fbm(p*1.6+t),fbm(p*1.6-t+4.));
      float band=fbm(p*2.+q*2.2+vec2(t*1.4,-t));
      vec2 m=pointer*vec2(size.x/size.y,1.);
      float near=exp(-7.*distance(p,m));
      vec2 g=(p+q*.09+(p-m)*near*.35)*14.;
      vec2 line=smoothstep(.06,0.,abs(fract(g-t)-.5)-.0);
      float grid=max(line.x,line.y);
      vec3 blue=vec3(.21,.32,.82), sky=vec3(.56,.66,1.), amber=vec3(1.,.70,.25);
      float side=mix(.3,1.,smoothstep(.2,.85,uv.x));
      float glow=smoothstep(.42,.85,band)*side;
      vec3 col=blue*glow*.95+amber*pow(smoothstep(.55,.95,q.y),2.)*side*.45+sky*grid*(.07+near*.5)+blue*near*.5;
      vec2 cell=floor(p*38.);float star=step(.97,hash(cell))*smoothstep(.09,.03,length(fract(p*38.)-.5))*(.5+.5*sin(time*2.+hash(cell)*40.));
      col+=sky*star*.5;
      float a=clamp(max(max(col.r,col.g),col.b),0.,1.);
      gl_FragColor=vec4(min(col,vec3(a)),a);
    }`));
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) return;
  gl.useProgram(program);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const at = gl.getAttribLocation(program, 'p');
  gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0);
  const uniform = (name) => gl.getUniformLocation(program, name);
  const size = uniform('size'), pointer = uniform('pointer'), time = uniform('time');
  hero.prepend(canvas);
  const target = [0.75, 0.5], eased = [0.75, 0.5];
  hero.addEventListener('pointermove', (e) => {
    const r = hero.getBoundingClientRect();
    target[0] = (e.clientX - r.left) / r.width; target[1] = 1 - (e.clientY - r.top) / r.height;
  });
  let visible = true, frame = 0;
  const draw = (now) => {
    const width = Math.round(canvas.clientWidth * 0.7), height = Math.round(canvas.clientHeight * 0.7);
    if (canvas.width !== width || canvas.height !== height) { canvas.width = width; canvas.height = height; gl.viewport(0, 0, width, height); }
    eased[0] += (target[0] - eased[0]) * 0.06; eased[1] += (target[1] - eased[1]) * 0.06;
    gl.uniform2f(size, width, height); gl.uniform2f(pointer, eased[0], eased[1]); gl.uniform1f(time, now / 1000);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    frame = visible && moving() && !document.hidden ? requestAnimationFrame(draw) : 0;
  };
  const wake = () => { canvas.hidden = !moving(); if (!frame && visible && moving() && !document.hidden) frame = requestAnimationFrame(draw); };
  new IntersectionObserver(([entry]) => { visible = entry.isIntersecting; wake(); }).observe(hero);
  document.addEventListener('visibilitychange', wake);
  watchers.push(wake);
  wake();
})();
