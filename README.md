# study-kit

A scaffolding CLI for AI-assisted studying. study-kit sets up a study workspace —
subject folders, module/lecture material folders, attachments — and installs a
**Teach Me** agent into your coding-agent harness so it can teach you topic by topic
from your own slides, transcripts, and books, with quizzes and running notes.

Supported harnesses: **GitHub Copilot** (VS Code / Copilot CLI), **Claude Code**, and
**Claude Cowork** (desktop).

Inspired by [GitHub Spec Kit](https://github.com/github/spec-kit); this repository is
itself developed with Spec Kit (specs in [`specs/`](specs/), principles in
[`.specify/memory/constitution.md`](.specify/memory/constitution.md)).

## Install

Requires Python 3.11+ and [uv](https://docs.astral.sh/uv/).

```bash
# from PyPI (package name; installs the `studykit-cli` command)
uv tool install studykit-cli

# bleeding edge, straight from GitHub
uv tool install git+https://github.com/adityaprasoon/study-kit
```

## Quick start

```bash
mkdir my-studies && cd my-studies
studykit-cli init --harness copilot        # or claude-code / cowork
studykit-cli add subject AAS
studykit-cli add module 1 --title "Introduction" --lectures 1,2
```

Then drop your materials in:

- `AAS/Subject Material/` — course handout/syllabus, textbooks named `T1-<book name>`,
  `T2-…`, reference books `R1-…`, `R2-…`, other instructor material
- `AAS/Subject Material/Reference Question Papers/` — previous papers
- `AAS/Module 1 - Introduction/Lecture 1/` — the slides/deck for that lecture, plus
  (optionally, highly recommended) the lecture transcript

Open the workspace in your harness and invoke the **teach-me** agent on a module or
lecture. It creates and updates the running-notes files (`Module N - <Title>.md` and
optional `.questionnaire.md`) — the CLI never creates notes.

**Cowork note**: Cowork loads skills from your claude.ai account. Upload
`.studykit/dist/teach-me-skill.zip` at claude.ai/customize once after init (and re-upload
after upgrades); the workspace `CLAUDE.md` provides folder instructions.

## Commands

| Command | Purpose |
|---------|---------|
| `studykit-cli init [--harness ID] [--root PATH]` | Scaffold workspace + harness agent files + tooling check |
| `studykit-cli add subject NAME` | Subject folder with mandatory material/attachments folders |
| `studykit-cli add module N [--title T] [--lectures 1,2,5]` | Module + lecture folders (alias: `add chapter`) |
| `studykit-cli add harness ID` | Add another harness without touching existing files |
| `studykit-cli upgrade` | Refresh generated files to the installed template version |
| `studykit-cli check-tools [--json] [--prefer CAP=TOOL]` | Re-probe extraction/search tooling for the agent |

Every command supports `--dry-run` (exact plan, zero writes) and `--non-interactive`
(never prompts; fails fast). Defaults are add-only: existing files are never silently
overwritten; `upgrade` protects hand-edited files unless you pass `--force`. Nothing is
ever installed or changed in your environment — missing tools are reported with
suggestions only. Everything works offline.

## Development

```bash
uv sync
uv run pytest
uv run ruff check src tests
```

Feature design docs: [`specs/001-cli-scaffolding/`](specs/001-cli-scaffolding/)
(spec, plan, contracts, quickstart validation guide).

## License

See [LICENSE](LICENSE).
