# Tasks: Study Kit CLI Scaffolding

**Input**: Design documents from `specs/001-cli-scaffolding/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: REQUIRED — Constitution Principle V mandates automated golden/contract tests per command and harness; test tasks are included and written before implementation (fail-first).

**Organization**: Tasks grouped by user story (US1–US6 from spec.md priorities P1–P6).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: US1–US6 per spec.md user stories
- Exact file paths included; repo-relative

## Path Conventions

Single project: `src/studykit/`, `tests/` at repository root (plan.md structure).

---

## Phase 1: Setup (Shared Infrastructure)

- [X] T001 Create pyproject.toml (hatchling backend; requires-python >=3.11; deps typer+rich; dev group pytest+ruff; console script `studykit-cli = "studykit.cli:main"`; wheel packages src/studykit with assets; ruff lint incl. S602/S604/S605 per research.md R3) and run `uv sync`
- [X] T002 [P] Create package skeleton: src/studykit/__init__.py (version), src/studykit/__main__.py, src/studykit/cli.py (typer app stub), empty core/, integrations/, tooling/, assets/ subpackages per plan.md tree
- [X] T003 [P] Create tests scaffolding: tests/conftest.py with tmp-workspace fixture (isolated root, fake HOME/PATH helpers), tests/{contract,integration,unit}/ directories

---

## Phase 2: Foundational (Blocking Prerequisites)

**⚠️ CRITICAL**: No user story work begins until this phase completes. This phase builds the single safe write path and state layer every command uses.

- [X] T004 [P] Write fail-first unit tests for state layer in tests/unit/test_state.py: load/save round-trip, corrupt/unknown `Workspace.schema_version` → actionable error, FileRecord sha256 recording per data-model.md (Workspace.schema_version, FileRecord.sha256, FileRecord.template_version)
- [X] T005 [P] Write fail-first unit tests for plan/applier in tests/unit/test_plan_applier.py: status classification new/skip-identical/conflict-user-file/user-edited/refresh per data-model.md FilePlan.status invariants; dry-run writes nothing; add-only never overwrites; --force conflict behavior
- [X] T006 [P] Write fail-first unit tests for template resolution in tests/unit/test_templates.py: bundled package-data lookup via importlib.resources; `.studykit/templates/` override wins deterministically (data-model.md Template/override rule, Principle IV)
- [X] T007 Implement src/studykit/core/state.py: Workspace/Subject/Module/FileRecord dataclasses + JSON persistence in .studykit/state.json; schema-version guard; sha256 helpers (fields and constraints per data-model.md Workspace, FileRecord)
- [X] T008 [P] Implement src/studykit/core/plan.py: FilePlan/DirPlan types + diff-vs-disk status computation exactly per data-model.md FilePlan.status (depends on T007 types)
- [X] T009 Implement src/studykit/core/applier.py: single write path — dry-run report or add-only apply (only `new`, plus `refresh` under upgrade rules); collision reporting; summary counts (data-model.md FilePlan invariants; depends on T008)
- [X] T010 [P] Implement src/studykit/core/templates.py: asset loading via importlib.resources with undotted→dotted destination mapping (research.md R3 asset-naming note) and .studykit/templates/ project overrides
- [X] T011 [P] Implement src/studykit/integrations/base.py: HarnessAdapter protocol (id, display_name, file_plan(root, assets, options)) + adapter registry; adapters emit plans only, never write (data-model.md Harness adapter)
- [X] T012 Implement CLI framework in src/studykit/cli.py: global flags --root/--dry-run/--non-interactive/--force, exit-code contract (0/1/2 per contracts/cli.md), stdout progress vs stderr errors, fail-fast missing-input in non-interactive mode (depends on T009)

**Checkpoint**: Foundation ready — safe write path, state, templates, adapter registry, CLI contract in place.

---

## Phase 3: User Story 1 — Initialize workspace for chosen harness (Priority: P1) 🎯 MVP

**Goal**: `studykit-cli init --harness <id>` scaffolds workspace + harness agent files + tooling report.

**Independent Test**: quickstart.md Scenario 1 — init in empty dir per harness; verify skeleton, teach-me files, tool report, no notes files.

### Tests for User Story 1 (write FIRST, ensure FAIL)

- [X] T013 [P] [US1] Contract tests for init in tests/contract/test_init.py: exit codes, invalid harness id → exit 2 + nothing created, --root targeting, non-empty-dir add-only, --harness omitted default copilot (contracts/cli.md init)
- [X] T014 [P] [US1] Golden-tree integration tests in tests/integration/test_init_golden.py: exact file trees per harness per contracts/harness-layouts.md; skill core byte-identical across harnesses; frontmatter validation (shared SKILL.md limited to portable subset; copilot wrapper description required, body <30k chars); no notes files created (questionnaires deferred)

### Implementation for User Story 1

- [X] T015 [P] [US1] Port skill core assets: src/studykit/assets/templates/skill/teach-me/SKILL.md from owner's teach-me.agent.md (full teaching behavior; frontmatter only name/description/license/compatibility/metadata/allowed-tools per research.md R1; relative links resolve within skill folder per contracts/harness-layouts.md), copy references/platform-tooling.md and scripts/course-prep-windows.ps1 from reference vault (paths in plan.md assets tree), seed empty suggestions/teach-me-agent.md
- [X] T016 [P] [US1] Create Copilot assets: src/studykit/assets/templates/copilot/ — thin agents/teach-me.agent.md wrapper (description, tools, user-invocable:true; points to .github/skills/teach-me/SKILL.md), copilot-instructions.md, study-relevant instructions/{obsidian,mathjax,my-notes}.instructions.md adapted from reference vault (exclude recipe rules, FR-016)
- [X] T017 [P] [US1] Create Claude Code asset: src/studykit/assets/templates/claude-code/CLAUDE.md pointer template (short; workspace layout + /teach-me usage + study conventions)
- [X] T018 [P] [US1] Create Cowork assets: src/studykit/assets/templates/cowork/CLAUDE.md folder-instructions template + dist upload README (claude.ai/customize zip upload steps, research.md R2)
- [X] T019 [US1] Implement src/studykit/integrations/copilot.py: file_plan mapping skill core → .github/skills/teach-me/, wrapper → .github/agents/, instruction files (contracts/harness-layouts.md copilot; depends on T011, T015, T016)
- [X] T020 [P] [US1] Implement src/studykit/integrations/claude_code.py: skill core → .claude/skills/teach-me/, CLAUDE.md (contracts/harness-layouts.md claude-code; no .claude/agents/ subagent; depends on T011, T015, T017)
- [X] T021 [P] [US1] Implement src/studykit/integrations/cowork.py: CLAUDE.md + deterministic zip builder → .studykit/dist/teach-me-skill.zip (folder name == skill name; shared CLAUDE.md ownership rule per contracts/harness-layouts.md; depends on T011, T015, T018)
- [X] T022 [P] [US1] Create tool manifests src/studykit/assets/manifests/tools.{macos,linux,windows}.json: capabilities text-search/pdf-text/pdf-info/pdf-render/pptx-export/docx-read/ocr/vtt-read/python with ordered candidates, probe methods, known access locations, install suggestions exactly per research.md R4 table (data-model.md Tool manifest, CapabilityRecord.candidates)
- [X] T023 [P] [US1] Implement src/studykit/tooling/manifest.py: load/validate bundled manifest for current platform (data-model.md Tool manifest)
- [X] T024 [US1] Implement src/studykit/tooling/probe.py: read-only probes — shutil.which, macOS /opt/homebrew/bin + /usr/local/bin prefixes, Windows powershell.exe 5.1 Get-Command + read-only Office registry probe; never install/mutate (research.md R4; depends on T023)
- [X] T025 [US1] Implement src/studykit/tooling/report.py: human + JSON report, tools.json writer with probed_at/platform/capabilities (data-model.md Tooling record, CapabilityRecord.resolved_tool; depends on T024)
- [X] T026 [US1] Implement init command in src/studykit/cli.py + src/studykit/core/workspace.py (root resolution, workspace detection, skeleton): harness selection (flag/interactive/default), .studykit state init (Workspace.harnesses enum copilot|claude-code|cowork, Workspace.template_version per data-model.md), adapter plan → applier, initial probe + report, summary + next steps (contracts/cli.md init; depends on T019–T021, T025)
- [X] T027 [US1] Run US1 tests to green; verify Scenario 1 manually for copilot harness; fix gaps (depends on T013–T026)

**Checkpoint**: MVP — init works for all three harnesses with tooling report.

---

## Phase 4: User Story 2 — Add subjects and modules (Priority: P2)

**Goal**: `add subject NAME`, `add module N` (alias `add chapter`) create mandatory folder trees with guidance; no notes files.

**Independent Test**: quickstart.md Scenario 2 — exact tree incl. arbitrary lecture numbers; re-run byte-identical; guidance printed.

### Tests for User Story 2 (write FIRST, ensure FAIL)

- [X] T028 [P] [US2] Contract tests in tests/contract/test_add_subject_module.py: name validation → exit 2 nothing created; alias chapter; --subject defaulting with 1 subject / required with >1; duplicate lecture numbers skip; uninitialized workspace → exit 2 (contracts/cli.md add subject/module)
- [X] T029 [P] [US2] Golden-tree integration tests in tests/integration/test_subjects_modules.py: Subject Material/Reference Question Papers/, attachments/, Module N - <Title>/ vs Module N/, Lecture K/ arbitrary numbering; idempotent re-run ×10 (SC-003); zero notes files (SC-009)

### Implementation for User Story 2

- [X] T030 [US2] Implement subject/module operations in src/studykit/core/workspace.py: register Subject (Subject.name verbatim + path-safety validation, Subject.structure enum `module` only in v1 per data-model.md), Module (Module.number int ≥1 unique, Module.title optional per data-model.md), lectures (Module.lectures arbitrary unique ints per data-model.md); add-only repair of missing mandatory folders
- [X] T031 [US2] Implement `add subject` and `add module`/`add chapter` commands in src/studykit/cli.py: flags per contracts/cli.md, guidance text (T#/R# book naming, syllabus, slides+transcript per FR-019), state updates via T030 (depends on T030)
- [X] T032 [US2] Run US2 tests to green; verify Scenario 2 manually (depends on T028–T031)

**Checkpoint**: Study content organization works independently of harness features.

---

## Phase 5: User Story 3 — Scriptable non-interactive operation (Priority: P3)

**Goal**: Every command runs flag-complete without TTY; fail-fast, correct streams/exit codes.

**Independent Test**: quickstart.md Scenario 4 — stdin </dev/null matrix, no hangs, exit codes per contract.

### Tests for User Story 3 (write FIRST; framework built in T012 — close gaps)

- [X] T033 [P] [US3] Non-interactive matrix contract tests in tests/contract/test_non_interactive.py: all commands with stdin closed/pipe (subprocess, no PTY); missing required selection → exit 2 fast; errors only on stderr; identical artifacts vs interactive path (contracts/cli.md global rules, SC-004)

### Implementation for User Story 3

- [X] T034 [US3] Audit + close non-interactive gaps across src/studykit/cli.py commands (any prompt reachable in --non-interactive → replace with fail-fast or documented default); ensure no third-party pager/prompt fallback (depends on T033 failing evidence)

**Checkpoint**: Full agent/CI drivability.

---

## Phase 6: User Story 4 — Tooling check command (Priority: P4)

**Goal**: `check-tools` re-probes, persists preferences, emits human/JSON report; suggestions only.

**Independent Test**: quickstart.md Scenario 5 — tools.json matches machine reality; --prefer honored and persisted.

### Tests for User Story 4 (write FIRST, ensure FAIL)

- [X] T035 [P] [US4] Probe unit tests in tests/unit/test_probe.py: fake PATH/prefix fixtures per platform; fallback order; preference override wins (data-model.md Tooling record.preferences, CapabilityRecord.resolved_tool); missing → suggestion, never install
- [X] T036 [P] [US4] Contract tests in tests/contract/test_check_tools.py: --json shape, --prefer CAPABILITY=TOOL persistence, exit 0 with missing tools, non-zero only on probe/state failure (contracts/cli.md check-tools)

### Implementation for User Story 4

- [X] T037 [US4] Implement `check-tools` command in src/studykit/cli.py wiring tooling/probe+report: re-probe on demand, probed_at staleness, preference persistence into .studykit/tools.json (depends on T025, T035–T036)
- [X] T038 [US4] Run US4 tests to green; validate Scenario 5 on this macOS machine incl. Homebrew-prefix probing (depends on T037)

**Checkpoint**: Tooling record trustworthy for the teaching agent.

---

## Phase 7: User Story 5 — Add harness targets (Priority: P5)

**Goal**: `add harness <id>` adds another harness without touching existing files.

**Independent Test**: quickstart.md Scenario 6 — hash-compare harness A files byte-identical after adding B.

### Tests for User Story 5 (write FIRST, ensure FAIL)

- [X] T039 [P] [US5] Integration tests in tests/integration/test_add_harness.py: all pairwise harness combinations; A files byte-identical; state lists both (Workspace.harnesses per data-model.md); shared CLAUDE.md ownership rule; idempotent re-add; uninitialized → exit 2 (contracts/cli.md add harness, contracts/harness-layouts.md invariants)

### Implementation for User Story 5

- [X] T040 [US5] Implement `add harness` command in src/studykit/cli.py: registry lookup, adapter plan → add-only applier, state update; handle shared-CLAUDE.md dedup (depends on T019–T021, T039)

**Checkpoint**: Multi-harness workspaces safe.

---

## Phase 8: User Story 6 — Preview + upgrade safety (Priority: P6)

**Goal**: `--dry-run` exact-plan purity everywhere; explicit `upgrade` refreshes untouched generated files, protects user edits (FR-018 rides the same plan/hash machinery — grouped here).

**Independent Test**: quickstart.md Scenario 3 — dry-run plan == real changes, collision/upgrade matrix.

### Tests for User Story 6 (write FIRST, ensure FAIL)

- [X] T041 [P] [US6] Dry-run purity contract tests in tests/contract/test_dry_run.py: every writing command with --dry-run leaves workspace byte-identical (snapshot before/after) and plan output equals subsequent real-run changes (SC-005)
- [X] T042 [P] [US6] Upgrade integration tests in tests/integration/test_upgrade.py: untouched → refresh; hand-edited → skip+report, --force replaces with warning; deleted → regenerate; user content files never touched; template_version/generated_files updated (data-model.md Upgrade rule, FileRecord.sha256; contracts/cli.md upgrade)

### Implementation for User Story 6

- [X] T043 [US6] Implement `upgrade` command in src/studykit/cli.py + refresh path in src/studykit/core/applier.py: hash comparison per data-model.md Upgrade rule; summary refreshed/skipped-user-edited/regenerated/unchanged (depends on T009, T042)
- [X] T044 [US6] Audit dry-run paths across all commands for write purity; fix leaks (depends on T041 failing evidence)

**Checkpoint**: All six stories independently functional.

---

## Phase 9: Polish & Cross-Cutting Concerns

- [X] T045 [P] Update README.md: real install/usage (uv tool install, command examples from contracts/cli.md), replace "Planned capabilities" with shipped behavior + Cowork upload note
- [X] T046 Wheel smoke test: `uv build`, install into clean venv, run init in temp dir — verify bundled assets present (research.md risk 4, quickstart setup)
- [X] T047 Full suite + lint: `uv run pytest` and `uv run ruff check` clean; fix regressions
- [X] T048 Run quickstart.md Scenarios 1–6 end-to-end on macOS; record results in session notes (not committed)
- [X] T049 [P] Document manual verification checklist for SC-002/SC-007 (per-harness discovery + agent smoke, Cowork CLAUDE.md legacy-page risk) in specs/001-cli-scaffolding/quickstart.md appendix; owner runs Windows validation separately

---

## Phase 10: Release & Distribution (owner decision 2026-12-13) — DONE: v0.1.1 live on PyPI, CI 6/6 green

**Channel**: PyPI primary — package `studykit-cli` (owner choice 2026-12-13; `study-kit` collides with existing `studykit` after PyPI name normalization), command stays `study-kit`; install `uv tool install studykit-cli`. Git-install documented as interim. Publish v0.1.0 only after Phases 4–9 complete. PyPI account/trusted-publisher config is owner-in-the-loop.

- [X] T050 Single-source version: make pyproject.toml version dynamic from src/studykit/__init__.py `__version__` (hatch `[tool.hatch.version]`); verify `uv build` metadata
- [X] T051 [P] CI workflow .github/workflows/ci.yml: on push/PR — uv sync, ruff check, pytest (matrix: ubuntu + macos + windows, Python 3.11 and 3.14)
- [X] T052 [P] Release workflow .github/workflows/release.yml: on `v*` tag — run tests, `uv build`, publish via pypa/gh-action-pypi-publish (OIDC trusted publishing, `id-token: write`, environment `release`, no API tokens), attach wheel/sdist to GitHub Release
- [X] T053 After all phases green: create CHANGELOG.md (0.1.0 entry), bump/confirm version, tag v0.1.0 and push tag (owner-approved); owner completes PyPI pending-publisher + GitHub `release` environment setup per steps in session
- [X] T054 Post-publish verification: fresh machine/venv `uv tool install studykit-cli` from PyPI, run init smoke; README install section (T045) shows PyPI primary + `uv tool install git+https://github.com/adityaprasoon/study-kit` interim

