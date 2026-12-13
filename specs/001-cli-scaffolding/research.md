# Phase 0 Research: Study Kit CLI Scaffolding

Researched 2026-12-13 (background research agent; official docs fetched same day).
All technical-context unknowns resolved; open risks flagged at bottom.

## R1. How to port the Teach Me agent across harnesses

**Decision**: Skill-first. The ported teaching content lives in one Agent-Skills-format
folder `teach-me/` (`SKILL.md` + `references/platform-tooling.md` +
`scripts/course-prep-windows.ps1` + seeded tooling-suggestions log). Per harness:
- Copilot: thin `.github/agents/teach-me.agent.md` (agent-picker entry) pointing to
  `.github/skills/teach-me/SKILL.md`.
- Claude Code: `.claude/skills/teach-me/` (invoked `/teach-me`), plus `CLAUDE.md` pointer.
- Cowork: `CLAUDE.md` folder instructions + uploadable skill zip (Cowork loads skills
  from the claude.ai account, not from local `~/.claude` or undocumented folder paths).

Shared `SKILL.md` frontmatter restricted to the portable Agent Skills spec subset:
`name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools` —
Claude-extension fields (`disable-model-invocation`, `user-invocable`) cause hard
upload errors in Cowork, so they are excluded from the shared skill file.

**Rationale**: Skills run in the main conversation on all three surfaces → multi-turn
teaching and asking the learner questions work. Claude Code **subagents cannot ask the
user questions** (`AskUserQuestion` is filtered out) — disqualifying for an interactive
tutor. Copilot agent body is capped at 30,000 chars (teach-me source is ~38 KB) — the
thin-wrapper + skill split avoids the cap. One content core keeps adapters thin
(Constitution I).

**Alternatives considered**: Claude Code subagent (rejected: no user interaction);
`--agent` main-session agent (works but replaces system prompt — invasive);
`.claude/commands/*.md` (legacy, merged into skills, no supporting files);
companions beside `.agent.md` (owner's current vault pattern — not officially
documented; stray `.md` under `.github/agents/` may be mis-detected as agents).

Sources: code.claude.com/docs/en/skills.md, /sub-agents.md;
code.visualstudio.com/docs/agents/reference/custom-agent-file-reference.md (12/9/2026);
github docs custom-agents-configuration.md (30k cap, frontmatter), creating-adding-skills.md;
claude.com/docs/cowork/overview.md, /guide/plugins.md;
support.claude.com articles 12512180 (frontmatter subset), 13345190 (Cowork interactivity).

## R2. Harness file locations & formats (adapter contracts)

**Decision**:
- **copilot**: `.github/agents/teach-me.agent.md` (required `description`;
  `tools: ['read','search','edit','execute', ...]`; `user-invocable: true`);
  `.github/skills/teach-me/` (SKILL.md name must match dir, lowercase-hyphen, ≤64 chars;
  description ≤1024); `.github/copilot-instructions.md` + study-relevant
  `.github/instructions/*.instructions.md` (`applyTo` glob frontmatter).
- **claude-code**: `.claude/skills/teach-me/SKILL.md` (+ companions); `CLAUDE.md`
  pointer (kept short, <200 lines guidance).
- **cowork**: working-folder `CLAUDE.md` (folder instructions; documented on the
  legacy Cowork page — likely still valid, flagged); skill zip generated under
  `.studykit/dist/teach-me-skill.zip` + printed upload instructions
  (claude.ai/customize → upload). Folder name must match skill name; `SKILL.md` required.

**Rationale**: All verified against current official docs (see R1 sources); chatmodes
renamed to custom agents in VS Code 1.106 — `.agent.md` is the stable format.

**Alternatives**: AGENTS.md-only (instructions, not an agent); relying on Cowork
auto-discovery of project `.claude/skills/` (undocumented — do not rely).

## R3. CLI stack & packaging (spec-kit parity)

**Decision**: Python ≥3.11; runtime deps `typer` + `rich` only; build backend
`hatchling`; console script `studykit-cli = "studykit.cli:main"`; src layout
`src/studykit/`; assets bundled inside the package (`src/studykit/assets/…`, read via
`importlib.resources`); tests `pytest`; lint `ruff` (spec-kit flags `shell=True` via
S602/604/605 — adopt same). Install: `uv tool install study-kit` / `--from git+…`.

