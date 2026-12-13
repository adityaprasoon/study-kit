import json


def init(run_cli):
    assert run_cli("init", "--harness", "copilot", "--non-interactive").returncode == 0


def test_add_subject_requires_workspace(run_cli, workspace):
    r = run_cli("add", "subject", "AAS", "--non-interactive")
    assert r.returncode == 2
    assert "init" in r.stderr
    assert not (workspace / "AAS").exists()


def test_add_subject_invalid_names_create_nothing(run_cli, workspace):
    init(run_cli)
    for bad in ("../evil", "a/b", ".", "..", ".hidden", ""):
        r = run_cli("add", "subject", bad, "--non-interactive")
        assert r.returncode == 2, f"name {bad!r} should fail"
    assert not (workspace / "evil").exists()
    state = json.loads((workspace / ".studykit/state.json").read_text(encoding="utf-8"))
    assert state["subjects"] == {}


def test_add_subject_file_collision(run_cli, workspace):
    init(run_cli)
    (workspace / "AAS").write_text("i am a file")
    r = run_cli("add", "subject", "AAS", "--non-interactive")
    assert r.returncode == 2
    assert (workspace / "AAS").read_text(encoding="utf-8") == "i am a file"


def test_add_subject_guidance(run_cli, workspace):
    init(run_cli)
    r = run_cli("add", "subject", "AAS", "--non-interactive")
    assert r.returncode == 0, r.stderr
    for token in ("T1-", "T2-", "R1-", "R2-", "syllabus"):
        assert token in r.stdout


def test_module_subject_defaulting(run_cli, workspace):
    init(run_cli)
    assert run_cli("add", "subject", "AAS", "--non-interactive").returncode == 0
    r = run_cli("add", "module", "1", "--non-interactive")
    assert r.returncode == 0, r.stderr  # single subject -> defaulted
    assert run_cli("add", "subject", "NLP", "--non-interactive").returncode == 0
    r = run_cli("add", "module", "1", "--non-interactive")
    assert r.returncode == 2  # two subjects -> --subject required
    assert "--subject" in r.stderr
    r = run_cli("add", "module", "1", "--subject", "NLP", "--non-interactive")
    assert r.returncode == 0, r.stderr


def test_chapter_alias(run_cli, workspace):
    init(run_cli)
    assert run_cli("add", "subject", "AAS", "--non-interactive").returncode == 0
    r = run_cli("add", "chapter", "2", "--title", "Agents", "--lectures", "3", "--non-interactive")
    assert r.returncode == 0, r.stderr
    assert (workspace / "AAS/Module 2 - Agents/Lecture 3").is_dir()


def test_module_number_validation(run_cli, workspace):
    init(run_cli)
    assert run_cli("add", "subject", "AAS", "--non-interactive").returncode == 0
    for bad in ("0", "-1", "abc"):
        r = run_cli("add", "module", bad, "--non-interactive")
        assert r.returncode == 2, f"number {bad!r} should fail"


def test_duplicate_lectures_skipped_not_duplicated(run_cli, workspace):
    init(run_cli)
    assert run_cli("add", "subject", "AAS", "--non-interactive").returncode == 0
    assert run_cli("add", "module", "1", "--lectures", "1,2,5", "--non-interactive").returncode == 0
    r = run_cli("add", "module", "1", "--lectures", "2,7", "--non-interactive")
    assert r.returncode == 0, r.stderr
    assert (workspace / "AAS/Module 1/Lecture 7").is_dir()
    lectures = sorted(p.name for p in (workspace / "AAS/Module 1").iterdir())
    assert lectures == ["Lecture 1", "Lecture 2", "Lecture 5", "Lecture 7"]


def test_module_unknown_subject(run_cli, workspace):
    init(run_cli)
    r = run_cli("add", "module", "1", "--subject", "NOPE", "--non-interactive")
    assert r.returncode == 2
    assert "NOPE" in r.stderr


def test_transcript_guidance(run_cli, workspace):
    init(run_cli)
    assert run_cli("add", "subject", "AAS", "--non-interactive").returncode == 0
    r = run_cli("add", "module", "1", "--lectures", "1", "--non-interactive")
    assert "transcript" in r.stdout.lower()
    assert "slides" in r.stdout.lower()


def test_add_subject_dry_run(run_cli, workspace):
    init(run_cli)
    r = run_cli("add", "subject", "AAS", "--dry-run", "--non-interactive")
    assert r.returncode == 0, r.stderr
    assert not (workspace / "AAS").exists()
    assert "AAS/Subject Material" in r.stdout