---

## Dependencies & Execution Order

### Phase Dependencies

- Setup (1) → Foundational (2) → stories (3–8) → Polish (9)
- US1 (3) blocks nothing structurally, but US2/US4/US5/US6 commands need an initialized workspace fixture → practical order US1 first
- US3 (5) audits all implemented commands → run after US1+US2 minimum; re-run audit in Polish
- US4 (6) depends on US1 tooling modules (T023–T025); US5 (7) depends on US1 adapters; US6 (8) depends on foundational applier + any commands existing

### Within Each Story

Tests written and failing → implementation → green → checkpoint validation.

### Parallel Opportunities

- Phase 2: T004/T005/T006 parallel; T008/T010/T011 parallel after T007
- US1: T013–T018 all parallel; T020/T021/T022/T023 parallel; adapters parallel once assets exist
- After US1: US2, US4, US5, US6 test-writing parallel (different files)

## Parallel Example: User Story 1

```bash
Task: "T013 contract tests tests/contract/test_init.py"
Task: "T014 golden tests tests/integration/test_init_golden.py"
Task: "T015 skill core assets"
Task: "T016 copilot assets"
Task: "T017 claude-code asset"
Task: "T018 cowork assets"
Task: "T022 tool manifests"
```

## Implementation Strategy

- **MVP**: Phases 1–3 (Setup + Foundation + US1) → stop, validate Scenario 1, demo.
- **Incremental**: US2 → US3 → US4 → US5 → US6, each validated at checkpoint; commit per task group.
- SC-007 agent smoke + Windows check-tools are owner-in-the-loop manual steps (T049).

## Notes

- Constitution gates: single write path (II), adapters-only harness knowledge (I), fail-first golden tests (V).
- Never copy personal study content from reference vault; only agent/tooling/instruction assets (spec Assumptions).
