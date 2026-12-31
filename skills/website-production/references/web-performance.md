# Performance budget and Core Web Vitals

Measure loading, input responsiveness, and layout stability before and after adding heavy creative effects.

Treat LCP, INP and CLS as separate signals. As initial targets, use common good thresholds: LCP at most 2.5 s, INP at most 200 ms, CLS at most 0.1; distinguish real field data from a synthetic trace. Reserve media dimensions, avoid main-thread animation work, split optional 3D assets, and keep navigation functional under slow networks.

## Use for

- Public website
- Animated experience
- Complex app

## Avoid when

- Claims of guaranteed scores without measurement

## Steps

- Define device, network and route measurement conditions.
- Measure baseline and identify the LCP element and long tasks.
- Optimize critical images, fonts and scripts.
- Compare before and after, then test real user journeys.

## Performance

- Use transform/opacity where practical; lazy-load noncritical scenes.
- Suspend offscreen rendering.

## Accessibility

- Test with reduced motion and slow networking.
- Avoid skeleton layouts that shift focus or content.

## Browser support

Check target browser versions and devices; use semantic/static fallback.
