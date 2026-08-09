## 2024-05-20 - Dynamic Text Accessibility
**Learning:** Setting static aria-labels on dynamically changing text elements (like 'Copy' -> 'Copied!') overrides the text for screen readers. Modifying innerText removes embedded accessibility tags.
**Action:** Rely on native text content, hide decorative icons with aria-hidden="true", and use innerHTML to preserve a11y tags during JS state changes.
