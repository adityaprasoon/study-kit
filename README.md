# study-kit

A spec-driven scaffolding CLI for AI-assisted studying. study-kit sets up a study
workspace — subject folders, module/lecture material folders, attachments — and installs
a **Teach Me** agent into your coding-agent harness so it can teach you topic by topic
from your own slides, transcripts, and books, with quizzes and running notes.

Inspired by [GitHub Spec Kit](https://github.com/github/spec-kit); this repository itself
is developed with Spec Kit (specs live in [`specs/`](specs/), project principles in
[`.specify/memory/constitution.md`](.specify/memory/constitution.md)).

## Planned capabilities (v1)

- `init` a workspace at `--root <path>` (defaults to the current directory) for a chosen
  harness: **GitHub Copilot**, **Claude Code**, or **Claude Cowork**
- Add subjects (with subject-material, reference-question-papers, and attachments folders)
  and modules with per-lecture subfolders for slides and transcripts
- Port the Teach Me agent, its tooling references, and study-relevant instructions into
  each harness's native format
- Per-platform tooling check: probe the CLI tools the agent needs (PDF/PPTX/DOCX
  extraction, search, OCR, …), record availability and fallbacks in `.studykit/`, and
  suggest installs — never change your environment
- Safe by default: add-only, idempotent, preview (dry-run) support, explicit `upgrade`
  command, fully scriptable non-interactive mode

## Status

Early development — specification phase. See the current feature spec:
[`specs/001-cli-scaffolding/spec.md`](specs/001-cli-scaffolding/spec.md).

## License

See [LICENSE](LICENSE).
