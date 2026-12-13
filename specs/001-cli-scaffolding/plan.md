# Implementation Plan: Study Kit CLI Scaffolding

**Branch**: `001-cli-scaffolding` | **Date**: 2026-12-13 | **Spec**: [spec.md](./spec.md)

## Summary

Build `studykit-cli`, a Python/uv-installable CLI that scaffolds study workspaces (subjects
→ modules → lectures, plus mandatory material/attachment folders), ports the owner's
"Teach Me" agent + companion tooling files + study instructions into GitHub Copilot,
Claude Code, and Claude Cowork layouts, and probes/records per-platform tooling for the
agent. All operations are add-only, idempotent, previewable, and fully scriptable; an
explicit `upgrade` command refreshes generated files while protecting user edits.

Technical approach (research.md): skill-first port — one portable Agent-Skills
`teach-me/` folder (SKILL.md + references + scripts) rendered per harness; thin Copilot
`.agent.md` wrapper for the agent picker; Claude Code skill + CLAUDE.md pointer; Cowork
CLAUDE.md + uploadable skill zip. Python ≥3.11, typer+rich, hatchling, bundled assets.

## Technical Context

**Language/Version**: Python ≥ 3.11 (owner decision: Python/uv like spec-kit)

**Primary Dependencies**: typer (CLI), rich (human-readable output); hatchling (build backend); stdlib only beyond that (pathlib, shutil.which, json, importlib.resources, subprocess for probes). Windows probing invokes `powershell.exe` (5.1) read-only probes via subprocess.

**Storage**: Files only — workspace folders + `.studykit/` JSON state (`state.json`, `tools.json`); bundled templates/manifests shipped as package data.

**Testing**: pytest (+ pytest snapshots via inline golden trees); tmp_path isolation; contract tests per command; per-harness golden-file tests (Constitution V).

**Target Platform**: macOS, Linux, Windows (CLI); generated agent files target VS Code Copilot / Copilot CLI, Claude Code CLI, Claude desktop Cowork.

**Project Type**: Single CLI project (src layout, like spec-kit's `src/specify_cli`).

**Performance Goals**: init/add/upgrade complete < 2 s on a typical workspace (excluding tool probes); check-tools < 10 s.

**Constraints**: Offline (no network calls in any command); never install tools or mutate environment; add-only default; no notes-file creation by CLI; exit codes 0/non-zero; stdout progress / stderr errors.

**Scale/Scope**: v1: 6 commands (+ `add chapter` alias), 3 harness adapters, ~10 templates, 9-capability tool manifest × 3 platforms, single user per workspace.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Gate | Status |
|-----------|------|--------|
| I. Harness-Agnostic Core | Core scaffolding/state/planner knows nothing harness-specific; per-harness adapters render file plans | PASS (design: `integrations/` adapter registry) |
| II. Safe, Idempotent Scaffolding | Single write path: plan → diff vs disk → add-only apply; `--dry-run` on every writer; upgrade detects user edits via recorded hashes | PASS (design: FilePlan + Applier) |
| III. CLI-First & Scriptable | All choices flag-expressible; `--non-interactive` fails fast; no TTY prompts in that mode; exit codes/stderr contract | PASS |
| IV. Template Transparency | All generated content from `templates/` package data; project overrides in `.studykit/templates/` win deterministically | PASS |
| V. Verified Scaffolding Behavior | Golden-tree tests per command × harness; regression tests mandatory; agent files validated against harness frontmatter schemas | PASS (test plan in quickstart) |
| Additional Constraints |Offline, cross-platform paths (pathlib), no telemetry, single-command install (`uv tool install`) | PASS |

No violations → Complexity Tracking empty.

**Post-design re-check (after Phase 1)**: PASS — design keeps harness specifics in
adapters (skill-first core actually strengthens Principle I: one content core, three
thin renderings); all writes flow through the applier with hash-guarded upgrade
(Principle II); contracts define flag-complete non-interactive behavior (III); assets
are inspectable package data with `.studykit/templates/` overrides (IV); quickstart
maps golden-tree and contract suites to every story (V). Residual risks are doc
uncertainties (research.md), not constitution violations.

## Project Structure

### Documentation (this feature)

```text
specs/001-cli-scaffolding/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output (CLI command contracts)
└── tasks.md             # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root)

```text
src/studykit/
├── __init__.py            # version
├── __main__.py            # python -m studykit
├── cli.py                 # typer app: init, add (subject|module/chapter|harness), upgrade, check-tools
├── core/
│   ├── workspace.py       # root resolution, workspace detection, subject/module/lecture ops
│   ├── plan.py            # FilePlan/DirPlan items, collision classification (new/skip/conflict/user-edited)
│   ├── applier.py         # single write path: dry-run report or add-only apply; upgrade w/ hash guard
│   ├── state.py           # .studykit/state.json + tools.json read/write, schema version, hashes
│   └── templates.py       # resolution: .studykit/templates/ override → bundled package data
├── integrations/
│   ├── base.py            # HarnessAdapter protocol: id, file_plan(root, assets) -> list[FilePlan]
│   ├── copilot.py         # .github/agents/teach-me.agent.md (thin wrapper), .github/skills/teach-me/, instructions
│   ├── claude_code.py     # .claude/skills/teach-me/, CLAUDE.md pointer
│   └── cowork.py          # CLAUDE.md folder instructions + .studykit/dist/teach-me-skill.zip (upload)
├── tooling/
│   ├── manifest.py        # load bundled per-platform manifest (capabilities → ordered tools)
│   ├── probe.py           # shutil.which + known prefixes (brew) + Windows powershell probes
│   └── report.py          # human + JSON report; install suggestions only
└── assets/                # package data (importlib.resources); dirs stored UNDOTTED, mapped at scaffold time
    ├── templates/
    │   ├── skill/teach-me/              # portable core: SKILL.md (Agent-Skills-spec frontmatter only)
    │   │   ├── references/platform-tooling.md
    │   │   ├── scripts/course-prep-windows.ps1
    │   │   └── suggestions/teach-me-agent.md   # empty seeded log
    │   ├── copilot/                     # thin teach-me.agent.md wrapper + instruction files
    │   ├── claude-code/                 # CLAUDE.md pointer template
    │   └── cowork/                      # CLAUDE.md folder-instructions template + upload README
    └── manifests/tools.{macos,linux,windows}.json

tests/
├── contract/              # per-command CLI contract tests (exit codes, stdout/stderr, flags)
├── integration/           # end-to-end golden workspace trees per harness; idempotency; upgrade
└── unit/                  # plan/applier/state/templates/probe unit tests

pyproject.toml             # hatchling; console script studykit-cli = studykit.cli:main
README.md
```

**Structure Decision**: Single src-layout CLI mirroring spec-kit. Harness specifics live
only in `integrations/`; everything writes through `core/applier.py` so safety/idempotency
is enforced in one place. Assets are package data so `uv tool install` yields a
self-contained offline CLI.

## Complexity Tracking

No constitution violations — table intentionally empty.
