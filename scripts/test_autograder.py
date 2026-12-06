"""Testy reguł autogradera. Nie oceniają rozwiązań studentów."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import ci_requirements  # noqa: E402
import grade  # noqa: E402
import import_submissions  # noqa: E402
import project_check  # noqa: E402

MAX = project_check.MAX_FILE_BYTES


def _make_project(path, readme_len=400, notebook=True, req=True, figs=2, big=False):
    path.mkdir(parents=True, exist_ok=True)
    (path / "README.md").write_text("x" * readme_len, encoding="utf-8")
    if notebook:
        (path / "analysis.ipynb").write_text("{}", encoding="utf-8")
    if req:
        (path / "requirements.txt").write_text("pandas\n", encoding="utf-8")
    (path / "figures").mkdir()
    for i in range(figs):
        (path / "figures" / f"f{i}.png").write_bytes(b"\x89PNG")
    if big:
        (path / "big.bin").write_bytes(b"0" * (MAX + 1))
    return path


def test_project_check_accepts_complete(tmp_path):
    result = project_check.check_project(_make_project(tmp_path / "project"))
    assert all(result.values())


def test_project_check_each_failure(tmp_path):
    cases = {
        "has_readme": dict(readme_len=10),
        "has_notebook": dict(notebook=False),
        "has_requirements": dict(req=False),
        "has_results": dict(figs=1),
        "has_data_policy": dict(big=True),
    }
    for key, kwargs in cases.items():
        result = project_check.check_project(_make_project(tmp_path / key, **kwargs))
        assert result[key] is False
        assert sum(not value for value in result.values()) == 1


def test_classify_login_and_project_are_case_insensitive():
    problems, labs, project, inside = grade.classify(
        ["submissions/Anna/Lab01/exercises.py", "submissions/anna/Project/README.md"],
        "anna",
    )
    assert problems == []
    assert labs == ["lab01"]
    assert project is True
    assert len(inside) == 2


def test_project_prefix_does_not_match_similar_names():
    _, labs, project, _ = grade.classify(
        ["submissions/anna/project_backup/README.md", "submissions/anna/notes.md"],
        "anna",
    )
    assert project is False
    assert labs == []


def test_path_escape_is_rejected():
    problems, _, _, inside = grade.classify(
        ["submissions/anna/../../tests/test_lab01.py"],
        "anna",
    )
    assert inside == []
    assert any("Niedozwolona ścieżka" in item for item in problems)


def test_outside_submissions_is_rejected():
    problems, _, _, inside = grade.classify(
        ["tests/test_lab01.py", "scripts/grade.py"],
        "anna",
    )
    assert inside == []
    assert len(problems) == 2


def test_size_limit_boundary(tmp_path):
    exact = tmp_path / "exact.bin"
    exact.write_bytes(b"0" * MAX)
    over = tmp_path / "over.bin"
    over.write_bytes(b"0" * (MAX + 1))
    assert grade.file_issues(exact, "submissions/anna/exact.bin") == []
    issues = grade.file_issues(over, "submissions/anna/over.bin")
    assert len(issues) == 1
    assert "5 MB" in issues[0]


def test_secrets_and_dotenv(tmp_path):
    dotenv = tmp_path / ".env"
    dotenv.write_text("TOKEN=1\n", encoding="utf-8")
    assert any(".env" in item for item in grade.file_issues(dotenv, "submissions/anna/.env"))

    token = tmp_path / "notes.py"
    token.write_text("x = 'ghp_" + ("a" * 36) + "'\n", encoding="utf-8")
    assert any("sekret" in item for item in grade.file_issues(token, "submissions/anna/notes.py"))

    key = tmp_path / "aws.txt"
    key.write_text("AKIA" + "A" * 16, encoding="utf-8")
    assert any("AWS" in item for item in grade.file_issues(key, "submissions/anna/aws.txt"))

    benign = tmp_path / "ok.py"
    benign.write_text('api_key = "short"\ntoken = "hello"\n', encoding="utf-8")
    assert grade.file_issues(benign, "submissions/anna/ok.py") == []

    binary = tmp_path / "fig.png"
    binary.write_bytes(b"\x89PNG\x00" + b"AKIA" + b"A" * 16)
    assert grade.file_issues(binary, "submissions/anna/fig.png") == []


def test_branch_name_is_warning_only():
    assert grade.branch_warning("", "anna") is None
    assert grade.branch_warning("lab01-anna", "Anna") is None
    assert grade.branch_warning("lab01-Anna", "anna") is None
    text = grade.branch_warning("feature-anna", "anna")
    assert text and "ostrzeżenie" in text
    assert "lab01-anna" in text


def test_notes_only_fails(tmp_path):
    root = tmp_path / "repo"
    folder = root / "submissions" / "anna"
    folder.mkdir(parents=True)
    (folder / "notes.md").write_text("notatki", encoding="utf-8")
    result = grade.grade(["submissions/anna/notes.md"], "anna", root)
    assert result.exit_code == 1
    assert any("labNN" in item for item in result.problems)


def test_empty_pr_fails(tmp_path):
    result = grade.grade([], "anna", tmp_path)
    assert result.exit_code == 1
    assert any("nie zmienia żadnych plików" in item for item in result.problems)


def test_oversized_file_fails_in_polish(tmp_path):
    root = tmp_path / "repo"
    lab = root / "submissions" / "anna" / "lab01"
    lab.mkdir(parents=True)
    (lab / "big.bin").write_bytes(b"0" * (MAX + 1))
    result = grade.grade(["submissions/anna/lab01/big.bin"], "anna", root)
    assert result.exit_code == 1
    assert any("5 MB" in item for item in result.problems)
    assert "nie zostały uruchomione" in result.markdown


def test_import_report_rejects_large_file_and_symlink(tmp_path):
    src = tmp_path / "src"
    big = src / "anna" / "lab01"
    big.mkdir(parents=True)
    (big / "big.bin").write_bytes(b"0" * (MAX + 1))
    (big / "exercises.py").write_text("x = 1\n", encoding="utf-8")
    (big / "link.py").symlink_to(big / "exercises.py")
    dst = tmp_path / "dst"
    report = import_submissions.import_tree(src, dst, replace=True)
    reasons = {item["reason"] for item in report["rejected"]}
    assert "too_large" in reasons
    assert "symlink" in reasons
    assert (dst / "anna" / "lab01" / "exercises.py").is_file()
    assert not (dst / "anna" / "lab01" / "big.bin").exists()
    assert not (dst / "anna" / "lab01" / "link.py").exists()

    report_path = tmp_path / "report.json"
    report_path.write_text(json.dumps(report), encoding="utf-8")
    root = tmp_path / "repo"
    root.mkdir()
    result = grade.grade(
        ["submissions/anna/lab01/big.bin", "submissions/anna/lab01/link.py", "submissions/anna/lab01/exercises.py"],
        "anna", root, import_report=report_path,
    )
    assert result.exit_code == 1
    assert any("5 MB" in item for item in result.problems)
    assert any("symboliczny" in item for item in result.problems)


def _write_tests(root, lab, source):
    folder = root / "tests"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"test_{lab}.py").write_text(source, encoding="utf-8")
    sub = root / "submissions" / "anna" / lab
    sub.mkdir(parents=True, exist_ok=True)
    (sub / "exercises.py").write_text("# oddanie\n", encoding="utf-8")


def test_part_a_failure_fails_and_part_b_is_warning(tmp_path):
    root = tmp_path / "repo"
    _write_tests(
        root, "lab01",
        "def test_a_ok():\n    assert True\n\n"
        "def test_a_bad():\n    assert False\n\n"
        "def test_b_bad():\n    assert False\n",
    )
    result = grade.grade(["submissions/anna/lab01/exercises.py"], "anna", root, head_ref="wip")
    assert result.exit_code == 1
    part_a = next(row for row in result.rows if row["part"] == "a")
    part_b = next(row for row in result.rows if row["part"] == "b")
    assert part_a["level"] == "fail"
    assert part_b["level"] == "warn"
    assert abs(part_a["points"] - grade.CORE_LAB_POINTS / 2) < 1e-9
    assert part_b["points"] == 0
    assert any("ostrzeżenie" in item for item in result.warnings)
    assert "30 / 60" in result.markdown
    assert "20 / 40" in result.markdown


def test_part_b_alone_does_not_fail(tmp_path):
    root = tmp_path / "repo"
    _write_tests(
        root, "lab03",
        "def test_a_ok():\n    assert True\n\n"
        "def test_b_bad():\n    assert False\n",
    )
    result = grade.grade(
        ["submissions/anna/lab03/exercises.py"], "anna", root, head_ref="lab03-anna",
    )
    assert result.exit_code == 0
    assert result.problems == []
    part_a = next(row for row in result.rows if row["part"] == "a")
    assert part_a["level"] == "pass"
    assert abs(part_a["points"] - grade.CORE_LAB_POINTS) < 1e-9
    assert not any("labNN-<login>" in item for item in result.warnings)


def test_project_path_case_and_branch_warning(tmp_path):
    root = tmp_path / "repo"
    _make_project(root / "submissions" / "anna" / "Project")
    result = grade.grade(
        ["submissions/Anna/Project/README.md"],
        "Anna", root, head_ref="projekt-Anna",
    )
    assert result.exit_code == 0
    row = result.rows[0]
    assert row["level"] == "pass"
    assert abs(row["points"] - grade.PROJECT_COMPONENT) < 1e-9
    assert any("labNN-<login>" in item for item in result.warnings)


def test_lab12_and_project_split_forty_points(tmp_path):
    root = tmp_path / "repo"
    _write_tests(root, "lab12", "def test_a_one():\n    assert True\n\ndef test_a_two():\n    assert True\n")
    _make_project(root / "submissions" / "anna" / "project")
    result = grade.grade(
        ["submissions/anna/lab12/exercises.py", "submissions/anna/project/README.md"],
        "anna", root,
    )
    assert result.exit_code == 0
    projekt = [row for row in result.rows if row["bucket"] == "projekt"]
    assert len(projekt) == 2
    assert abs(sum(row["points"] for row in projekt) - 40) < 1e-9
    assert all(abs(row["max_points"] - 20) < 1e-9 for row in projekt)


def test_template_lab01_fails_part_a(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    (root / "tests").symlink_to(ROOT / "tests")
    (root / "data").symlink_to(ROOT / "data")
    lab = root / "submissions" / "anna" / "lab01"
    lab.mkdir(parents=True)
    (lab / "exercises.py").write_text(
        (ROOT / "labs" / "lab01" / "exercises.py").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    result = grade.grade(["submissions/anna/lab01/exercises.py"], "anna", root)
    assert result.exit_code == 1
    part_a = next(row for row in result.rows if row["part"] == "a")
    assert part_a["level"] == "fail"
    assert "NotImplementedError" in "\n".join(result.logs) or "TODO" in "\n".join(result.logs)


def test_pr_modifying_tests_cannot_pass_and_does_not_run_them(tmp_path):
    root = tmp_path / "repo"
    tests = root / "tests"
    tests.mkdir(parents=True)
    marker = root / "SPOOF_RAN"
    (tests / "test_lab01.py").write_text(
        "def test_a_spoof():\n"
        f"    open({str(marker)!r}, 'w').write('x')\n",
        encoding="utf-8",
    )
    lab = root / "submissions" / "anna" / "lab01"
    lab.mkdir(parents=True)
    (lab / "exercises.py").write_text("x = 1\n", encoding="utf-8")
    result = grade.grade(
        ["tests/test_lab01.py", "scripts/grade.py", "submissions/anna/lab01/exercises.py"],
        "anna", root,
    )
    assert result.exit_code == 1
    assert not marker.exists()
    assert any("tests/test_lab01.py" in item for item in result.problems)
    assert any("scripts/grade.py" in item for item in result.problems)


def test_bonus_labs_part_a_still_fails_the_check(tmp_path):
    root = tmp_path / "repo"
    _write_tests(root, "lab13", "def test_a_bad():\n    assert False\n\ndef test_b_ok():\n    assert True\n")
    result = grade.grade(["submissions/anna/lab13/exercises.py"], "anna", root)
    assert result.exit_code == 1
    part_a = next(row for row in result.rows if row["part"] == "a")
    assert part_a["bucket"] == "dodatkowe"
    assert part_a["level"] == "fail"


def test_ci_requirements_drop_jupyterlab():
    text = (ROOT / "requirements.txt").read_text(encoding="utf-8")
    kept = "\n".join(ci_requirements.filtered_lines(text))
    assert "jupyterlab" not in kept.lower()
    assert "pytest" in kept
    assert "pandas" in kept
    assert "duckdb" in kept


def test_workflow_grades_from_base_without_write_token():
    text = (ROOT / ".github" / "workflows" / "autograde.yml").read_text(encoding="utf-8")
    assert "pull_request_target:" in text
    assert "pull_request:" not in text.replace("pull_request_target:", "")
    assert "contents: read" in text
    assert "contents: write" not in text
    assert "secrets." not in text
    assert text.count("persist-credentials: false") >= 2
    assert "sparse-checkout: submissions" in text
    assert 'ref: ${{ github.event.pull_request.base.sha }}' in text
    assert 'base.sha }}...FETCH_HEAD' in text
    assert "--depth=1" not in text
    assert 'GITHUB_TOKEN: ""' in text
    assert "rm -rf .git" in text
    assert "ci_requirements.py" in text
    assert "jupyterlab" not in text
