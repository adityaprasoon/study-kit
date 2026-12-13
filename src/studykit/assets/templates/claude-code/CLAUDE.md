# CLAUDE.md — Study Workspace

This workspace was scaffolded by studykit-cli for AI-assisted studying.

## Layout

- Subject folders sit directly under the workspace root (e.g. `AAS/`).
- Inside a subject: `Subject Material/` (handout/syllabus, `T1-`/`T2-` textbooks,
  `R1-`/`R2-` reference books, instructor material),
  `Subject Material/Reference Question Papers/`, `attachments/`, and
  `Module N - <Title>/` folders containing `Lecture K/` subfolders with slides
  and optional transcripts (K need not start at 1).
- Running notes: `Module N - <Title>.md` (+ optional `.questionnaire.md`) at
  subject level — created/updated only by the Teach Me agent, never by the CLI.

## Teaching

Run the teach-me skill (`/teach-me` in Claude Code; in Cowork upload
`.studykit/dist/teach-me-skill.zip` at claude.ai/customize first). The skill's
SKILL.md is the single source of truth; its references/, scripts/, and
suggestions/ companions live inside the skill folder.

## Conventions

- Obsidian-compatible Markdown: internal wikilinks, callouts, MathJax with
  `$...$` inline and `$$...$$` display on separate lines.
- Update running notes only for material actually discussed; keep a TOC at top.
- `.studykit/tools.json` records available platform tooling. Never install
  tools or change environment settings; report gaps in the skill's
  suggestions log.
