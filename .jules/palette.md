## 2024-05-31 - Tooltips and ARIA for Custom HTML Streamlit Components
**Learning:** Native Streamlit components need the `help` argument to surface tooltips for icon-heavy UI. For custom injected HTML, adding explicit `aria-label`, `title`, and `aria-hidden` attributes significantly improves screen reader clarity, particularly to silence repetitive decorative icons.
**Action:** When injecting HTML in Streamlit (`unsafe_allow_html=True`), manually author accessibility tags (like ARIA attributes) because native a11y wrappers won't apply to injected strings.
