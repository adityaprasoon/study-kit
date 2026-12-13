# Copilot Instructions — Study Workspace

This workspace was scaffolded by studykit-cli for AI-assisted studying.

## Layout

- Each subject folder sits directly under the workspace root (e.g. `AAS/`).
- Inside a subject: `Subject Material/` (course handout/syllabus, textbooks
  named `T1-<book name>`, `T2-...`, reference books `R1-...`, `R2-...`, other
  instructor material), `Subject Material/Reference Question Papers/`,
  `attachments/` (images used by notes), and `Module N - <Title>/` folders.
- Each module folder contains `Lecture K/` subfolders (K need not start at 1)
  with the teaching slides/deck and optionally a transcript.
- Running notes are `Module N - <Title>.md` (and optional
  `Module N - <Title>.questionnaire.md`) at subject level. Only the Teach Me
  agent creates or updates them.

## Teaching

Use the teach-me agent (`.github/agents/teach-me.agent.md`), which follows the
skill at `.github/skills/teach-me/SKILL.md`. Follow the study instruction files
in `.github/instructions/` for Markdown, MathJax, and notes conventions.

## Tooling

`.studykit/tools.json` records which extraction/search tools are available on
this machine. Do not install tools or change environment settings; report gaps.
