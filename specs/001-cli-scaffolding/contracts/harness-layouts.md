# Contract: Generated Harness Layouts

Verified formats: see [research.md](../research.md) R1/R2. Shared skill core frontmatter
MUST use only the portable Agent Skills subset (`name`, `description`, `license`,
`compatibility`, `metadata`, `allowed-tools`); skill dir name == `name` == `teach-me`.

## copilot (init --harness copilot)

```text
.github/
├── agents/teach-me.agent.md        # thin wrapper: description (required), tools,
│                                   # user-invocable: true; body < 30k chars;
│                                   # points to .github/skills/teach-me/SKILL.md
├── skills/teach-me/
│   ├── SKILL.md                    # ported teaching content (full behavior)
│   ├── references/platform-tooling.md
│   ├── scripts/course-prep-windows.ps1
│   └── suggestions/teach-me-agent.md
├── copilot-instructions.md         # study workspace context + skill pointer
└── instructions/
    ├── obsidian.instructions.md    # applyTo globs preserved from reference vault
    ├── mathjax.instructions.md
    └── my-notes.instructions.md
```

## claude-code (init --harness claude-code | add harness claude-code)

```text
.claude/skills/teach-me/            # same skill core, byte-identical content
├── SKILL.md                        # /teach-me invocation; main-conversation skill
├── references/platform-tooling.md
├── scripts/course-prep-windows.ps1
└── suggestions/teach-me-agent.md
CLAUDE.md                           # short pointer: workspace layout, skill usage,
                                    # study instructions inline or linked
```

No `.claude/agents/` subagent (cannot ask the learner questions — research R1).

## cowork (init --harness cowork | add harness cowork)

```text
CLAUDE.md                           # folder instructions (Cowork "Folder instructions")
.studykit/dist/teach-me-skill.zip   # uploadable skill folder zip (SKILL.md at
                                    # teach-me/SKILL.md inside); upload steps printed
                                    # + README in dist/
```

Cowork loads skills from the claude.ai account (zip upload at claude.ai/customize);
local folder `.claude/skills/` auto-discovery is NOT relied upon (undocumented).
When copilot/claude-code and cowork coexist, CLAUDE.md is shared; adapters must produce
identical CLAUDE.md content or merge deterministically (single template owner:
claude-code template wins; cowork adds nothing conflicting).

## Cross-harness invariants

- Skill core content identical across harnesses (single template source; Constitution I/V).
- All relative references inside SKILL.md resolve within the skill folder.
- Adding harness B never modifies harness A files (byte-identical; FR-011).
- Agent/instruction frontmatter validated per-harness in tests (Constitution V).