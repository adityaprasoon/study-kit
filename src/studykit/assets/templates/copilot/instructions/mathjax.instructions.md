---
applyTo: "**/*.md"
description: "Use when adding or updating mathematical formulas or expressions in Markdown files; write them in Obsidian-compatible MathJax format."
---

# MathJax Instructions

Use Obsidian-compatible MathJax for mathematical formulas and expressions in Markdown files.

## Delimiters

- Use single dollar signs for inline math, for example: `$x^2 + y^2 = z^2$`.
- Use double dollar signs on separate lines for displayed math:

	```markdown
	$$
	E = mc^2
	$$
	```

- Keep rendered mathematical notation inside MathJax delimiters, not plain text or code formatting.

## Formatting

- Use MathJax-supported LaTeX commands such as `\frac`, `\sum`, `\int`, `\mathbf`, and `\mathbb`.
- Escape Markdown-sensitive characters as needed and keep multiline equations readable.
- Preserve the mathematical meaning and valid Markdown formatting.
- If notation or meaning is ambiguous, ask the user before editing.

## Reference Manual

- When notation syntax is uncertain, consult the [MathJax Basic Tutorial and Quick Reference](https://math.meta.stackexchange.com/questions/5020/mathjax-basic-tutorial-and-quick-reference).
