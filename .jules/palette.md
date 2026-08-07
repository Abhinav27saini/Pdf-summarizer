## 2024-06-25 - Copy Button Accessibility

**Learning:** When adding accessibility to elements with dynamically changing text (like a 'Copy' button that turns to 'Copied!'), a static `aria-label` will override the dynamic text for screen readers. Modifying `innerHTML` via JavaScript instead of `innerText` allows decorative elements (like emojis) to be wrapped in `<span aria-hidden="true">` while keeping the dynamic text accessible.

**Action:** Avoid static `aria-label` on buttons with dynamic text. Use `innerHTML` to inject accessible HTML wrappers (like `aria-hidden` spans) around decorative icons alongside text content.
