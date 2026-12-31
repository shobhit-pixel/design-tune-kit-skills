# Animated button treatments

Six glowing button effects for prominent actions: aurora fill, comet border, glass orbs, rising glow, centre bloom and pulse rings.

These are decoration on top of ordinary button feedback. Give one treatment to the main action and quieter ones to others; a screen where everything glows has no hierarchy. Each effect is layered paint behind a real button or link: a moving gradient, an animated conic-gradient border, blurred radial gradients, or rings drawn by pseudo-elements. Text stays on a solid deep colour so contrast does not depend on the animation frame. In an existing project use its palette and radius, and add these only when the user asks for this kind of effect.

## Use for

- Landing page call to action
- Creative or developer tool sites
- Voice, record or demo actions that should draw attention

## Avoid when

- Dense dashboards and forms
- Destructive or high-stakes actions
- A brand with a restrained style
- Many such buttons visible at once

## Steps

- Pick the single most important action and one treatment for it.
- Keep a real button or link and its accessible name.
- Put effects on pseudo-elements or backgrounds with pointer-events off.
- Run loops only without a reduced-motion preference and make the resting state complete for touch.
- Check text contrast, focus outline and hit area in every theme.

## Performance

- Few animated instances at once; blur and box-shadow repaint every frame.
- Prefer translate, rotate and scale; test on a low-end phone.

## Accessibility

- White on deep colours; check the lightest point of every gradient.
- Keep the focus-visible outline.
- Continuous motion longer than five seconds needs a way to pause it (WCAG 2.2.2).

## Motion specification

- trigger: Idle loop, hover, focus and press
- initial: Finished resting style
- intermediate: Colour, border light or rings in motion
- final: Loops; hover effects return on exit
- duration: 0.35-0.5 s hover; 2.4-6 s loops
- delay: 0
- easing: ease; linear for loops
- stagger: none
- exit: Return promptly to base
- interruption: CSS transitions retarget; loops are independent of the click
- repeated: Latest input wins; never queue obsolete animations.
- touch: Press remains available; no hover dependency
- mobile: Resting loop only; no hover dependency
- reduced motion: No loops or movement; static colour and glow
- cost: Medium: blur and shadow painting
- alternatives: Static gradient, Plain button feedback

## Browser support

@property animates the comet border in current browsers; elsewhere the border stays still.
