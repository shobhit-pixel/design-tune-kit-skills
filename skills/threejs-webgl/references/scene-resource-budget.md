# Three-dimensional scene resource and draw-call budget

Decide when a decorative 3D effect is justified and limit its rendering, assets and teardown cost.

Treat 3D as optional unless the core user task is a 3D viewer. Reuse existing renderer and resource lifecycle; bound geometry complexity, textures, draw calls and device pixel ratio. For React Three Fiber avoid needless React render loops. Pause offscreen, support static fallback and dispose resources when removed.

## Use for

- Existing 3D hero
- Product viewer

## Avoid when

- Critical content in canvas
- Unmeasured heavy effects

## Steps

- Confirm actual installed engine and 3D task.
- Measure baseline frame/render costs and asset budget.
- Use shared resources and appropriate batching.
- Pause/offscreen or reduce quality; dispose on unmount.
- Test fallback, low-end devices and reduced motion.

## Performance

- Track geometry, textures and draw calls; cap rendering resolution.

## Accessibility

- Provide accessible equivalent content and user controls.

## Browser support

Inspect the installed dependency and actual target browsers; use a static/native fallback where appropriate.
