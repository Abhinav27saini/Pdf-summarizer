## 2024-06-25 - Dynamic Button Accessibility
**Learning:** When using JavaScript to dynamically toggle text inside buttons (e.g., changing 'Copy' to 'Copied!'), using `innerText` will strip out internal HTML tags like `<span aria-hidden="true">` which are used to hide decorative emojis from screen readers.
**Action:** Use `innerHTML` instead of `innerText` when updating the content of dynamically changing elements, to preserve any embedded accessibility tags.
