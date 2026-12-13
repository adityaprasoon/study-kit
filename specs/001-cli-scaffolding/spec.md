# Feature Specification: Study Kit CLI Scaffolding

**Feature Branch**: `001-cli-scaffolding`

**Created**: 2026-12-13

**Status**: Draft

**Input**: User description: "A CLI, similar to spec-kit's CLI itself. It will be used to scaffold some folders, create some skill/agent files etc. Similar to spec-kit it will target different harnesses like GitHub Copilot, Claude (cowork), ChatGPT's harness (Codex), etc. More details will be provided later."

## Clarifications

### Session 2026-12-13 (owner answers + reference-vault inspection)

- v1 harnesses: GitHub Copilot, Claude Code (CLI), Claude desktop Cowork surface. Codex and others deferred.
- Root folder: any user-defined folder via `--root <path>`; defaults to the CLI's current directory. No enforced semester/term level.
- `init` creates workspace scaffolding + harness files only; subjects and modules are added by separate commands.
- Subject folders sit directly under the root and are mandatory for study use. Each subject MUST contain: a subject-material folder (mandatory), an attachments folder (mandatory), and inside subject material a reference-question-paper folder (mandatory).
- Subject material is populated manually by the user; study-kit must suggest what to put there: course handout/syllabus/outline; textbooks named `T1-<book name>`, `T2-…`; reference books named `R1-<book name>`, `R2-…` (PDF/DOC/etc., optional); other instructor material (lecture notes, companion docs).
- Lesson structure: v1 supports module-wise only. A module ≈ syllabus chapter covered in one or more lectures; module folder contains per-lecture subfolders; each lecture folder expects the teaching slides/deck and optionally (highly recommended) the lecture transcript. Lecture-wise structure is deferred but must be provisioned for now; mixing both inside one subject is undecided (see FR-020).
- No starter notes files: module/lecture running notes are created and updated only by the Teach Me agent after the user invokes it. Questionnaire files are deferred to a later release (owner correction 2026-12-13: not part of v1 in any form).
- Upgrade: default add-only everywhere; a dedicated explicit upgrade command refreshes existing generated files.
- Teach-me port: as-is, keeping its existing configurability (finalized round 4; new configurability deferred).
- Tooling: the agent depends on platform-dependent CLI tools (PDF/PPTX/DOC extraction, search, etc.). study-kit needs a per-platform recommended tool list, a `.studykit` state record of which tools are present and how to access them, ordered fallbacks per capability, and user overrides of defaults. Python is expected to be needed. Reference: owner's `platform-tooling.md`, Windows extraction helper, and dated tooling-suggestions log.
- Naming/commands (owner, round 3): CLI is `studykit-cli` (command matches PyPI package; repo/project remains study-kit); commands `init`, `add subject`, `add module`, `add harness`, `upgrade`, `check-tools`. `init` optionally takes `--harness <name>` (e.g. `studykit-cli init --harness copilot`). Subject names are verbatim user input (typically short codes like AAS). Fixed folders: `Subject Material/`, `Subject Material/Reference Question Papers/`, `attachments/`. Modules: `Module N - <Title>/` with N required and title optional; lectures: `Lecture N/` where N is any number (need not start at 1 or be contiguous).
- Formatting (owner correction, round 4): keep the Obsidian format for v1 as in the reference vault (wikilinks, callouts, MathJax); editor-neutral output is a possible later-version change. Notes file naming follows the vault convention (`Module N - <Title>.md` at subject level). Questionnaire files are out of scope for v1 (later release).
- `add module` has the alias `chapter` (owner correction: earlier "module load be subject" was a typo for this).
- FR-015 resolved: the existing Teach Me agent is already configurable in many aspects; port it as-is keeping that configurability. Additional configurability is deferred to later versions.
- FR-020 resolved: subjects may have different structures in future (module-wise or lecture-wise, one per subject); v1 implements module-wise only. No mixing within a subject.
- Tooling baseline accepted as derived from the reference docs; owner may verify/update the list later.
- Distribution (owner, 2026-12-13): PyPI primary — package `studykit-cli` (`study-kit` name collides with existing `studykit` under PyPI normalization; command remains `study-kit`), install `uv tool install studykit-cli`; CLI command renamed to `studykit-cli` to match the package (owner, same session); git-install documented as interim; publish v0.1.0 after all v1 phases complete; release via GitHub Actions trusted publishing (Phase 10 tasks).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Initialize a study workspace for a chosen harness (Priority: P1)

