# Interruptible Web Animations API transitions

Make repeated visibility changes converge to the latest state without dangling promises.

A running animation is presentation, not the source of interaction state. Preserve an explicit final state, read a current visual value before replacing the old animation, cancel the old effect and swallow expected cancellation rejection. Keep semantic visibility, pointer behavior and focus ownership coherent.

## Use for

- State feedback
- Disclosure appearance
- Reversible reveal

## Avoid when

- Critical content initially hidden behind animation

## Steps

- Read the current interpolated value.
- Cancel previous effect and establish target semantics.
- Start a fresh animation only if motion is desired.
- Remove animation ownership when finished; test rapid toggles.

## Performance

- Animate compositable properties; avoid repeated reads/writes in loops.

## Accessibility

- Move focus out before hiding focused content.
- Honor reduced motion.

## Motion specification

- trigger: Visibility state change
- initial: Current opacity
- intermediate: Interpolate from current computed value
- final: Requested opacity and semantics
- duration: 180 ms
- delay: 0
- easing: ease-out
- stagger: none
- exit: Reverse from current visual value
- interruption: Cancel previous Animation and catch AbortError
- repeated: Latest input wins; never queue obsolete animations.
- touch: Same state activation by click/tap
- mobile: Limit to small elements
- reduced motion: Set target instantly
- cost: Low opacity animation; computed style may require style flush
- alternatives: CSS transitions, Motion layout state

## Browser support

Check target browser versions and devices; use semantic/static fallback.
