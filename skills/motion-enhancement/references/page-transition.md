# Page transitions without navigation regressions

Give route changes continuity while keeping correct navigation, focus and history.

Use normal route rendering first. If a platform supports View Transition API, enhance a short visual continuity change; otherwise use a minimal opacity transition or none. Do not delay history, focus restoration or scroll restoration for visual spectacle. Shared IDs must be unique; interrupted navigation cancels visual work.

## Use for

- Portfolio
- Editorial pages
- App navigation

## Avoid when

- Large modal tasks
- Urgent flows

## Steps

- Keep link behavior and URL changes correct.
- Use feature detection and stable unique transition names.
- Set title, focus and scroll behavior on navigation.
- Test back/forward, interrupted route changes and reduced motion.

## Performance

- Avoid screenshots of huge pages or long overlays.

## Accessibility

- Restore heading/landmark focus when appropriate; preserve keyboard navigation.

## Motion specification

- trigger: Successful route transition
- initial: Current route visible
- intermediate: Optional short crossfade or shared element
- final: New route available
- duration: 150–250 ms
- delay: 0
- easing: ease-out
- stagger: none
- exit: Remove prior presentation promptly
- interruption: Cancel or skip transition on second navigation
- repeated: Latest input wins; never queue obsolete animations.
- touch: Normal tap navigation
- mobile: No full-page motion on small devices
- reduced motion: Navigate without transition
- cost: Medium for large snapshots
- alternatives: Native navigation, Opacity-only transition

## Browser support

Check target browser versions and devices; use semantic/static fallback.