A learner runs a single command in a new or existing directory (or points `--root` at
one), chooses their agent harness (GitHub Copilot, Claude Code, or Claude Cowork), and
study-kit scaffolds the workspace: the workspace skeleton plus harness-native agent
files — the ported "Teach Me" teaching agent, its companion tooling references, and
study-relevant instructions — plus a per-platform tooling recommendation/check, so their
agent can start teaching as soon as subjects are added.

**Why this priority**: This is the core value proposition — the equivalent of spec-kit's
`init`. Without it, nothing else in the tool delivers value.

**Independent Test**: Run init in an empty directory with a harness selected; verify the
workspace skeleton, `.studykit` state, and harness-specific agent/instruction files
exist, are formatted for that harness, and the command reports what it created and which
recommended tools are present/missing. This alone is a viable MVP.

**Acceptance Scenarios**:

1. **Given** an empty directory, **When** the user runs init and selects a supported harness, **Then** the workspace skeleton and harness-specific agent/instruction files (including the teaching agent and its companions) are created, a tooling report is produced, and the tool prints a summary of created artifacts.
2. **Given** `--root <path>` pointing elsewhere, **When** init runs, **Then** all scaffolding lands under that root, not the current directory.
3. **Given** a non-empty directory with existing user files, **When** the user runs init with confirmation, **Then** existing files are preserved untouched and only new scaffolding is added.
4. **Given** an already-scaffolded workspace, **When** the user re-runs init, **Then** the tool completes safely without duplicating or destroying files, and reports what was skipped, added, or requires consent to change.
5. **Given** an unsupported or misspelled harness name, **When** the user runs init, **Then** the tool fails with a clear error listing the supported harnesses and creates nothing.

---

### User Story 2 - Add subjects and modules (Priority: P2)

A learner adds a subject with a separate command; study-kit creates the subject folder
with its mandatory subfolders (subject material with reference-question-paper subfolder,
attachments) and tells the user what to place in subject material (handout/syllabus,
`T#-` textbooks, `R#-` reference books, instructor material). Another command adds a
module with per-lecture subfolders where the user drops slides and transcripts. No notes
files are created — those belong to the teaching agent.

**Why this priority**: Subjects/modules are the actual study content organization; init
without them has nothing to teach, but the commands are independent slices.

**Independent Test**: After init, add one subject and one module with lectures; verify
the exact folder tree, the material guidance output, and that no notes files were
created. Re-running the same add commands changes nothing.

**Acceptance Scenarios**:

1. **Given** an initialized workspace, **When** the user adds a subject, **Then** the subject folder and all mandatory subfolders are created and guidance for populating subject material is shown.
2. **Given** a subject, **When** the user adds a module with N lectures, **Then** the module folder and N lecture subfolders are created, with guidance that each lecture folder expects slides plus an optional transcript.
3. **Given** an existing subject or module, **When** the same add command runs again, **Then** nothing is duplicated or overwritten; missing pieces are added and existing ones reported as skipped.
4. **Given** any add operation, **When** it completes, **Then** no notes files have been created by the CLI.

---

### User Story 3 - Scriptable, agent-driven operation (Priority: P3)

An agent or CI job runs study-kit fully non-interactively: every choice (harness, root,
subject/module names, lecture counts) is expressible as flags; the tool never hangs on a
prompt and reports machine-meaningful exit codes.

**Why this priority**: study-kit targets agent harnesses, so agents themselves must be
able to drive it — mirroring spec-kit's `--non-interactive` contract (Constitution III).

**Independent Test**: Run init and add commands with all selections supplied as flags in
a non-terminal environment; verify identical results to the interactive path, exit code
0 on success and non-zero on failure, and no prompt ever waits for input.

**Acceptance Scenarios**:

1. **Given** all required selections passed as flags, **When** a command runs without a terminal, **Then** it completes without prompting and produces the same artifacts as the interactive path.
2. **Given** a required selection missing in non-interactive mode, **When** a command runs, **Then** it fails immediately with an actionable error rather than hanging.
3. **Given** any run, **When** it finishes, **Then** exit code 0 signals success and non-zero signals failure; human-readable progress is separated from error output.

---

### User Story 4 - Check platform tooling for the teaching agent (Priority: P4)

The teaching agent needs platform-dependent CLI tools (PDF/PPTX/DOC extraction, text
search, scripting). The user runs a tooling check: study-kit probes the recommended
tools for the current OS, records what is present, where, and the ordered fallbacks per
capability into `.studykit` state that the agent reads, respects user tool preferences,
and suggests (never silently performs) installations for gaps.

**Why this priority**: Directly determines whether teaching sessions work on the user's
machine (observed Mac/Windows differences in the reference vault); init already ships a
basic check, this story adds refresh/re-probe and preference override.

