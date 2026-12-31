# Spring-based React state transitions

Use state-driven spring motion for small UI feedback and natural reversals without arbitrary bounce.

A spring responds to a target and velocity. Choose stiffness and damping relative to desired settling behavior, not appearance alone; a control should converge quickly and remain available during movement. Keep the state boolean or enum separate from the visual interpolation. Use Motion's reduced motion support and avoid exaggerated translation.

## Use for

- State badges
- Toggles
- Shared visual indicators

## Avoid when

- Essential animation that blocks task completion

## Steps

- Define state and final values.
- Choose spring parameters; preview rapid toggles.
- Avoid changing hit target or using motion to communicate alone.
- Apply reduced motion and verify controls with keyboard.

## Performance

- Animate transform and opacity; avoid animating large layout trees.

## Accessibility

- Provide text/semantic state independent of decoration.

## Motion specification

- trigger: React state updates
- initial: Current scale and opacity
- intermediate: Spring settles toward target
- final: Target scale/opacity
- duration: Spring settling time; not fixed
- delay: 0
- easing: Stiffness 380, damping 30 as starting point
- stagger: none
- exit: Retarget base state
- interruption: Allow latest React state to retarget; avoid queues
- repeated: Latest input wins; never queue obsolete animations.
- touch: State changes from tap or keyboard
- mobile: Small local transform only
- reduced motion: Instant change, no scale
- cost: Low for an isolated marker
- alternatives: CSS transition, No movement

## Browser support

Check target browser versions and devices; use semantic/static fallback.