**Rationale**: Verified spec-kit `pyproject.toml` (main, v1.5.1.dev0): Python ≥3.11,
typer/rich, hatchling, packages under src/, assets bundled "so init works without
network access". Offline requirement (FR-012) → no httpx/network deps. Minimal deps
beyond spec-kit's (no yaml/pydantic/mcp needed: state is JSON, no MCP server in v1).

**Alternatives**: argparse (zero-dep but weaker UX); setuptools/uv_build backends
(hatchling matches spec-kit and force-include supports asset bundling).

**Asset-naming note**: store template dirs **undotted** in the package
(`assets/templates/copilot/github/…`, `claude-code/claude/…`) and map to dotted
destination names (`.github/`, `.claude/`) at scaffold time — avoids git/wheel
tooling dropping dot-directories. Wheel contents must be smoke-tested with `uv build`
+ clean-venv install (quickstart).

Sources: raw.githubusercontent.com/github/spec-kit/main/pyproject.toml;
hatch.pypa.io/latest/config/build/; docs.python.org/3/library/importlib.resources.html.

## R4. Per-platform tool manifest baseline

**Decision** (from owner's `platform-tooling.md`, Windows helper, dated suggestions
log — inspected directly; owner accepted 2026-12-13):

| Capability | macOS/Linux ordered candidates | Windows ordered candidates |
|------------|-------------------------------|----------------------------|
| text-search | `rg` → editor/grep fallback note | `rg` → `Select-String` (PowerShell) |
| pdf-text | `pdftotext` (Poppler) | `pdftotext` → helper `Pdf` mode (WinRT render + OCR) |
| pdf-info | `pdfinfo` | `pdfinfo` → helper `Pdf` (page count) |
| pdf-render | `pdftoppm` | `pdftoppm` → helper `Pdf` (Windows.Data.Pdf) |
| pptx-export | `soffice` (+ExportHiddenSlides flag) | `soffice` → helper `Pptx` (COM; `-RemoveAnnotations` opt) |
| docx-read | unzip/XML note (stdlib python) | helper `Docx` (zip/XML + embedded images) |
| ocr | (none bundled; note macOS native options) | helper `OcrFiles` (Windows.Media.Ocr; installed languages only) |
| vtt-read | plain-text read (python) | helper `Vtt` |
| python | `python3`/`python` | `python` (py launcher note) |

Probe methods: `shutil.which`; macOS extra prefixes `/opt/homebrew/bin`,
`/usr/local/bin` (probe, never assume/install); Windows read-only
`powershell.exe` (5.1) `Get-Command` + registry existence probe for Office COM.
Helper script bundled at `scripts/course-prep-windows.ps1` within the skill folder.
ContactSheet mode included with helper; macOS Swift/AppKit contact-sheet tooling was ad
hoc — not bundled in v1. All probes read-only; suggestions only (SC-009).

**Rationale**: Matches the tools actually observed in owner's sessions; hidden-slide
export flag and PS 5.1 requirement are recorded lessons from the suggestions log.

**Alternatives**: bundling/installing tools (violates never-mutate-environment);
Python PDF libs as primary (owner's agent contract forbids environment changes;
manifest may list them as suggestions only).

## R5. Idempotency & upgrade mechanics

**Decision**: content-hash FileRecords in `.studykit/state.json` (sha256 at write
time); plan/status classification (new / skip-identical / conflict-user-file /
user-edited / refresh) computed before any write; single applier write path; dry-run
returns the identical plan. Empty folders preserved via `.gitkeep` when inside a git
repo (otherwise plain directories).

**Rationale**: satisfies FR-005/006/007/018 with one mechanism; no external deps.

**Alternatives**: mtime-based detection (unreliable across checkouts); three-way merge
for user-edited files (v2 candidate — v1 skips + reports).

## Open risks (tracked, non-blocking)

1. Cowork `CLAUDE.md` folder-instructions documented on legacy page only — verify in
   current Cowork during implementation (SC-002 manual check); fallback: project
   Instructions paste (README guidance).
2. Cowork plugin-manifest format unverified — v1 ships a plain **skill zip** (folder +
   SKILL.md), not a plugin, avoiding the unverified manifest.
3. Copilot-harness relative-link resolution from agent files unspecified — mitigated
   by thin wrapper referencing skill paths from repo root.
4. Hatch wheel asset inclusion — must be verified by clean-install smoke test
   (quickstart setup section).