**Independent Test**: Run the tooling check on a machine with a known tool set; verify
the recorded availability, paths, and fallback order match reality; override one
capability's preferred tool and verify the record and agent guidance reflect it.

**Acceptance Scenarios**:

1. **Given** any supported OS, **When** the tooling check runs, **Then** each capability (PDF text, PDF render, PPTX export, DOCX read, OCR, text search, VTT read, scripting) is recorded as present (with access path/command) or missing (with fallback/suggestion).
2. **Given** a user preference for a capability's tool, **When** the check runs, **Then** the preference takes precedence over the bundled default order.
3. **Given** missing tools, **When** the check completes, **Then** the tool only suggests install actions; it installs nothing and changes no environment settings by itself.

---

### User Story 5 - Switch or add harness targets (Priority: P5)

A user who set up for one harness later wants the same workspace to work in another
(e.g., Copilot → also Claude). They add the second harness's agent files without losing
their existing setup or customizations.

**Why this priority**: Multi-harness reach is the differentiator versus single-agent
tools, but a single-harness MVP already delivers value.

**Independent Test**: Scaffold for harness A, then add harness B; verify B's files appear
in B's native locations/formats, A's files and user customizations remain intact.

**Acceptance Scenarios**:

1. **Given** a workspace scaffolded for harness A, **When** the user adds harness B, **Then** B-native agent files are created and A's files remain byte-identical.
2. **Given** a workspace already targeting harness B, **When** the user adds B again, **Then** the operation is idempotent and user-modified files are not silently overwritten.

---

### User Story 6 - Preview changes before writing (Priority: P6)

A cautious user runs any scaffolding operation with a preview option and sees exactly
which files would be created, merged, or skipped, without anything being written.

**Why this priority**: Trust and safety (Constitution II); enhances but does not gate the
core flows.

**Independent Test**: Run init (or any add/upgrade command) with the preview flag; verify
the reported file plan matches what a real run would do and that the directory is
unchanged.

**Acceptance Scenarios**:

1. **Given** any target directory, **When** an operation runs in preview mode, **Then** no files or folders are created or modified and the full plan is printed.

---

### Edge Cases

