# Accessible modal and focus restoration

Use a native modal dialog or a verified primitive with keyboard focus, Escape and explicit close.

Modal opening should move focus to an appropriate inside control, isolate background interactions, and restore focus to the invoking element on close when still present. Use a nonmodal panel if background interaction is required. Test actual assistive tech and keyboard behavior rather than assuming attributes guarantee accessibility.

## Use for

- Preferences
- Confirmation
- Small focused task

## Avoid when

- Long multi-page workflow
- Nonblocking notifications

## Steps

- Use dialog.showModal or a tested library primitive.
- Include a descriptive heading, close button and accessible labeling.
- Restore focus deliberately on close.
- Exercise Tab, Shift+Tab, Escape and repeated open/close.

## Performance

- Avoid animating layout while focus changes.

## Accessibility

- Retain keyboard access and visible labels.
- Do not manually hide focusable focused elements.

## Browser support

Native dialog support varies by older browser; test platform accessibility and fallback.
