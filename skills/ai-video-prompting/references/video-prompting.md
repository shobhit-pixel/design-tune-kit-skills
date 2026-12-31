# Model-specific video shot prompts

Write original shot prompts that distinguish text-to-video and image-to-video requirements.

For text-to-video specify subject, action, environment, composition, lighting, camera behavior and progression. For image-to-video, the reference establishes appearance; prioritize what moves and how. Use model-specific supported controls after inspecting official documentation, verify duration and aspect ratio, and do not assume generic syntax for negative prompts or audio.

## Use for

- Generated shots
- Product advertisement
- Cinematic sequence

## Avoid when

- Protected footage replication
- Unsupported model syntax

## Steps

- Choose available model and check official guide.
- Specify one coherent shot and concrete movement.
- Supply approved visual references when needed; separate editable text.
- Run a short test and record model, inputs and limitations.

## Performance

- Prototype one shot before expensive batches.

## Accessibility

- Use captions where relevant; avoid unsafe flashing.

## Prompt template

```text
Model: [actual model/version]. Input: [text or approved reference]. Subject/action: [concrete]. Setting/light: [clear]. Framing/camera: [motivated movement]. Temporal progression: [start, change, end]. Continuity: [locked details]. Output: [supported duration/aspect]. Use only supported controls; separately edit precise text.
```

## Browser support

Check target browser versions and devices; use semantic/static fallback.
