# Website generation prompt with acceptance checks

Give a coding agent an original structured brief that results in working functionality, not just an attractive screenshot.

Specify audience, existing architecture, data, critical flows, content and constraints. Define visual roles and effect behavior after selecting creative direction. Require responsive preview, real functional tests and honest final delivery; copy neither a proprietary site nor private code.

## Use for

- New website
- Existing project refinement

## Avoid when

- Requests to reproduce licensed assets without rights

## Steps

- Fill brief and inspect current repo.
- Describe original layout, content and functional scope.
- Add motion/mobile/accessibility requirements, fallback and performance budget.
- Run actual build/tests and disclose any gaps.

## Performance

- Avoid unnecessary packages; measure effects.

## Accessibility

- Include keyboard, focus, contrast and reduced-motion tests.

## Prompt template

```text
Build [project] for [audience] to accomplish [goal]. Preserve [existing stack] and [brand rules]. Implement [critical journeys], data/error states, responsive hierarchy and original visual system. Motion: [purpose, trigger, timing, fallback]. Test [build, viewports, keyboard, functional pathways]. Report verified outputs, sources, licenses and limitations.
```

## Browser support

Check target browser versions and devices; use semantic/static fallback.
