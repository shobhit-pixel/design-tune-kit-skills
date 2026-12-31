# Theme variants and semantic color role audit

Retain existing light/dark semantic color roles and contrast when improving visual hierarchy.

Inspect actual variant providers, root attributes, CSS variables and computed colors. A token name alone does not prove the effective color or contrast. Prefer adjusting semantic component usage and spacing; if changing tokens, review every affected consumer and all relevant states.

## Use for

- Existing design systems
- Dark mode
- Component polish

## Avoid when

- Unverified global color replacement

## Steps

- Identify theme mechanism and actual computed color roles.
- Check foreground/background pairs for actions, focus, errors and text.
- Use existing semantic classes and preserve theme switch.
- Test light, dark, high contrast where relevant and local component states.

## Performance

- Avoid duplicating theme state or heavy re-rendering.

## Accessibility

- Never rely solely on color to communicate state.

## Browser support

Inspect the installed dependency and actual target browsers; use a static/native fallback where appropriate.
