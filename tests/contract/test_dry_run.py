"""SC-005: --dry-run leaves workspace byte-identical; plan == real changes."""


def snapshot(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}


def test_dry_run_purity_all_commands(run_cli, workspace):
    assert run_cli("init", "--harness", "copilot", "--non-interactive").returncode == 0
    assert run_cli("add", "subject", "AAS", "--non-interactive").returncode == 0
    assert run_cli("add", "module", "1", "--lectures", "1", "--non-interactive").returncode == 0
    before = snapshot(workspace)
    for args in (
        ("init", "--harness", "copilot", "--non-interactive", "--dry-run"),
        ("add", "subject", "NLP", "--non-interactive", "--dry-run"),
        ("add", "module", "2", "--title", "X", "--lectures", "4", "--non-interactive", "--dry-run"),
        ("add", "harness", "claude-code", "--non-interactive", "--dry-run"),
        ("upgrade", "--non-interactive", "--dry-run"),
        ("check-tools", "--dry-run"),
    ):
        r = run_cli(*args)
        assert r.returncode == 0, (args, r.stderr)
        assert snapshot(workspace) == before, f"{args} wrote during dry-run"


def test_dry_run_plan_matches_real_changes(run_cli, workspace):
    assert run_cli("init", "--harness", "copilot", "--non-interactive").returncode == 0
    before = snapshot(workspace)
    plan = run_cli("add", "harness", "claude-code", "--non-interactive", "--dry-run")
    assert plan.returncode == 0
    real = run_cli("add", "harness", "claude-code", "--non-interactive")
    assert real.returncode == 0
    after = snapshot(workspace)
    # state metadata files are not file-plan artifacts; compare generated files only
    meta = {".studykit/state.json", ".studykit/tools.json"}
    changed = {p for p in after if p not in meta and (p not in before or after[p] != before.get(p))}
    planned = {
        line.strip() for line in plan.stdout.splitlines()
        if line.startswith("  ") and not line.strip().startswith(("-", "["))
    }
    # every actually-changed path appears in the dry-run plan output
    for p in changed:
        assert any(p in x for x in planned), f"{p} changed but not in plan"
