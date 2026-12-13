"""studykit-cli CLI. Command contracts: specs/001-cli-scaffolding/contracts/cli.md.

Exit codes: 0 success, 1 operational failure, 2 usage/validation error.
Progress -> stdout, errors -> stderr. Non-interactive mode never prompts.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

import typer

from studykit import __version__
from studykit.core.state import HARNESS_IDS, StateError, load_state, save_state
from studykit.core.workspace import WorkspaceError


class StudyKitTyper(typer.Typer):
    """Typer app that maps our exceptions to contract exit codes even when
    commands are invoked directly (app() standalone catches SystemExit only)."""

    def __call__(self, *args, **kwargs):
        try:
            return super().__call__(*args, **kwargs)
        except typer.Exit as exc:
            sys.exit(exc.exit_code)
        except StateError as exc:
            print(f"error: {exc}", file=sys.stderr)
            sys.exit(1)
        except WorkspaceError as exc:
            print(f"error: {exc}", file=sys.stderr)
            sys.exit(2)


app = StudyKitTyper(add_completion=False, no_args_is_help=True, pretty_exceptions_enable=False)
add_app = StudyKitTyper(add_completion=False, no_args_is_help=True, help="Add subjects, modules, or harnesses.")
app.add_typer(add_app, name="add")


@dataclass
class Ctx:
    root: Path
    dry_run: bool
    non_interactive: bool
    force: bool


def is_interactive(ctx: Ctx) -> bool:
    return not ctx.non_interactive and sys.stdin.isatty()


def emit(message: str = "") -> None:
    print(message)


def fail(message: str, code: int = 2) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise typer.Exit(code)


def make_ctx(root: Path | None, dry_run: bool, non_interactive: bool, force: bool) -> Ctx:
    resolved = (root or Path.cwd()).expanduser().resolve()
    return Ctx(root=resolved, dry_run=dry_run, non_interactive=non_interactive, force=force)


def version_callback(value: bool) -> None:
    if value:
        emit(f"studykit-cli {__version__}")
        raise typer.Exit(0)


@app.callback()
def main_callback(
    version: bool = typer.Option(False, "--version", callback=version_callback, is_eager=True, help="Show version."),
) -> None:
    """Scaffold study workspaces and the Teach Me agent for your coding-agent harness."""


ROOT_OPT = typer.Option(None, "--root", help="Workspace root (default: current directory).")
DRY_OPT = typer.Option(False, "--dry-run", help="Print the exact file plan; write nothing.")
NI_OPT = typer.Option(False, "--non-interactive", help="Never prompt; fail fast on missing input.")
FORCE_OPT = typer.Option(False, "--force", help="Consent to replace colliding/user-edited files.")
PREFER_OPT = typer.Option(None, "--prefer", help="Persist tool preference: CAPABILITY=TOOL (repeatable).")


@app.command()
def init(
    root: Path = ROOT_OPT,
    harness: str = typer.Option(None, "--harness", help="Target harness: copilot, claude-code, cowork."),
    dry_run: bool = DRY_OPT,
    non_interactive: bool = NI_OPT,
    force: bool = FORCE_OPT,
) -> None:
    """Initialize a study workspace with harness agent files (no subjects yet)."""
    from studykit.core.applier import apply_plan
    from studykit.core.plan import classify
    from studykit.core.state import Workspace
    from studykit.integrations import base
    from studykit.tooling.manifest import load_manifest
    from studykit.tooling.report import human_report, run_check, save_tools

    ctx = make_ctx(root, dry_run, non_interactive, force)
    base.load_builtin_adapters()

    if harness is None:
        if is_interactive(ctx):
            harness = typer.prompt(
                f"Target harness ({', '.join(HARNESS_IDS)})", default="copilot"
            )
        else:
            harness = "copilot"
    adapter = base.get(harness)
    if adapter is None:
        fail(f"Unknown harness {harness!r}. Supported: {', '.join(HARNESS_IDS)}")

    ws = load_state(ctx.root)
    fresh = ws is None
    if fresh:
        if (
            any(ctx.root.iterdir())
            and is_interactive(ctx)
            and not ctx.force
            and not typer.confirm(
                f"{ctx.root} is not empty. Add studykit-cli scaffolding (existing files preserved)?"
            )
        ):
            fail("Aborted; nothing was created.", code=2)
        ws = Workspace.new(harnesses=[harness], template_version=__version__)
    elif harness not in ws.harnesses:
        ws.harnesses.append(harness)

    items = adapter.file_plan(ctx.root)
    classified = classify(ctx.root, items, ws)
    summary = apply_plan(ctx.root, classified, ws, dry_run=ctx.dry_run, force=ctx.force)

    prefix = "[dry-run] would create" if ctx.dry_run else "created"
    emit(f"{prefix} workspace for {adapter.display_name} at {ctx.root}")
    for line in summary.lines():
        emit(line)

    from studykit.tooling.report import load_tools

    record = load_tools(ctx.root)
    if record is None:
        record = run_check(ctx.root, load_manifest())
        if not ctx.dry_run:
            save_tools(ctx.root, record)
    else:
        emit("Tooling record cached; run `studykit-cli check-tools` to re-probe.")
    if not ctx.dry_run:
        save_state(ctx.root, ws)
    for line in human_report(record):
        emit(line)

    emit()
    emit("Next steps:")
    emit("  studykit-cli add subject <NAME>     # e.g. AAS")
    emit("  studykit-cli add module 1 --title \"Introduction\" --lectures 1,2")
    if harness == "cowork":
        emit("  Upload .studykit/dist/teach-me-skill.zip at claude.ai/customize for Cowork.")


SUBJECT_GUIDANCE = """Subject material — place these under {name}/Subject Material/ (you add them manually):
  - Course handout / syllabus / outline
  - Textbooks: T1-<book name>, T2-<book name>, ... (PDF/DOC/etc., optional)
  - Reference books: R1-<book name>, R2-<book name>, ... (optional)
  - Other instructor material: lecture notes, companion docs, ...
  - Previous/reference question papers go in Subject Material/Reference Question Papers/."""

LECTURE_GUIDANCE = """Each Lecture folder expects:
  - The slides/deck used for that lecture (required for teaching)
  - The lecture transcript (optional but highly recommended)
