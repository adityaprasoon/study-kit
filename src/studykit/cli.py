"""study-kit CLI. Command contracts: specs/001-cli-scaffolding/contracts/cli.md.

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

app = typer.Typer(add_completion=False, no_args_is_help=True, pretty_exceptions_enable=False)
add_app = typer.Typer(add_completion=False, no_args_is_help=True, help="Add subjects, modules, or harnesses.")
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
        emit(f"study-kit {__version__}")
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
                f"{ctx.root} is not empty. Add study-kit scaffolding (existing files preserved)?"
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

    manifest = load_manifest()
    record = run_check(ctx.root, manifest)
    if not ctx.dry_run:
        save_tools(ctx.root, record)
        save_state(ctx.root, ws)
    for line in human_report(record):
        emit(line)

    emit()
    emit("Next steps:")
    emit("  study-kit add subject <NAME>     # e.g. AAS")
    emit("  study-kit add module 1 --title \"Introduction\" --lectures 1,2")
    if harness == "cowork":
        emit("  Upload .studykit/dist/teach-me-skill.zip at claude.ai/customize for Cowork.")


def handle_state_error(exc: StateError) -> None:
    fail(str(exc), code=1)


def main() -> None:
    try:
        app()
    except StateError as exc:
        handle_state_error(exc)
    except WorkspaceError as exc:
        fail(str(exc), code=2)


if __name__ == "__main__":
    main()
