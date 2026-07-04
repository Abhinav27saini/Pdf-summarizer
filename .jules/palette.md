## 2024-05-24 - Accessibility patterns in Streamlit custom HTML components
**Learning:** This app heavily relies on custom HTML strings rendered via `st.markdown(..., unsafe_allow_html=True)` to create custom UI elements like cards and stats bars. These elements lack native accessibility support.
**Action:** Always ensure any custom HTML injected this way includes appropriate ARIA attributes (e.g., `aria-hidden="true"` for decorative elements, `role="group"` and `aria-label` for logical containers) to maintain accessibility parity with native components.
