## 2024-05-24 - Preserving ARIA tags during DOM updates
**Learning:** When adding accessibility tags like `<span aria-hidden="true">` to decorative emojis in Streamlit custom HTML components that update their state via JavaScript, modifying `innerText` will strip the HTML tags and break the accessibility features.
**Action:** Always use `innerHTML` when dynamically updating text inside custom HTML components to ensure that embedded accessibility tags are preserved during state changes.
