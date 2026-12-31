# Subtle procedural shader backgrounds

Use low-complexity shader fields to create original atmosphere without drawing attention away from content.

Build an original fragment function using UV coordinates, restrained gradients and time as a bounded input. Keep animation at modest speed and never encode text into the shader. Test color and precision across mobile GPUs; allow a static background and avoid expensive multi-sample loops.

## Use for

- Decorative brand texture
- Cinematic hero

## Avoid when

- Text contrast depends on shader
- Low-power only target

## Steps

- Define static palette and contrast first.
- Prototype a simple normalized field before adding time.
- Render only visible regions at capped resolution.
- Use static fallback for failure or reduced motion.

## Performance

- Limit fragment loops and texture reads; cap DPR.

## Accessibility

- Provide content separately; avoid flashing and preserve contrast.

## Browser support

Check target browser versions and devices; use semantic/static fallback.
