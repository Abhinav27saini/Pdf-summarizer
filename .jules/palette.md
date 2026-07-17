
## 2026-07-17 - Dynamic Accessibility Updates in Streamlit
**Learning:** When dynamically updating text inside custom HTML components (like a 'Copy' button changing to 'Copied!') in Streamlit via JavaScript, replacing `innerText` overwrites and destroys embedded accessibility tags (such as `<span aria-hidden="true">`). Additionally, using manual string replacements for JavaScript string interpolation can introduce vulnerabilities; `json.dumps()` is safer.
**Action:** Use `innerHTML` instead of `innerText` to preserve nested tags when updating states, and consistently serialize dynamic text via `json.dumps(text).replace('<', '<')` instead of template literals.
