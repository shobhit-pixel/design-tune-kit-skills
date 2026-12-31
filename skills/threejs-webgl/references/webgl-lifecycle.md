# Three.js/WebGL scene lifecycle and static fallback

Build decorative 3D as an optional enhancement with resource ownership and mobile budget.

Separate scene creation, render loop, resize and disposal. Cap DPR, avoid rendering offscreen, dispose textures, geometry and materials, and restore the static poster if context creation fails. Use actual 3D only where depth or interaction adds meaning; don't turn content into an inaccessible canvas.

## Use for

- Interactive 3D hero
- Product viewer
- Creative portfolio

## Avoid when

- Low-end first-use tasks
- Text-only content

## Steps

- Make a static poster and accessible content outside canvas.
- Initialize renderer only when supported; cap pixel ratio and reserve layout.
- Use one render loop, resize observer and intersection observer.
- Dispose resources and remove event listeners on route teardown.

## Performance

- Use modest geometry/texture sizes; monitor GPU and CPU.

## Accessibility

- Canvas decorative unless it offers accessible equivalent controls.
- Reduced motion uses poster.

## Browser support

Check target browser versions and devices; use semantic/static fallback.
