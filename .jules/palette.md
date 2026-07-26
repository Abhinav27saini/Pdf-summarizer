## 2024-07-26 - Dynamic Text Changes Overwriting Accessibility Tags
**Learning:** When dynamically updating text inside custom Streamlit HTML buttons via JavaScript, modifying `innerText` will strip out embedded HTML tags like `<span aria-hidden="true">` used for accessibility around decorative emojis.
**Action:** Always modify `innerHTML` instead of `innerText` when updating button text state to ensure embedded accessibility tags are preserved.
