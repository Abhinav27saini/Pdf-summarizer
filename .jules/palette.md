## 2026-08-17 - Dynamic Button Accessibility
**Learning:** For dynamic text elements (like 'Copy' -> 'Copied!'), using a static `aria-label` overrides the text and hides the dynamic state from screen readers.
**Action:** Let screen readers read the native text, wrap decorative emojis in `<span aria-hidden="true">`, and update state via `innerHTML` (not `innerText`) so the `aria-hidden` attributes are preserved when the text changes.
