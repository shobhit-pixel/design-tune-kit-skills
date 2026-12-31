# Guard framework and dependency drift during design changes

Prevent unnecessary framework migrations, duplicate packages and breaking component API changes during visual tuning.

A design enhancement should normally reuse what the project already depends on. Manifests are evidence rather than a complete import graph, so inspect actual component imports and versions. New dependencies require explicit approval and justification; preserve lockfile, deployment and existing rendering strategy.

## Use for

- Existing apps
- Design system enhancement

## Avoid when

- Approved product architecture migration

## Steps

- Inspect package manifest and lockfile; compare actual imports.
- Match proposal to installed components and APIs.
- Prefer small CSS/variant enhancements without new packages.
- If a dependency is necessary, explain cost, licensing and alternatives before approval.
- Review manifest/lockfile diff and rerun build/tests.

## Performance

- Minimize bundle and duplicate runtime costs.

## Accessibility

- Do not replace accessible primitives with weaker visual wrappers.

## Browser support

Inspect the installed dependency and actual target browsers; use a static/native fallback where appropriate.
