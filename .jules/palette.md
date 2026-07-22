## 2024-06-25 - Dynamic Text Accessibility for Streamlit Icons
**Learning:** When using custom HTML in Streamlit (`st.markdown(..., unsafe_allow_html=True)`) to render interactive components like buttons with emojis, dynamically updating the text via JavaScript `innerText` breaks accessibility tags (like `<span aria-hidden="true">` around decorative emojis).
**Action:** Always use `innerHTML` instead of `innerText` when dynamically modifying elements that contain embedded accessibility tags to ensure they are preserved during state changes.
