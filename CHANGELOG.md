# Changelog

## 0.1.1 — 2026-12-13

- Fix idempotency: re-running `init` no longer rewrites the tooling record's
  `probed_at` timestamp; the cached record is reused and re-probing is done
  explicitly via `check-tools` (found by CI matrix).
- CI test fixes: platform-appropriate tool-preference assertions.

## 0.1.0 — 2026-12-13

First public release.

- `studykit-cli init` scaffolds a study workspace for GitHub Copilot, Claude Code,
  or Claude Cowork: portable Teach Me skill (teaching workflow, platform-tooling
  reference, Windows extraction helper), harness-native agent/instruction files,
  and a per-platform tooling probe recorded in `.studykit/`.
- `add subject` / `add module` (alias `add chapter`): subject folders with mandatory
  `Subject Material/Reference Question Papers/` and `attachments/`; module folders
  (`Module N - <Title>/`, title optional) with arbitrarily numbered `Lecture K/`
  subfolders; material and slides/transcript guidance. Notes files are created only
  by the Teach Me agent. Questionnaire files are planned for a later release.
- `add harness`: add another harness without touching existing files.
- `upgrade`: refresh generated files to bundled templates; hand-edited files are
  preserved and reported (`--force` to replace).
- `check-tools`: re-probe extraction/search tooling, `--json` report, persistent
  `--prefer CAPABILITY=TOOL` overrides. Suggestions only — nothing is installed.
- Safety: add-only defaults, idempotent re-runs, `--dry-run` on every writing
  command, `--non-interactive` fail-fast contract, exit codes 0/1/2, offline.
