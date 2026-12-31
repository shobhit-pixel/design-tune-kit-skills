# Theming functional accessible component primitives

Restyle existing dialogs, menus and interactive primitives without losing their accessible behavior.

Headless and design-system components separate visual presentation from interaction semantics. Keep existing triggers, focus trapping, Escape and return-focus, aria state, disabled behavior and portal boundaries. Modify supported class/slot/variant APIs or theme overrides; do not replace a tested primitive with an inert lookalike.

## Use for

- Dialog polish
- Menu styling
- Component design

## Avoid when

- Replacing existing accessible controls

## Steps

- Identify actual primitive and its version.
- Map current interaction states and supported style hooks.
- Apply token-aware variant changes only.
- Test keyboard and focus behavior, touch and repeated interaction.

## Performance

- Avoid heavy animation of modal trees.

## Accessibility

- Maintain names, roles, focus order and dismissal.

## Browser support

Inspect the installed dependency and actual target browsers; use a static/native fallback where appropriate.
