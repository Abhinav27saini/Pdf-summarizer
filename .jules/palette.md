## 2024-07-07 - Custom Streamlit HTML Components Lack Accessibility
**Learning:** When using `unsafe_allow_html=True` in Streamlit to create custom interactive elements like buttons (e.g. for copying to clipboard via JS injection), these components lack the built-in accessibility features (like `aria-label`) that native Streamlit components might have or that would normally be added to standard web development components.
**Action:** Always manually add appropriate ARIA attributes (like `aria-label`) when constructing custom HTML string components in Streamlit applications.