Notes files are created only by the Teach Me agent when you invoke it."""


def _run_add(ctx, ws, items) -> None:
    from studykit.core.applier import apply_plan
    from studykit.core.plan import classify

    classified = classify(ctx.root, items, ws)
    summary = apply_plan(ctx.root, classified, ws, dry_run=ctx.dry_run, force=ctx.force)
    for line in summary.lines():
        emit(line)
    if not ctx.dry_run:
        save_state(ctx.root, ws)


@add_app.command("subject")
def add_subject(
    name: str = typer.Argument(..., help="Subject folder name, verbatim (e.g. AAS)."),
    root: Path = ROOT_OPT,
    dry_run: bool = DRY_OPT,
    non_interactive: bool = NI_OPT,
    force: bool = FORCE_OPT,
) -> None:
    """Add a subject with mandatory material/attachment folders."""
    from studykit.core.workspace import require_workspace, subject_plan

    ctx = make_ctx(root, dry_run, non_interactive, force)
    ws = require_workspace(ctx.root)
    target = ctx.root / name
    if target.exists() and not target.is_dir():
        fail(f"{name!r} exists as a file; choose another subject name.")
    items = subject_plan(ws, name)
    _run_add(ctx, ws, items)
    emit(SUBJECT_GUIDANCE.format(name=name))


def _add_module_impl(number, title, lectures, subject, root, dry_run, non_interactive, force) -> None:
    from studykit.core.workspace import (
        module_plan,
        parse_lectures,
        require_workspace,
        resolve_subject,
        validate_number,
    )

    ctx = make_ctx(root, dry_run, non_interactive, force)
    ws = require_workspace(ctx.root)
    n = validate_number(number, "Module number")
    lecture_numbers = parse_lectures(lectures) if lectures else []
    subject_name = resolve_subject(ws, subject)
    if title:
        from studykit.core.workspace import validate_name

        validate_name(title)
    items = module_plan(ws, subject_name, n, title, lecture_numbers)
    _run_add(ctx, ws, items)
    if lecture_numbers:
        emit(LECTURE_GUIDANCE)


@add_app.command("module")
def add_module(
    number: str = typer.Argument(..., help="Module number (>= 1)."),
    title: str = typer.Option(None, "--title", help="Optional module title."),
    lectures: str = typer.Option(None, "--lectures", help="Comma-separated lecture numbers, e.g. 1,2,5."),
    subject: str = typer.Option(None, "--subject", help="Subject name (defaulted if only one subject)."),
    root: Path = ROOT_OPT,
    dry_run: bool = DRY_OPT,
    non_interactive: bool = NI_OPT,
    force: bool = FORCE_OPT,
) -> None:
    """Add a module folder with per-lecture subfolders."""
    _add_module_impl(number, title, lectures, subject, root, dry_run, non_interactive, force)


@add_app.command("chapter", hidden=False)
def add_chapter(
    number: str = typer.Argument(..., help="Module (chapter) number (>= 1)."),
    title: str = typer.Option(None, "--title", help="Optional module title."),
    lectures: str = typer.Option(None, "--lectures", help="Comma-separated lecture numbers, e.g. 1,2,5."),
    subject: str = typer.Option(None, "--subject", help="Subject name (defaulted if only one subject)."),
    root: Path = ROOT_OPT,
    dry_run: bool = DRY_OPT,
    non_interactive: bool = NI_OPT,
    force: bool = FORCE_OPT,
) -> None:
    """Alias for `add module`."""
    _add_module_impl(number, title, lectures, subject, root, dry_run, non_interactive, force)


@add_app.command("harness")
def add_harness(
    harness_id: str = typer.Argument(..., help="Harness to add: copilot, claude-code, cowork."),
    root: Path = ROOT_OPT,
    dry_run: bool = DRY_OPT,
    non_interactive: bool = NI_OPT,
    force: bool = FORCE_OPT,
) -> None:
    """Add another harness's agent files without touching existing ones."""
    from studykit.core.workspace import require_workspace
    from studykit.integrations import base

    ctx = make_ctx(root, dry_run, non_interactive, force)
    ws = require_workspace(ctx.root)
    base.load_builtin_adapters()
    adapter = base.get(harness_id)
    if adapter is None:
        fail(f"Unknown harness {harness_id!r}. Supported: {', '.join(HARNESS_IDS)}")
    if harness_id not in ws.harnesses:
        ws.harnesses.append(harness_id)
    items = adapter.file_plan(ctx.root)
    _run_add(ctx, ws, items)
    emit(f"Harness {adapter.display_name} ready.")
    if harness_id == "cowork":
        emit("Upload .studykit/dist/teach-me-skill.zip at claude.ai/customize for Cowork.")


