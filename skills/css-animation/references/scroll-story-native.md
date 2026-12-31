# Native scroll-linked storytelling

Tie decorative arrival progress to viewport position using progressive enhancement.

Use normal document flow as the baseline. Scroll-driven animations are appropriate when progress communicates narrative emphasis; they must not hide necessary content. Prefer a view timeline with feature detection for simple arrival effects, and use normal CSS fallback when unsupported.

## Use for

- Cinematic landing page
- Editorial story

## Avoid when

- Forms
- Critical navigation
- Long scroll traps

## Steps

- Sequence content in semantic order.
- Create a static visual first.
- Add small transform/opacity changes within a supported view timeline.
- Check scroll reversal, keyboard jumps, layout shifts and reduced motion.

## Performance

- Reserve media dimensions; avoid scroll listeners if CSS works.

## Accessibility

- Content remains visible in ordinary flow.
- No forced scroll speed or hidden sections.

## Motion specification

- trigger: Element enters viewport
- initial: Static layout; slightly muted decoration only
- intermediate: Progress follows scroll position
- final: Full visual intensity
- duration: Scroll range entry 0–90%; not fixed time
- delay: 0
- easing: linear progress
- stagger: none
- exit: Reverse naturally when scrolled backward
- interruption: Native scroll determines source of truth
- repeated: Latest input wins; never queue obsolete animations.
- touch: Native momentum; no custom wheel interception
- mobile: Small offset, static on unsupported browser
- reduced motion: No scroll motion; fully visible
- cost: Low composited properties; test on low-end devices
- alternatives: Static CSS, GSAP ScrollTrigger for complex choreography

## Browser support

Progressive enhancement with @supports; static fallback on incompatible browsers.
