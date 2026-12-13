<!--
Sync Impact Report
==================
Version change: (template placeholder) → 1.0.0 (initial ratification)
Modified principles: n/a — initial adoption; all template placeholders replaced:
  - PRINCIPLE_1 → I. Harness-Agnostic Core
  - PRINCIPLE_2 → II. Safe, Idempotent Scaffolding (NON-NEGOTIABLE)
  - PRINCIPLE_3 → III. CLI-First & Scriptable
  - PRINCIPLE_4 → IV. Template Transparency
  - PRINCIPLE_5 → V. Verified Scaffolding Behavior
Added sections: Additional Constraints; Development Workflow & Quality Gates
Removed sections: none
Follow-up TODOs: none in this document. Feature-level open questions (exact harness
targets, scaffolded content, update behavior) are tracked in the feature spec, not here.
-->

# Study Kit Constitution

## Core Principles

### I. Harness-Agnostic Core

All scaffolding logic MUST live in a harness-agnostic core. Harness-specific behavior
(file locations, file formats, frontmatter/schema conventions for GitHub Copilot, Claude,
Codex, and future harnesses) MUST be isolated in per-harness integration adapters. Adding
a new harness MUST NOT require changes to core scaffolding logic.

Rationale: study-kit's value is authoring study content once and targeting many agent
harnesses; leakage of harness details into the core destroys that leverage.

### II. Safe, Idempotent Scaffolding (NON-NEGOTIABLE)

The CLI MUST never silently overwrite, delete, or corrupt existing user files. Re-running
any command on the same project MUST be safe: identical inputs produce identical outputs,
and pre-existing files are preserved, merged, or replaced only with explicit user consent
(e.g., a force flag). A preview/dry-run MUST be available for every operation that writes
files.

Rationale: the tool operates inside real, often non-empty repositories; user trust depends
on zero data loss.

### III. CLI-First & Scriptable

Every capability MUST be usable non-interactively via arguments and flags (no prompt may
block an automation run). Human-readable progress goes to stdout, errors to stderr, and
exit codes MUST be meaningful (0 success, non-zero failure). Interactive conveniences are
allowed only when a terminal is present and non-interactive mode is not requested.

Rationale: study-kit is driven by humans and by agents/CI alike, mirroring spec-kit's
`--non-interactive` contract.

### IV. Template Transparency

Every generated artifact MUST derive from a readable, version-controlled template that
users can inspect and override at project level. Resolution order MUST be deterministic
and documented: project overrides take precedence over bundled defaults. No generated
content may exist without a visible template source.

Rationale: users must be able to trust, audit, and customize what lands in their repos.

### V. Verified Scaffolding Behavior

Every command and every harness integration MUST have automated tests asserting the
generated file tree and file contents (golden/snapshot tests) before release. Bug fixes
MUST add a regression test. Generated skill/agent files MUST be validated against the
target harness's documented format or schema wherever one exists.

Rationale: silent format drift breaks downstream agents; tests are the contract.

## Additional Constraints

- Cross-platform: supported on macOS, Linux, and Windows; path handling MUST be
  platform-safe.
- Offline by default: initialization and scaffolding MUST work without network access;
  any remote download requires an explicit user action.
- Privacy: no telemetry without opt-in; generated files MUST never contain secrets, and
  documentation MUST warn about credentials stored in agent folders.
- Implementation language, stack, and distribution channel are chosen at plan time
  (`/speckit-plan`); the choice MUST support single-command installation.

## Development Workflow & Quality Gates

- Spec-driven development: constitution → specify → clarify → plan → tasks → analyze →
  implement. No feature is implemented without an approved spec and task list.
- Every PR/review MUST verify compliance with this constitution; deviations MUST be
  justified in writing or rejected (YAGNI applies).
- Quality gates before merge: automated tests pass, linting clean, and user-facing
  behavior changes documented.

## Governance

This constitution supersedes all other project practices. Amendments require a PR that
updates this file, includes a Sync Impact Report, and states the version-bump rationale.
Versioning policy: MAJOR for backward-incompatible principle removals or redefinitions,
MINOR for new principles or materially expanded guidance, PATCH for clarifications and
non-semantic refinements. Compliance is reviewed at every PR and via `/speckit-analyze`
before implementation.

**Version**: 1.0.0 | **Ratified**: 2026-12-13 | **Last Amended**: 2026-12-13
