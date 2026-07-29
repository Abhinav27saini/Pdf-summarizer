## 2024-05-18 - Accessible dynamic copy button
**Learning:** Dynamic Streamlit buttons with emojis (like Copy -> Copied) often lose accessibility if `innerText` is used, and a static `aria-label` hides the dynamic state change from screen readers.
**Action:** Always use native text, hide decorative emojis with `<span aria-hidden="true">`, and update state via `innerHTML` instead of `innerText` to preserve a11y tags.
