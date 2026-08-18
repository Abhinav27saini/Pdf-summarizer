## 2024-05-15 - Dynamic Screen Reader Status for Buttons
**Learning:** When a button's text changes dynamically (like "Copy" turning into "Copied!"), setting a static `aria-label` will override the native text content and prevent screen readers from announcing the state change.
**Action:** Rely on the button's native text content for screen readers, hide decorative visual icons using `<span aria-hidden="true">`, and update the button's DOM via `innerHTML` (instead of `innerText`) to ensure the accessibility tags are preserved during the text transition.
