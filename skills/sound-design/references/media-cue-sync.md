# Media-clock synchronized visuals

Synchronize visual states to original or licensed timestamp cues using media playback time, not wall clock.

Use a cue array derived from authorized media or original timing. The media currentTime is authoritative; derive the current cue on each relevant event and render animation only while playing. Handle seek, pause, replay and variable playback rates without accumulating drift. Playback is user-initiated when audio is audible.

## Use for

- Original soundtrack visuals
- Website plus video
- Timed motion graphics

## Avoid when

- Protected music recreation
- Autoplaying sound

## Steps

- Prepare authorized sorted cue timestamps.
- Read media.currentTime; resolve last active cue.
- Update on play, pause, seek, timeupdate and end.
- Test seeks backward, replay and reduced-motion static cue rendering.

## Performance

- Avoid visual render when hidden or paused.
- For large cue lists use binary search.

## Accessibility

- User controls playback, mute and pause.
- Offer reduced-motion mode and caption meaningful audio.

## Motion specification

- trigger: Media time crosses cue boundary
- initial: Active cue derived from current time
- intermediate: Optional bounded cue transition
- final: Current cue state
- duration: Cue-specific, never delays media
- delay: 0
- easing: Linear or short ease-out
- stagger: none
- exit: Pause retains correct cue; reset on seek
- interruption: Render latest media time; no queued timer chain
- repeated: Latest input wins; never queue obsolete animations.
- touch: Require explicit user play
- mobile: Low-cost static states
- reduced motion: Disable visual pulse/movement
- cost: Low for small cue lists and small overlays
- alternatives: Static cues, Frame-accurate offline animation

## Browser support

Check target browser versions and devices; use semantic/static fallback.
