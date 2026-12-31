# Model-specific creative prompt adapter contract

Adapt independent creative shot plans to the actual provider/version, with explicit unavailable capabilities.

Keep creative intent separate from provider-specific parameters. Record model/version, supported input kinds, duration/aspect controls, expected output and validation. Use authorized inputs only; do not assume one syntax across video providers. If no model/tool is connected, deliver a production plan rather than fake generated footage.

## Use for

- Professional video
- Shot generation
- Hybrid campaign

## Avoid when

- Unavailable provider
- Protected scene reproduction

## Steps

- Define independent shot and rights-approved references.
- Verify supported controls in model documentation.
- Translate only fields supported by actual version.
- Run one test shot, inspect output and adjust.
- Record render status and actual output metadata.

## Performance

- Limit expensive generation batches and render preview first.

## Accessibility

- Captions and static alternative for meaningful media.

## Prompt template

```text
Creative intent: [original shot]. Actual model/version: [verified]. Authorized input: [asset]. Supported controls: [verified fields]. Output and QA: [duration, aspect, continuity, rights, metadata]. If unavailable, document the generation gap.
```

## Browser support

Inspect the installed dependency and actual target browsers; use a static/native fallback where appropriate.
