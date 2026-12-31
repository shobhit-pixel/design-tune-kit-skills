# Accessible validation and resilient forms

Build forms with explicit labels, clear errors, safe submission and recoverable states.

Use native input types and visible labels; validate format client-side for feedback, but enforce security and validation on the server. Prevent accidental duplicate submits without trapping the user, preserve input on network error, and distinguish pending server success from confirmed completion.

## Use for

- Appointment inquiry
- Account forms
- Checkout

## Avoid when

- Collecting unnecessary personal data

## Steps

- Define minimum required data and backend contract.
- Associate labels and field errors with inputs.
- Include submitting, failure, retry and confirmed states.
- Exercise keyboard, mobile and failed network submissions.

## Performance

- Avoid per-keystroke network calls; debounce optional lookups.

## Accessibility

- Use inline errors and summary focus for multi-field error cases.
- Never rely only on placeholder or color.

## Browser support

Check target browser versions and devices; use semantic/static fallback.
