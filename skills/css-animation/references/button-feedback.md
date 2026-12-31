# Purposeful button microinteractions

A subtle reversible hover and press signal confirms that a control is interactive without changing layout.

Keep hover optional and never make important information hover-only. Use native buttons or links. Distinguish keyboard focus from decorative motion; press feedback follows input quickly and should not delay the real action.

## Use for

- Buttons
- Navigation
- Cards

## Avoid when

- High-stakes actions delayed by animation

## Steps

- Choose normal, hover, focus, disabled and pressed visual states.
- Animate transform and color without changing hit target.
- Limit hover effects to fine-pointer devices.
- Test fast click, keyboard and reduced motion.

## Performance

- Avoid height/width animation and heavy blur.

## Accessibility

- Focus-visible outline stays intact.
- No hover-only labels.

## Motion specification

- trigger: Hover, focus and pointer press
- initial: Base style
- intermediate: Translate up 2px on fine-pointer hover
- final: Original state after exit
- duration: 140–160 ms
- delay: 0
- easing: ease-out
- stagger: none
- exit: Return promptly to base
- interruption: CSS transitions retarget from current interpolated state
- repeated: Latest input wins; never queue obsolete animations.
- touch: Press remains available; no hover dependency
- mobile: Avoid unnecessary movement on touch
- reduced motion: No translation or duration; retain color/focus
- cost: Low; avoid expensive paint effects
- alternatives: No motion, color/focus only, WAAPI for explicit cancellation

## Browser support

Check target browser versions and devices; use semantic/static fallback.
