# Scale layout density using observed spacing and type roles

Improve hierarchy with spacing, scale and component density derived from the project's own design tokens.

Choose visual rhythm by role, not arbitrary pixel values. Retain existing gutters/radii and use consistent multiples where appropriate. Reduce decorative borders or shell clutter only when information remains clear. Dense administrative tasks and spacious marketing layouts require different density.

## Use for

- Dashboards
- Content pages
- Service sites

## Avoid when

- Fixed print outputs
- Inappropriate marketing density for admin tables

## Steps

- Identify existing spacing, type and layout widths.
- Prioritize information hierarchy before effects.
- Derive local spacing/padding from existing tokens; preserve responsive ordering.
- Test long content and accessible zoom.

## Performance

- Use native layout properties.
- Avoid forced fixed heights and layout polling.

## Accessibility

- Use readable line lengths and adequate touch targets.

## Browser support

Inspect the installed dependency and actual target browsers; use a static/native fallback where appropriate.
