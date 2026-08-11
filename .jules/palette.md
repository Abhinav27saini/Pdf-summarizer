## 2024-05-19 - [Accessibility] Hiding Decorative Icons

**Learning:** When using emoji or custom icons purely for decoration next to text (like a clipboard next to "Copy"), screen readers may read the icon out loud, causing noise. Furthermore, updating the text via JS `.innerText` wipes out any span wrappers used for `aria-hidden`.

**Action:** Wrap decorative emojis/icons in `<span aria-hidden="true">` to silence them for screen readers. If the button state changes dynamically via JS, use `.innerHTML` instead of `.innerText` to ensure the `<span>` tags are preserved and re-rendered correctly.
