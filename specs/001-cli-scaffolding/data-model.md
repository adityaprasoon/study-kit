# Data Model: Study Kit CLI Scaffolding

All state is file-based. JSON schemas below are logical contracts; exact serialization
details belong to implementation.

## Workspace (`.studykit/state.json`)

| Field | Type | Notes |
|-------|------|-------|
| `schema_version` | int | State schema version; unknown/future versions → actionable error (FR: edge cases) |
| `studykit_version` | string | CLI version that last wrote state |
| `template_version` | string | Bundled asset/template version installed |
| `harnesses` | list[string] | Installed harness ids: `copilot`, `claude-code`, `cowork` (≥1 after init) |
| `subjects` | map[name → Subject] | Registered subjects |
| `generated_files` | map[path → FileRecord] | Every CLI-generated file, for idempotency + upgrade |

### Subject

| Field | Type | Notes |
|-------|------|-------|
| `name` | string | Verbatim user input (e.g. `AAS`); path-safety validated |
| `structure` | enum | `module` only in v1; field exists for future `lecture` (FR-020) |
| `modules` | map[int → Module] | Keyed by module number N |

### Module

| Field | Type | Notes |
|-------|------|-------|
| `number` | int | Required, ≥1, unique within subject |
| `title` | string? | Optional; folder `Module N - <Title>/` or `Module N/` |
| `lectures` | list[int] | Arbitrary numbers, non-contiguous allowed, unique within module |

### FileRecord

| Field | Type | Notes |
|-------|------|-------|
| `template_id` | string | Source template (transparency, Principle IV) |
| `harness` | string? | Owning harness if harness-specific |
| `sha256` | string | Hash of generated content at write time |
| `template_version` | string | Version when generated |

**Upgrade rule (FR-018)**: file on disk hash == recorded hash → untouched, safe to
refresh; differs → user-edited, never overwrite without explicit consent (report + skip
by default; `--force` replaces with warning). Missing on disk → regenerate (add-only).

## Tooling record (`.studykit/tools.json`)

| Field | Type | Notes |
|-------|------|-------|
| `platform` | enum | `macos`, `linux`, `windows` |
| `probed_at` | ISO datetime | Staleness visible; re-probe via `check-tools` |
| `capabilities` | map[capability → CapabilityRecord] | |
| `preferences` | map[capability → tool-id] | User overrides; win over manifest order (FR-022) |

### CapabilityRecord

| Field | Type | Notes |
|-------|------|-------|
| `resolved_tool` | string? | First available tool honoring preference + fallback order; null if none |
| `access` | string? | Absolute path or invocation command (e.g. `powershell.exe -File .studykit/... helper`) |
| `candidates` | list[{tool, available, access?, note?}] | Full ordered probe results |
| `suggestion` | string? | Install suggestion text when unresolved (never auto-installed) |

Capabilities (FR-021): `text-search`, `pdf-text`, `pdf-info`, `pdf-render`,
`pptx-export`, `docx-read`, `ocr`, `vtt-read`, `python`.

## Tool manifest (bundled `assets/manifests/tools.<platform>.json`)

Per platform: ordered candidate list per capability — tool id, probe method
(`which` / `path-prefix` / `powershell` / `registry-readonly`), known access locations
(Homebrew prefixes on macOS; Windows helper modes on Windows), install suggestion.
Derived from owner's platform-tooling reference (research.md R4).

## FilePlan / DirPlan (in-memory, `core/plan.py`)

| Field | Type | Notes |
|-------|------|-------|
| `path` | Path | Relative to workspace root |
| `kind` | enum | `dir`, `file` |
| `content_source` | string? | template id + render params (files only) |
| `status` | enum | Computed by diff: `new`, `skip-identical`, `conflict-user-file`, `user-edited`, `refresh` (upgrade only) |

**Invariants**: applier only writes `new` (all commands) and `refresh` (upgrade,
untouched-hash match, or explicit consent). `conflict-user-file` never written without
force. Dry-run reports the identical plan without writing (FR-005/006/007).

## Harness adapter (interface, `integrations/base.py`)

`id: str`, `display_name: str`, `file_plan(root, assets, options) -> list[FilePlan]`.
Adapters emit only plans; they never write. Registry keyed by id; adding a harness =
new adapter + assets, no core change (Principle I).

## Generated workspace layout (target)

```text
<root>/
├── <SUBJECT>/
│   ├── Subject Material/
│   │   └── Reference Question Papers/
│   ├── attachments/
│   └── Module N - <Title>/          # or Module N/
│       └── Lecture K/               # K arbitrary
├── .studykit/
│   ├── state.json
│   ├── tools.json
│   └── templates/                   # optional user overrides (Principle IV)
└── <harness dirs>                   # per adapter; see contracts/harness-layouts.md
```

Notes/questionnaire files (`Module N - <Title>.md`, `.questionnaire.md` at subject
level) are created only by the teaching agent — absent from all CLI plans (FR-019).
Empty directories are kept via `.gitkeep` when the workspace is a git repo (detail:
implementation choice recorded in tasks).