# Media export verification and delivery

Verify actual media metadata, playback, captions and target format rather than claiming a render from a plan.

Use ffprobe on a local authorized file to confirm duration, dimensions, codecs, frame rate and stream presence. Inspect representative frames and playback for artifacts; verify captions, color tags and audio intelligibility. Keep editable master and delivery encode separate; choose exact encoding settings from the agreed platform.

## Use for

- Final delivery
- Social masters
- Web embed

## Avoid when

- Untrusted remote media input

## Steps

- Confirm delivery dimensions, duration, frame rate and audio expectations.
- Run ffprobe on an authorized local file.
- Compare actual metadata with specification and review playback.
- Deliver verified files and document any missing export.

## Performance

- Use appropriate web encode and poster; preserve master.

## Accessibility

- Check caption timing, safe margins and playback controls.

## Browser support

Check target browser versions and devices; use semantic/static fallback.
