import json


def init(run_cli):
    assert run_cli("init", "--harness", "copilot", "--non-interactive").returncode == 0


def test_golden_subject_module_tree(run_cli, workspace):
    init(run_cli)
    assert run_cli("add", "subject", "AAS", "--non-interactive").returncode == 0
    assert run_cli("add", "module", "1", "--title", "Introduction", "--lectures", "1,2,5", "--non-interactive").returncode == 0
    assert run_cli("add", "chapter", "2", "--lectures", "3", "--non-interactive").returncode == 0
    expected_dirs = [
        "AAS/Subject Material/Reference Question Papers",
        "AAS/attachments",
        "AAS/Module 1 - Introduction/Lecture 1",
        "AAS/Module 1 - Introduction/Lecture 2",
        "AAS/Module 1 - Introduction/Lecture 5",
        "AAS/Module 2/Lecture 3",
    ]
    for d in expected_dirs:
        assert (workspace / d).is_dir(), d
    # mandatory folders exist and are empty of user-facing files (only .gitkeep markers allowed)
    for d in ("AAS/Subject Material/Reference Question Papers", "AAS/attachments"):
        files = [p.name for p in (workspace / d).iterdir()]
        assert files in ([], [".gitkeep"])
    state = json.loads((workspace / ".studykit/state.json").read_text(encoding="utf-8"))
    aas = state["subjects"]["AAS"]
    assert aas["structure"] == "module"
    assert aas["modules"]["1"]["title"] == "Introduction"
    assert aas["modules"]["1"]["lectures"] == [1, 2, 5]
    assert aas["modules"]["2"]["lectures"] == [3]


def test_rerun_x10_byte_identical(run_cli, workspace):
    init(run_cli)
    cmds = [
        ("add", "subject", "AAS", "--non-interactive"),
        ("add", "module", "1", "--title", "Introduction", "--lectures", "1,2,5", "--non-interactive"),
        ("add", "chapter", "2", "--lectures", "3", "--non-interactive"),
    ]
    for c in cmds:
        assert run_cli(*c).returncode == 0

    def snapshot():
        return {
            p.relative_to(workspace).as_posix(): (p.read_bytes() if p.is_file() else None)
            for p in workspace.rglob("*")
        }

    first = snapshot()
    for _ in range(10):
        for c in cmds:
            r = run_cli(*c)
            assert r.returncode == 0, r.stderr
    assert snapshot() == first


def test_no_notes_files_created(run_cli, workspace):
    init(run_cli)
    assert run_cli("add", "subject", "AAS", "--non-interactive").returncode == 0
    assert run_cli("add", "module", "1", "--title", "Intro", "--lectures", "1", "--non-interactive").returncode == 0
    assert not list(workspace.rglob("*.questionnaire.md"))
    assert not list(workspace.rglob("Module *.md"))


def test_add_repairs_missing_mandatory_folders(run_cli, workspace):
    init(run_cli)
    assert run_cli("add", "subject", "AAS", "--non-interactive").returncode == 0
    import shutil
    shutil.rmtree(workspace / "AAS/attachments")
    r = run_cli("add", "subject", "AAS", "--non-interactive")
    assert r.returncode == 0
    assert (workspace / "AAS/attachments").is_dir()


def test_subject_name_with_spaces(run_cli, workspace):
    init(run_cli)
    r = run_cli("add", "subject", "Deep Learning", "--non-interactive")
    assert r.returncode == 0, r.stderr
    assert (workspace / "Deep Learning/Subject Material").is_dir()
