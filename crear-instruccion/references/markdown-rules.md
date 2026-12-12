# Markdown rules for delivered files

Fallback when formato-md is not available. Derived from the Markdown rules of formato-md 1.0.2; the full guide ships with that skill. The guide's sources: Markdown Guide, CommonMark 0.31.2, GFM spec, markdownlint rules.

## 1. Before writing

1. Identify reader, goal, location and renderer. If the renderer is unknown, use the portable subset: ATX headings, paragraphs, asterisk emphasis, simple lists, quotes, fenced code, standard links.
2. In the portable subset, avoid HTML, tables, footnotes, task lists and presentation extensions. Use a table only when the renderer supports it and three or more items share the same attributes.

## 2. Structure

1. YAML front matter only when the target reads it (mandatory in `SKILL.md`: `name`, `description`).
2. One H1 per document. Headings with `#` plus a space, no skipped levels, a blank line before and after.
3. Separate paragraphs with one blank line. No leading indentation on plain text; four spaces create code.
4. Asterisks for emphasis. Never use emphasis as a heading.
5. Ordered lists start at `1.` with a period. One marker per unordered list. Nested content aligns with the parent's text: two spaces under `- `, three under `1. `.
6. Fenced code always declares a language; use `text` when none applies. The outer fence is longer than any inner fence.
7. Escape Markdown characters that must show literally, including `<` and `>`.
8. Descriptive link text; never "here" alone. Images carry meaningful alt text.
9. Placeholders use `{{...}}` and are replaced before delivery.

## 3. Content conventions

1. Open with purpose, scope and constraints.
2. Concrete verbs and observable conditions. One stable term per concept; define acronyms on first use.
3. Separate facts, assumptions, limits and decisions. Label illustrative or simulated outputs.
4. State priorities when two instructions can compete.
5. Define stop and escalation conditions for agents.
6. No credentials, tokens or personal data in examples.

## 4. Delivery checklist

Write "Done" or "Pending" next to each item when task-list syntax is not confirmed.

1. Purpose and reader are clear.
2. Renderer identified or portable subset chosen.
3. Heading hierarchy is coherent with one H1.
4. Paragraphs, lists, quotes and fences are separated and closed.
5. Every extension is justified by the renderer.
6. Links describe their destination; no placeholder remains.
7. UTF-8, no trailing spaces, exactly one final newline.
8. Report a static read as a static read; claim validated rendering only after rendering.
