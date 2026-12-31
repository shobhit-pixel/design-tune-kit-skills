# Color-context and typography audit for existing UI

Tune current color and typography for actual rendered context, not standalone swatches.

Determine actual theme and computed colors. Evaluate existing text, icons, controls and focus against real surfaces. Preserve type family and use the existing scale whenever legible; if changing fonts, inspect language coverage, loading and rights. Adjust hierarchy through weight, measure and contrast before replacing visual identity.

## Use for

- Existing landing pages
- Dashboard polish

## Avoid when

- Unapproved typography or brand replacement

## Steps

- Check resolved token roles in light/dark contexts.
- Measure real contrast of text and UI states.
- Tune scale/weight/spacing and role consistency.
- Verify font loading, language glyphs and actual viewports.

## Performance

- Use existing fonts and subsets where possible.

## Accessibility

- Check keyboard focus and actual contrast, not just a palette.

## Browser support

Inspect the installed dependency and actual target browsers; use a static/native fallback where appropriate.
