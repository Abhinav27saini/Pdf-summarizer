## 2024-05-24 - Accessibility for Dynamic Text Buttons
**Learning:** When adding accessibility to elements with dynamically changing text (like a 'Copy' button that turns to 'Copied!'), using `innerHTML` instead of `innerText` in JS is required to preserve embedded accessibility tags (like `<span aria-hidden="true">` around decorative emojis). Do not use static `aria-label` as it overrides the dynamic text for screen readers.
**Action:** Use `innerHTML` and explicitly wrap decorative emojis in `aria-hidden` spans when updating button states dynamically.
