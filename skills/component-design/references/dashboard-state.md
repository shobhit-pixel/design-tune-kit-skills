# Complex React workspace and state model

Build data-heavy React interfaces with clear route state, server data and predictable interaction states.

Keep server data authoritative and make the URL represent shareable filters. Derive display values rather than duplicating them. Model loading/error/empty/success and optimistic mutation outcomes explicitly; reconcile writes with server response. Use stable identifiers and virtualize only if measured rendering cost warrants it.

## Use for

- React web application
- Admin dashboard
- Data explorer

## Avoid when

- Static brochure with no dynamic data

## Steps

- Map boundary between URL, remote data and local UI state.
- Choose one owner for each state and calculate dependent values.
- Implement loading, empty, error and retry paths.
- Test concurrency, pagination, permission enforcement and back navigation.

## Performance

- Memoize only measured hot paths; paginate data.
- Avoid unnecessary large client payloads.

## Accessibility

- Keyboard-accessible controls and native semantics.
- Announce asynchronous changes where useful.

## Browser support

Check target browser versions and devices; use semantic/static fallback.
