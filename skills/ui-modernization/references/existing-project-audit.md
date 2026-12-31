# Existing project design and behavior baseline

Audit a working site/app before visual refinement without replacing its architecture.

Start from what exists: repo instructions, dirty diff, dependency manifest, routes, design-token sources, actual rendered views and functional outcomes. Separate detected facts from assumptions. Static source parsing can suggest tokens and components, but not verify computed styles or functional behavior. Prefer scoped reversible changes; do not run a new-project questionnaire when the user requests a clear tune-up.

## Use for

- Existing website
- Working React app
- Polish or redesign

## Avoid when

- No project access
- Unclear requested scope

## Steps

- Inspect existing files and user changes without overwriting.
- Run existing build/test commands and capture baseline target screens.
- Collect a bounded frontend snapshot and detected style/motion evidence.
- Identify one or more candidate components and their state/route contracts.
- Define specific preservation checks and rollback checkpoints.

## Performance

- Do not install analysis dependencies into the target app.
- Profile only affected expensive features.

## Accessibility

- Confirm keyboard, theme, responsive and reduced-motion baseline.
- Preserve semantic controls and task outcomes.

## Browser support

Inspect the installed dependency and actual target browsers; use a static/native fallback where appropriate.
