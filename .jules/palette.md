## 2024-08-04 - Screen Reader Compatibility for Dynamic Text
**Learning:** When adding `aria-hidden` spans around decorative elements (like emojis) inside a button with dynamic text (like a "Copy" / "Copied!" button), using `innerText` in JavaScript to update the text will destroy the HTML spans and remove the accessibility fix.
**Action:** When dynamically updating text inside custom Streamlit HTML buttons via JavaScript, modify `innerHTML` instead of `innerText` to ensure embedded accessibility tags (like `<span aria-hidden="true">`) are preserved.