- Target directory is non-empty and contains files that collide with scaffolding paths (same names, different content): the tool must not silently overwrite; it reports the collision and requires explicit consent or skips.
- Target directory is read-only or the user lacks write permission: clear error, no partial scaffolding left behind (or a clear report of what was created before failure).
- A previously scaffolded file was hand-edited by the user: re-running never silently reverts their edits; upgrade must detect and protect them.
- Selected harness requires no locally installed CLI (agent runs in an IDE or cloud): scaffolding still works without checking for that harness's binary.
- Invalid or unreadable `.studykit` state from a previous run: actionable error rather than a crash or silent reset.
- Path contains spaces or non-ASCII characters: handled correctly on macOS, Linux, and Windows.
- The ported agent's companion-file references (tooling guide, suggestions log, Windows helper script) must remain valid in every harness's file layout, not just the reference vault's layout.
- Recommended tool absent from PATH but installed elsewhere (e.g., Homebrew prefixes on macOS, Office COM on Windows): the check reports actual accessibility rather than assuming PATH presence; recorded tool state can go stale and must be re-probeable.
- Subject/module names collide with existing folders or contain path-unsafe characters: clear validation error, nothing created.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The tool MUST provide an initialization command (`studykit-cli init`) that scaffolds a study workspace at `--root <path>` when given, otherwise in the current directory. Init accepts an optional `--harness <name>` argument (e.g. `--harness copilot`); when omitted, the harness is chosen interactively or must be defaulted in non-interactive mode. Init creates workspace + harness scaffolding only, not subjects or modules.
- **FR-002**: Users MUST be able to select the target agent harness. The v1 launch set MUST be exactly: GitHub Copilot, Claude Code (CLI), and the Claude desktop Cowork surface. OpenAI Codex and other harnesses are deferred beyond v1; adding them later MUST NOT require core changes (Constitution I).
- **FR-003**: Initialization MUST create a documented workspace skeleton, harness-native agent/instruction files placed where the selected harness discovers them, and a `.studykit` state directory recording installed harnesses, template version, and tooling availability.
- **FR-004**: The CLI MUST be named `studykit-cli` (owner decision: command matches PyPI package name) with commands: `init`, `add subject <name>`, `add module` (alias: `add chapter`), `add harness <name>`, `upgrade`, `check-tools`. Subject folder names are the verbatim user-provided string (typically short codes like `AAS`), validated for path safety. Each subject folder MUST contain, created empty: `Subject Material/`, `Subject Material/Reference Question Papers/`, and `attachments/`. Modules are folders named `Module N - <Title>/` (N required, title optional — `Module N/` when omitted); lecture subfolders are named `Lecture N/` where N is any user-chosen number (need not start at 1 or be contiguous).
- **FR-005**: The tool MUST never silently overwrite or delete existing user files; replacements require explicit consent (e.g., a force flag), and collisions MUST be reported.
- **FR-006**: Re-running any command with identical inputs MUST be safe and idempotent (no duplicates, no data loss, clear skip/add report).
- **FR-007**: Every file-writing operation MUST offer a preview (dry-run) mode that reports the exact planned changes without writing anything.
- **FR-008**: Every operation MUST be runnable fully non-interactively via flags; missing required selections in non-interactive mode MUST fail fast with an actionable error, never hang.
- **FR-009**: The tool MUST use meaningful exit codes (0 success, non-zero failure), print progress to standard output and errors to standard error.
- **FR-010**: Generated artifacts MUST derive from readable, version-controlled templates; project-level overrides MUST take precedence over bundled defaults in a documented, deterministic resolution order.
- **FR-011**: The tool MUST support adding a second harness to an existing workspace without disturbing the first harness's files or user customizations. Default behavior of every command MUST be add-only: missing items are created, existing files are never modified. Refreshing previously generated files MUST require a dedicated, explicit upgrade command.
- **FR-012**: All scaffolding MUST work offline; any network download requires an explicit user action.
- **FR-013**: The tool MUST run on macOS, Linux, and Windows, handling platform-specific paths safely.
- **FR-014**: The tool MUST NOT collect telemetry without opt-in, and generated files MUST NOT embed secrets.
- **FR-015**: The tool MUST port the owner's existing "Teach Me" agent (interactive slide-based teaching with quizzes and running-note updates) into each supported harness's native agent format, preserving its teaching behavior and its existing configurability as-is; no new configuration surface is added in v1. Companion files the agent relies on (platform-tooling reference, tooling-suggestions log, Windows extraction helper script) MUST be included with valid relative paths in every harness layout. Agent-created notes follow the vault convention: `Module N - <Title>.md` at subject level. Questionnaire files are deferred to a later release.
- **FR-016**: Instruction files relevant to the teaching agent's operation in the reference vault (Obsidian Markdown conventions, MathJax formatting, running-notes/MyNotes rules) MUST be included in the scaffold via each harness's native instructions mechanism. Vault instructions unrelated to studying (e.g., recipe-file rules) are excluded.
- **FR-017**: Generated Markdown notes MUST follow the reference workflow's Obsidian-compatible conventions (internal wikilinks, MathJax `$`/`$$` delimiters, callouts) for v1; editor-neutral output may be revisited in later versions.
- **FR-018**: The tool MUST provide an explicit upgrade command that refreshes previously generated files to the installed template version; it MUST distinguish user-modified files from untouched ones, never silently discard user modifications, and support preview.
- **FR-019**: When adding a subject, the tool MUST display guidance for populating subject material: course handout/syllabus/outline; textbooks named `T1-<book name>`, `T2-…`; reference books named `R1-<book name>`, `R2-…` (formats like PDF/DOC; optional); other instructor-provided material. When adding a module/lecture, it MUST state that each lecture folder expects the teaching slides/deck and optionally a transcript (highly recommended). The CLI MUST NOT create notes files — only the teaching agent creates and updates those. Questionnaire files are out of scope for v1.
- **FR-020**: v1 MUST support the module-wise lesson structure only (module folder → lecture subfolders → slides + optional transcript). The workspace state MUST record each subject's structure type so different subjects can use different structures (module-wise or lecture-wise) in later versions without breaking existing workspaces. Mixing both structures within one subject is out of scope. Lecture-wise structure is not implemented in v1.
- **FR-021**: The tool MUST ship a per-platform recommended tool manifest covering the capabilities the teaching agent needs (text search, PDF text extraction, PDF page counting/rendering, PPTX→PDF export incl. hidden slides, DOCX text+embedded-image extraction, OCR, transcript/VTT reading, Python scripting), with an ordered fallback list per capability and known access locations per OS (derived from the owner's platform-tooling reference and Windows helper).
- **FR-022**: The tool MUST provide a tooling check that probes actual availability on the current machine, records results (capability → tool, access path/command, fallback order) in `.studykit` state consumable by the teaching agent, and re-probes on demand. It MUST only suggest installs for gaps — never install tools or change environment settings itself (matching the agent's safeguards). User tool preferences MUST override bundled defaults.

### Key Entities

- **Study workspace**: the scaffolded root — subject folders, harness files, and `.studykit` state (installed harnesses, template version, structure types, tooling record) enabling safe re-runs.
- **Harness integration**: a named adapter describing where a harness discovers skills/agents/instructions and the file format it expects (Copilot vs. Claude Code vs. Cowork).
- **Template**: a version-controlled source artifact for generated files, resolvable with project-level overrides.
- **Subject**: a folder for one course directly under the root; mandatory subfolders: subject material (containing reference question papers), attachments. Holds either module-wise or (future) lecture-wise lesson structure.
- **Module**: a syllabus chapter within a subject; folder containing per-lecture subfolders.
- **Lecture**: a subfolder of a module holding the teaching slides/deck and optionally a transcript; the unit the teaching agent teaches from.
- **Teaching agent**: the ported "Teach Me" agent definition plus companion files (tooling reference, suggestions log, Windows helper), rendered per harness; sole creator of notes files.
- **Tool manifest / tooling record**: recommended per-platform tools with ordered fallbacks (manifest, bundled) vs. probed actual availability and user preferences (record, in `.studykit`).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A new user goes from an empty directory to a teaching-ready workspace (init + first subject + first module) in under 3 minutes using at most 3 commands.
- **SC-002**: Immediately after initialization, the selected harness discovers the generated agents/skills with zero manual fix-ups (verified per supported harness).
- **SC-003**: Re-running any command 10 consecutive times produces zero unintended file changes (byte-identical workspace after the first run).
- **SC-004**: 100% of scripted non-interactive runs complete without waiting for input; failures always exit non-zero with an actionable message.
- **SC-005**: Preview mode reports exactly the changes a real run makes (plan/actual match in every tested scenario), and leaves the workspace untouched.
- **SC-006**: In a collision test suite (pre-existing and hand-edited files), zero user files are lost or silently modified.
- **SC-007**: The ported teaching agent completes the reference teaching workflow (session intake → topic teaching → quiz → running-notes update) on every supported harness without manual agent-file fixes.
- **SC-008**: On test machines with known tool sets (one macOS, one Windows), the tooling record matches actual availability for 100% of probed capabilities, including tools installed outside PATH.
- **SC-009**: Zero CLI operations install software, modify environment settings, or create notes files.

## Assumptions

- Primary users are learners/instructors who already use at least one AI coding harness; study-kit is for personal or classroom study workflows, not a hosted service.
- v1 scope: init, add subject, add module/lectures, add harness, upgrade, tooling check, preview, non-interactive operation. Lecture-wise structure, mixing modes, publishing/sharing kits, remote template registries, and GUIs are out of scope for v1 (lecture-wise provisioned via recorded structure type).
- Reference model: the owner's Obsidian study vault (`learn/S2` layout: `Module N Material/`, `Subject Material/`, `attachments/`, notes `.md` files) with its `teach-me` agent, `references/platform-tooling.md`, Windows helper `scripts/course-prep-windows.ps1`, dated tooling-suggestions log, and study-relevant instruction files. study-kit generalizes this structure; personal study content is not copied.
- Derived tool baseline (from reference docs, to be confirmed per platform by owner): macOS/Linux — `rg`, Poppler (`pdftotext`, `pdfinfo`, `pdftoppm`), LibreOffice `soffice` (hidden-slide export flag), Python; Homebrew prefixes probed when absent from PATH. Windows — same CLIs when present, else Windows PowerShell 5.1 helper (WinRT PDF render + OCR, PowerPoint COM export incl. annotations removal, DOCX zip/XML read, VTT reader, contact sheets), `Select-String`/editor search fallback; Python/Node expected present. macOS Swift/AppKit contact-sheet tooling was used ad hoc and is not assumed bundled.
- Tooling baseline accepted 2026-12-13 (round 4); owner may verify/update the Windows list during implementation, handled via the manifest without core changes.
- All open clarification items resolved as of 2026-12-13 round 4: Obsidian format kept for v1, `chapter` alias, teach-me ported as-is with existing configurability, module-wise only in v1.
- Cowork and Claude Code share agent content but may differ in discovery location/format; per-harness adapters handle the differences.
- Harness file-format conventions follow each harness's public documentation at implementation time; where a harness defines no schema, documented conventions are used.
- Implementation language decided at plan time (Python/uv); distribution channel decided 2026-12-13: PyPI + git-install (see Clarifications, Phase 10 tasks). Single-command installation satisfied by `uv tool install studykit-cli`. Python availability is expected for agent tooling.
