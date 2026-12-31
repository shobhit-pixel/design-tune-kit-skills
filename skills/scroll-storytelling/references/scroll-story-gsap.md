# GSAP ScrollTrigger lifecycle and choreography

Coordinate multiple scroll-linked reveals and clean up timeline state when routes change.

Choose GSAP where a sequence genuinely needs shared timing, scrub or advanced orchestration. Derive start/end from layout and refresh when meaningful size changes occur. Scope selectors to a component, use matchMedia for breakpoints/preference, and revert on unmount. Do not use pinning as a substitute for content hierarchy.

## Use for

- Animated landing page
- Scroll narrative

## Avoid when

- Low-cost static service pages
- User input workflows

## Steps

- Prototype static story and scroll semantics.
- Register ScrollTrigger and create a scoped matchMedia context.
- Use minimal transform movement and scrub based on scene progress.
- Revert on teardown and verify resize, route change and rapid scroll.

## Performance

- Avoid many simultaneous pins; limit layers.
- Benchmark mobile and CPU throttling.

## Accessibility

- Disable nonessential scene movement when reduced motion is enabled.
- No forced scrolling.

## Motion specification

- trigger: Scroll position enters trigger range
- initial: 24px offset
- intermediate: Scrub toward settled position
- final: 0px offset
- duration: Between viewport start/end positions
- delay: 0
- easing: linear for scroll progress
- stagger: none
- exit: Reverse with scrolling
- interruption: Recompute trigger geometry on refresh; revert on teardown
- repeated: Latest input wins; never queue obsolete animations.
- touch: Native touch scrolling
- mobile: Static at small widths
- reduced motion: Do not mount animation
- cost: Medium; pins and simultaneous layers raise cost
- alternatives: Native scroll timeline, Static layout

## Browser support

Check target browser versions and devices; use semantic/static fallback.
