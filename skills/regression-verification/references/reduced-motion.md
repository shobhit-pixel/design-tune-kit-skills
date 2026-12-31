# Reduced motion without lost functionality

Respect operating-system preferences and provide equivalent static content, controls and state feedback.

Reduced motion is not a global instruction to hide content. Disable large parallax, automatic movement and shake; retain instantaneous state clarity. Provide pause for ongoing media and avoid flashing. Include preference handling in CSS and JS where applicable.

## Use for

- All motion projects
- Hero videos
- Interactive effects

## Avoid when

- Disabling essential controls

## Steps

- List all nonessential movement.
- Add prefers-reduced-motion CSS guards and appropriate JS hooks.
- Provide static composition and visibility when animation is disabled.
- Check preference toggling and mobile interaction.

## Performance

- Skip expensive loops and offscreen animation.

## Accessibility

- Retain semantic state and focus.
- Make autoplay optional and avoid sudden large motion.

## Browser support

Check target browser versions and devices; use semantic/static fallback.
