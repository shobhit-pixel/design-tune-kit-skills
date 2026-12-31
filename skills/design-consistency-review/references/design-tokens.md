# Semantic design tokens and type scale

Define color roles, density, typography and interaction tokens that travel across themes.

Separate primitive values from semantic variables: surface, text, accent, border, error, focus. Use a constrained type hierarchy and spacing rhythm. Check foreground/background pairs in both themes and respect browser zoom. Document brand colors and avoid using accent color for every decoration.

## Use for

- App design system
- Website
- Brand system

## Avoid when

- One-off isolated graphic

## Steps

- Inventory required roles and semantic states.
- Choose palette primitives and map contextual tokens.
- Define type sizes, line heights and spacing increments.
- Test contrast and changed theme in component states.

## Performance

- Use CSS custom properties rather than re-rendering all components.

## Accessibility

- Never use color alone for status.
- Ensure visible focus and text contrast.

## Browser support

Check target browser versions and devices; use semantic/static fallback.
