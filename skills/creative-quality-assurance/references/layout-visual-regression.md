# Responsive and visual regression evidence

Compare actual before/after target screenshots at consistent viewport, theme, data and interaction conditions.

A screenshot baseline is useful only when compared with the same state, content, URL, viewport and timing. Use visual differences as review evidence, not an automatic pass/fail for intentional changes. Validate overflow, reading order and actual functionality separately, especially for responsive and animated layouts.

## Use for

- Existing project enhancement
- Responsive changes

## Avoid when

- Unstable data
- No baseline evidence

## Steps

- Capture baseline at relevant widths and theme states.
- Use identical data/state and deterministic motion settings.
- Review screenshot changes and assert no horizontal overflow or clipped essential controls.
- Run functional path tests separately.
- Investigate unexpected layout shift or focus differences.

## Performance

- Measure exact same conditions and track asset sizes.
- Avoid huge screenshot sets without targeted purpose.

## Accessibility

- Check zoom, keyboard, mobile touch and accessible states.

## Browser support

Inspect the installed dependency and actual target browsers; use a static/native fallback where appropriate.
