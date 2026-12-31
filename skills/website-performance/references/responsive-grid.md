# Fluid responsive grid and spacing

Create responsive layouts based on available space, readable content and stable visual composition.

Use intrinsic sizing, minmax and clamp to scale gutters and headings. Start with a single column, use content-specific breakpoints, and test overflow with long translations. Do not hard-code desktop positions or use zoom as a responsive technique.

## Use for

- Marketing site
- Dashboard
- Multilingual site

## Avoid when

- Layouts requiring precise print dimensions

## Steps

- Set min width and max readable line length.
- Use repeat(auto-fit,minmax(min(100%, min-width),1fr)).
- Add breakpoints only when component content needs them.
- Test at 320, 768 and 1440 CSS px with zoom and long strings.

## Performance

- Avoid resize loops and layout reads per frame.

## Accessibility

- Maintain reading order.
- Check zoom, focus visibility and touch targets.

## Browser support

Check target browser versions and devices; use semantic/static fallback.
