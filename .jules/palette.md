## 2024-07-08 - Streamlit Accessibility Attributes
**Learning:** When writing custom HTML components in the Streamlit frontend (using `unsafe_allow_html=True`), explicitly include ARIA attributes (`aria-label`, `aria-hidden`, `role`) for accessibility, as native widgets lack robust out-of-the-box a11y support. For native Streamlit interactive components, use the `help` parameter to provide tooltips.
**Action:** Always verify that custom HTML components have ARIA attributes and native interactive elements utilize the `help` parameter to aid user accessibility and understanding.
