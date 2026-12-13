# Quickstart & Validation Guide: study-kit v1

Validation scenarios proving the feature end-to-end. Implementation details live in
tasks.md; contracts in [contracts/cli.md](./contracts/cli.md); state shapes in
[data-model.md](./data-model.md).

## Prerequisites

- Python ≥ 3.11 and [uv](https://docs.astral.sh/uv/)
- Repo checkout of study-kit

## Setup (development)

```bash
uv sync                 # installs deps + dev group (pytest)
uv run studykit-cli --help # CLI responds
uv run pytest           # full suite
```

Single-command install check (Constitution: Additional Constraints):

```bash
uv tool install --from . study-kit --force
studykit-cli --help
```

## Scenario 1 — Init MVP (User Story 1, SC-001/002)

```bash
mkdir /tmp/sk-demo && cd /tmp/sk-demo
studykit-cli init --harness copilot --non-interactive
```

Expect: exit 0; `.studykit/state.json` + `tools.json`; Copilot agent/instruction files
(incl. teach-me + companions with valid relative paths); summary + tool report; no
subject folders; no `.md` notes files anywhere. Repeat for `claude-code`, `cowork` in
fresh dirs. Verify per-harness discovery manually per research.md checklist (SC-002).

## Scenario 2 — Subjects & modules (User Story 2, FR-004/019)

```bash
studykit-cli add subject AAS --non-interactive
studykit-cli add module 1 --title "Introduction" --lectures 1,2,5 --non-interactive
studykit-cli add chapter 2 --lectures 3 --non-interactive   # alias works
```

Expect tree:

```text
AAS/Subject Material/Reference Question Papers/
AAS/attachments/
AAS/Module 1 - Introduction/Lecture 1/  Lecture 2/  Lecture 5/
AAS/Module 2/Lecture 3/
```

Guidance text printed (T#/R# naming, slides+transcript). Zero notes/questionnaire files
created (SC-009). Re-run all three commands → byte-identical tree, skip reports
(SC-003).

## Scenario 3 — Safety: collisions, idempotency, dry-run (SC-003/005/006)

```bash
echo "mine" > AAS/attachments/keep.txt          # user file
studykit-cli init --harness copilot --non-interactive --dry-run   # plan only
studykit-cli init --harness copilot --non-interactive             # add-only re-run
```

Expect: dry-run writes nothing and plan == real run changes; user file untouched;
hand-edit a generated agent file, re-run init → file preserved + conflict reported;
`upgrade --dry-run` lists it as user-edited skip; `upgrade` refreshes only untouched
files; `upgrade --force` replaces with warning.

## Scenario 4 — Non-interactive contract (User Story 3, SC-004)

```bash
studykit-cli init --non-interactive < /dev/null    # defaults, no hang
studykit-cli add module 3 --non-interactive        # >1 subject → exit 2 fast
studykit-cli init --harness bogus --non-interactive # exit 2, lists ids, nothing created
```

Expect: no prompt ever blocks; exit codes per contract; errors on stderr only.

## Scenario 5 — Tooling check (User Story 4, SC-008)

```bash
studykit-cli check-tools            # human report
studykit-cli check-tools --json     # machine report
studykit-cli check-tools --prefer pdf-text=pdftotext
```

Expect on this macOS machine: `rg`/`pdftotext`/`pdfinfo`/`pdftoppm`/`soffice`/python
resolved with access paths (incl. Homebrew prefix probing); missing tools → suggestion
only; `tools.json` matches reality; preference persisted and honored. Windows: run
helper-mode probes via Windows PowerShell 5.1 (validated on owner's Windows machine
during implementation).

## Scenario 6 — Multi-harness add (User Story 5)

```bash
studykit-cli add harness claude-code --non-interactive
```

Expect: Claude files created; Copilot files byte-identical (hash-compare); state lists
both harnesses; re-run idempotent.

## Scenario 7 — Agent smoke (SC-007, manual per harness)

Open the workspace in each harness; confirm the teach-me agent is discoverable; run a
short teaching session against sample slides; confirm notes files are created **by the
agent** in vault-convention locations and the tooling reference paths resolve.

## Automated coverage map

| Suite | Covers |
|-------|--------|
| tests/contract | exit codes, flag validation, stdout/stderr split, dry-run purity (Scenarios 3–4) |
| tests/integration | golden trees per harness, idempotency ×10, collision/upgrade matrix (Scenarios 1–3, 6) |
| tests/unit | plan diff statuses, state schema/errors, template override resolution, probe fallback order (Scenario 5 logic) |