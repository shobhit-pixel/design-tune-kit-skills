# Inspecting styles static analysis cannot see

Use this for CSS-in-JS with computed values, build-time style systems, runtime themes and unfamiliar frameworks.

## With a browser

Open the running app, visit the target view and run this in the console, or through your browser tool:

```js
(() => {
  const tally = (map, key) => key && map.set(key, (map.get(key) || 0) + 1);
  const seen = { color: new Map(), background: new Map(), font: new Map(), radius: new Map(), space: new Map(), duration: new Map() };
  for (const el of document.querySelectorAll('body *')) {
    const s = getComputedStyle(el);
    tally(seen.color, s.color);
    if (s.backgroundColor !== 'rgba(0, 0, 0, 0)') tally(seen.background, s.backgroundColor);
    tally(seen.font, `${s.fontFamily} | ${s.fontSize} | ${s.fontWeight}`);
    if (s.borderRadius !== '0px') tally(seen.radius, s.borderRadius);
    if (s.padding !== '0px') tally(seen.space, s.padding);
    if (s.transitionDuration !== '0s') tally(seen.duration, s.transitionDuration);
  }
  const top = (map) => [...map].sort((a, b) => b[1] - a[1]).slice(0, 8);
  return Object.fromEntries(Object.entries(seen).map(([name, map]) => [name, top(map)]));
})();
```

Repeat in each theme and at a narrow width. These are rendered values, not token names: find where each value is defined before changing it.

## Without a browser

Read the theme provider, the style configuration and the components in scope. Say that computed values were not verified, and keep the change small.

## Unfamiliar frameworks

Identify the entry point, the routing, where global styles load and how a component is styled. Follow one existing component as the pattern. Do not convert the project to a framework you know better.
