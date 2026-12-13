# CLI Contract: studykit-cli v1

Global rules (all commands): exit 0 success / non-zero failure; progress → stdout,
errors → stderr; `--dry-run` prints the exact file plan and writes nothing;
`--non-interactive` never prompts (missing required input → exit 2 with actionable
error); `--root <path>` (default: cwd) on workspace commands. No command performs
network access, installs software, or creates notes files (questionnaires are out of scope for v1).

## studykit-cli init

```text
studykit-cli init [--root PATH] [--harness copilot|claude-code|cowork]
               [--non-interactive] [--dry-run] [--force]
```

- Creates workspace skeleton: `.studykit/state.json`, `.studykit/tools.json`, harness
  files for the selected harness. No subjects/modules.
- `--harness` omitted: interactive selection (TTY) or bundled default `copilot`
  (non-interactive). Invalid harness → exit 2, list supported ids, create nothing.
- Non-empty dir: interactive confirmation; `--non-interactive` proceeds add-only
  (existing files preserved); collisions reported, `--force` required to replace.
- Re-run: idempotent; reports added/skipped/conflicts. Runs initial tool probe.
- Output ends with summary: created files, skipped items, tool availability report,
  next-step hints (`add subject`).

## studykit-cli add subject NAME

```text
studykit-cli add subject NAME [--root PATH] [--dry-run] [--non-interactive]
```

- Creates `<root>/NAME/` + `Subject Material/Reference Question Papers/` +
  `attachments/`; registers subject (`structure: module`) in state.
- NAME verbatim; invalid path characters or existing *file* at path → exit 2, nothing
  created. Existing registered subject → add-only repair of missing mandatory folders.
- Prints material guidance: handout/syllabus; `T1-<name>`, `T2-…` textbooks;
  `R1-<name>`, `R2-…` reference books (PDF/DOC, optional); instructor material.

## studykit-cli add module (alias: add chapter)

```text
studykit-cli add module NUMBER [--title TITLE] [--lectures 1,2,5 | --lecture K ...]
                     [--subject NAME] [--root PATH] [--dry-run] [--non-interactive]
```

- `--subject` required unless exactly one subject exists (then defaulted).
- Creates `Module N - <Title>/` (or `Module N/`) and `Lecture K/` per given number;
  numbers arbitrary/unique; duplicates → skip report. No lectures given → module
  folder only, lectures addable later by re-running with `--lectures`.
- Prints guidance: each lecture folder expects slides/deck + optional (recommended)
  transcript.

## studykit-cli add harness ID

```text
studykit-cli add harness copilot|claude-code|cowork [--root PATH] [--dry-run] ...
```

- Adds another harness's files; existing harness files byte-identical afterwards.
- Already installed → idempotent skip report. Requires initialized workspace (exit 2
  otherwise).

## studykit-cli upgrade

```text
studykit-cli upgrade [--root PATH] [--dry-run] [--force] [--non-interactive]
```

- Refreshes CLI-generated files to bundled template version, per FileRecord hash rule
  (data-model.md): untouched → refresh; user-edited → skip + report (`--force` replaces,
  warning printed); missing → regenerate. Never touches user content files.
- Updates `template_version`, `generated_files`, state schema migrations if any.
- Summary: refreshed / skipped-user-edited / regenerated / unchanged counts.

## studykit-cli check-tools

```text
studykit-cli check-tools [--root PATH] [--json] [--prefer CAPABILITY=TOOL ...]
```

- Probes manifest capabilities for current OS; writes `.studykit/tools.json`;
  `--prefer` persists user overrides. Read-only probes only (`which`, known paths,
  read-only PowerShell/registry checks); never installs or changes environment.
- Human report (or `--json` machine report): capability → resolved tool + access, or
  missing + fallback + install suggestion.
- Exit 0 even with missing tools (report is the deliverable); exit non-zero only on
  probe/state failure.

## Error exit codes

| Code | Meaning |
|------|---------|
| 0 | Success (incl. idempotent no-ops, missing-tools report) |
| 1 | Operational failure (I/O error, corrupt state) |
| 2 | Usage/validation error (bad harness id, missing required flag in non-interactive, invalid name, uninitialized workspace) |