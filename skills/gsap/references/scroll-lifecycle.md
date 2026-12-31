# Scroll effects that preserve route, history and native input

Enhance scroll storytelling while preserving normal input, route restoration and animation cleanup.

When an existing project uses ScrollTrigger, Lenis or router lifecycle hooks, follow its existing initialization, refresh and cleanup model. Never replace document scrolling with an untested global manager. Make sure jump links, back/forward restoration and focus navigation continue to work.

## Use for

- Portfolio enhancement
- Story section

## Avoid when

- Forms
- Navigation-heavy apps
- Incompatible smooth scrolling

## Steps

- Inspect existing scroll container and restoration behavior.
- Add an effect only within intended component and static fallback.
- Use scoped triggers and refresh after real layout changes.
- Clean up on unmount and verify history, keyboard and touch.

## Performance

- One scroll engine, bounded triggers and minimal pinning.

## Accessibility

- No scroll traps; prefer native motion-free navigation.

## Motion specification

- trigger: Scroll position or existing route event
- initial: Ordinary document flow
- intermediate: Optional local transform mapped to progress
- final: Full content visible with stable geometry
- duration: Defined by actual scroll range
- delay: 0; no artificial waiting
- easing: Linear progress
- stagger: None unless meaningfully sequenced
- exit: Reverse with scroll and clean on exit
- interruption: Latest scroll/route state; cancel stale triggers
- repeated: Latest real input wins; never queue obsolete user actions.
- touch: Native touch scroll
- mobile: Disable optional heavy pinning
- reduced motion: No nonessential scroll motion
- cost: Medium; measure layout and event work
- alternatives: Static layout, Native scroll timeline, Existing CSS transition

## Browser support

Inspect the installed dependency and actual target browsers; use a static/native fallback where appropriate.
