## 2024-08-06 - Accessible dynamic buttons with embedded emojis
**Learning:** When dynamically updating text inside custom HTML buttons with decorative emojis, using `innerText` strips out embedded accessibility tags (like `<span aria-hidden="true">`), causing screen readers to incorrectly read the decorative characters along with the new text.
**Action:** Use `innerHTML` to update dynamic button states, ensuring that decorative emojis are wrapped in `<span aria-hidden="true">` to preserve proper accessibility while visually changing the text.
