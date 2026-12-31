# Functional preservation gates for visual-only changes

Use observed behavior and explicit acceptance checks to prevent silent regressions from aesthetic changes.

Record priority journey inputs, outputs, routes, state transitions and existing errors before the edit. After the change, rerun the same tests and inspect code diffs. Static profile comparisons can identify absent tokens or dependencies but cannot prove functionality. Preserve handling, validation, auth and API contracts unless explicitly in scope.

## Use for

- Existing project tuning
- Design changes

## Avoid when

- Claiming functionality solely from screenshots

## Steps

- Record baseline build and known failures.
- Preserve handlers/props/route contracts and data schemas.
- Compare before/after rendered workflows, not only visual surfaces.
- Check git diff for unrelated changes and unexpected dependency updates.
- Label unperformed testing and resolve new failures.

## Performance

- Reuse existing tests and target meaningful paths.

## Accessibility

- Exercise form errors, focus restoration and reduced motion.

## Browser support

Inspect the installed dependency and actual target browsers; use a static/native fallback where appropriate.
