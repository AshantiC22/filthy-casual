# TextField
A label above a raised field. The field gets a mustard border and ring on focus, and an error-red border with the message on the label line when it fails.

**Consumer provides:** label text, input type and `autocomplete`, an optional hint (note) and an error message.

- Do put the error on the label line, right-aligned, and link it with `aria-describedby`; set `aria-invalid`.
- Do validate on blur and on submit, never while typing the first time.
- The placeholder colour is a hint only and does not meet 4.5:1; never put needed information in a placeholder.
- On Parchment (footer signup), use the 2px `line-strong` border and the `shadow-hard` focus.