@app.command()
def upgrade(
    root: Path = ROOT_OPT,
    dry_run: bool = DRY_OPT,
    non_interactive: bool = NI_OPT,
    force: bool = FORCE_OPT,
) -> None:
    """Refresh generated files to the bundled template version.

    Untouched generated files are refreshed; user-edited files are preserved
    and reported (use --force to replace); deleted generated files are
    regenerated. User content files are never touched.
    """
    from studykit.core.applier import apply_plan
    from studykit.core.plan import classify
    from studykit.core.workspace import require_workspace
    from studykit.integrations import base

    ctx = make_ctx(root, dry_run, non_interactive, force)
    ws = require_workspace(ctx.root)
    base.load_builtin_adapters()

    items = []
    for harness_id in ws.harnesses:
        adapter = base.get(harness_id)
        if adapter is None:
            fail(f"Workspace references unknown harness {harness_id!r}.", code=1)
        items.extend(adapter.file_plan(ctx.root))

    ws.template_version = __version__
    classified = classify(ctx.root, items, ws, upgrade=True)
    summary = apply_plan(ctx.root, classified, ws, dry_run=ctx.dry_run, upgrade=True, force=ctx.force)
    lines = summary.lines()
    if lines:
        for line in lines:
            emit(line)
    else:
        emit("Everything up to date; nothing changed.")
    if summary.user_edited:
        emit("User-edited files were preserved. Review them, or re-run with --force to replace.")
    if not ctx.dry_run:
        save_state(ctx.root, ws)


@app.command("check-tools")
def check_tools(
    root: Path = ROOT_OPT,
    json_output: bool = typer.Option(False, "--json", help="Machine-readable report on stdout."),
    prefer: list[str] = PREFER_OPT,
    dry_run: bool = DRY_OPT,
) -> None:
    """Re-probe platform tooling for the teaching agent; record .studykit/tools.json."""
    import json as json_mod

    from studykit.core.workspace import require_workspace
    from studykit.tooling.manifest import load_manifest
    from studykit.tooling.report import human_report, run_check, save_tools

    ctx = make_ctx(root, dry_run, non_interactive=True, force=False)
    require_workspace(ctx.root)
    manifest = load_manifest()

    preferences = {}
    for entry in prefer or []:
        if "=" not in entry:
            fail(f"--prefer expects CAPABILITY=TOOL, got {entry!r}")
        cap, tool = entry.split("=", 1)
        cap_def = manifest["capabilities"].get(cap)
        if cap_def is None:
            fail(f"Unknown capability {cap!r}. Known: {', '.join(manifest['capabilities'])}")
        if tool not in [c["tool"] for c in cap_def["candidates"]]:
            known = ", ".join(c["tool"] for c in cap_def["candidates"]) or "(none bundled)"
            fail(f"Unknown tool {tool!r} for {cap}. Candidates: {known}")
        preferences[cap] = tool

    record = run_check(ctx.root, manifest, preferences)
    if not ctx.dry_run:
        save_tools(ctx.root, record)
    if json_output:
        emit(json_mod.dumps(record, indent=2))
    else:
        for line in human_report(record):
            emit(line)
    # exit 0 even with missing tools; report is the deliverable


def main() -> None:
    app()


if __name__ == "__main__":
    main()
