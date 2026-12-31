# Adapt motion to the existing technology and visual rhythm

Choose the installed motion system, existing timing/easing and accessible state transitions instead of adding competing libraries.

Inventory actual imports and package dependencies, existing motion tokens and navigation lifecycles. Start with CSS for simple feedback; reuse Motion, GSAP or a current library for established patterns only. Preserve semantics and real state ownership; animate only the presentation layer. Match brand rhythm and scope new effects to relevant surfaces.

## Use for

- Existing project animation tuning
- Complex interaction polish

## Avoid when

- Unapproved dependency
- Animation obstructs a primary task

## Steps

- Identify installed motion packages and current lifecycle.
- Read existing durations and easing from tokens or actual components.
- Select the smallest compatible pattern and define its interruption rules.
- Implement in a scoped component; ensure cleanup and static fallback.
- Test rapid interaction, route change, touch and reduced motion.

## Performance

- Avoid duplicate animation engines and continuous offscreen work.
- Profile compositor and JS costs.

## Accessibility

- Do not use animation as only state feedback.
- Respect preferences, focus and interaction timing.

## Motion specification

- trigger: Existing component state or confirmed interaction
- initial: Observed current UI state
- intermediate: Small reversible visual feedback
- final: Real target state remains available
- duration: Match existing duration token; start 120–250ms only when none exists
- delay: 0; no artificial waiting
- easing: Reuse project easing
- stagger: None unless meaningfully sequenced
- exit: Return or cancel using component lifecycle
- interruption: Retarget actual current state
- repeated: Latest real input wins; never queue obsolete user actions.
- touch: Native tap and keyboard equivalents
- mobile: Prefer simple opacity/color; avoid heavyweight effects
- reduced motion: Disable nonessential movement, retain state
- cost: Low for local CSS; measure library/scroll cost
- alternatives: Instant state, CSS transition, Existing library primitive

## Browser support

Inspect the installed dependency and actual target browsers; use a static/native fallback where appropriate.
