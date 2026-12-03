"""Autograder PR-ów.

W CI uruchamiany jest grader i testy z commita bazowego (workflow
`pull_request_target`). Z PR pochodzi wyłącznie katalog submissions/.

Lokalnie:
  python scripts/grade.py --author jan-kowalski --files submissions/jan-kowalski/lab01/exercises.py
  python scripts/grade.py --author jan-kowalski --base origin/main --head-ref lab01-jan-kowalski

Część A (test_a_*) musi przejść, inaczej check jest czerwony. Część B (test_b_*)
to ostrzeżenie. Punkty: laboratoria 01–11 = 60, projekt = 40, próg 50% w każdej
składowej na koniec semestru. Część B oraz laby 13–14 to punkty dodatkowe.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from project_check import LABELS, MAX_FILE_BYTES, check_project

LAB_COMPONENT = 60.0
PROJECT_COMPONENT = 40.0
N_CORE_LABS = 11
CORE_LAB_POINTS = LAB_COMPONENT / N_CORE_LABS
BONUS_PART_POINTS = 2.0
CORE_LABS = {f"lab{n:02d}" for n in range(1, 12)}
BONUS_LABS = {"lab13", "lab14"}
TOKEN_ENV = (
    "GITHUB_TOKEN",
    "GH_TOKEN",
    "GITHUB_PAT",
    "ACTIONS_RUNTIME_TOKEN",
    "ACTIONS_ID_TOKEN_REQUEST_TOKEN",
    "ACTIONS_ID_TOKEN_REQUEST_URL",
)
BINARY_EXT = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf", ".parquet", ".feather",
    ".pkl", ".pickle", ".zip", ".gz", ".tgz", ".bz2", ".xz", ".7z",
    ".woff", ".woff2", ".ttf", ".otf", ".ico", ".mp4", ".mov", ".avi",
    ".sqlite", ".db", ".npy", ".npz", ".xlsx", ".xls",
}
SECRET_PATTERNS = (
    ("klucz prywatny", re.compile(r"-----BEGIN (?:[A-Z0-9]+ )?PRIVATE KEY-----")),
    ("klucz AWS", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("token GitHub", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36}\b")),
    ("token GitHub (fine-grained)", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{22,}\b")),
    ("token Slack", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}")),
    ("klucz Google API", re.compile(r"\bAIza[0-9A-Za-z\-_]{35}\b")),
    ("klucz Stripe", re.compile(r"\b(?:sk|rk)_live_[0-9a-zA-Z]{16,}\b")),
    ("klucz OpenAI", re.compile(r"\bsk-[A-Za-z0-9]{20,}\b")),
    (
        "przypisany klucz lub token",
        re.compile(
            r"(?i)\b(?:api[_-]?key|api[_-]?secret|secret[_-]?key|access[_-]?token|auth[_-]?token)\b"
            r"\s*[:=]\s*['\"][A-Za-z0-9_\-+/=]{20,}['\"]"
        ),
    ),
)


class GradeResult:
    def __init__(self, exit_code, markdown, problems, warnings, rows, logs):
        self.exit_code = exit_code
        self.markdown = markdown
        self.problems = problems
        self.warnings = warnings
        self.rows = rows
        self.logs = logs


def repo_root():
    override = os.environ.get("AG_ROOT")
    if override:
        return Path(override).resolve()
    return Path(__file__).resolve().parents[1]


def fmt_pts(value):
    return f"{value:.2f}".replace(".", ",") + " pkt"


def size_message(display, n):
    return (
        f"Plik przekracza limit 5 MB (5 × 1024 × 1024 = {MAX_FILE_BYTES} B): "
        f"{display} ma {n} B."
    )


def sanitize_cell(text):
    return str(text).replace("|", "/").replace("\n", " ").replace("\r", " ")


def normalize_rel(path):
    raw = path.replace("\\", "/").strip()
    if not raw or raw.startswith("/") or re.match(r"^[A-Za-z]:", raw):
        return None
    parts = []
    for part in raw.split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            return None
        parts.append(part)
    return "/".join(parts) if parts else None


def is_dotenv(name):
    folded = name.lower()
    return folded == ".env" or folded.startswith(".env.")


def secret_kinds(path):
    if path.suffix.lower() in BINARY_EXT:
        return []
    try:
        data = path.read_bytes()
    except OSError:
        return ["nieczytelny"]
    if b"\0" in data[:8192]:
        return []
    text = data.decode("utf-8", errors="replace")
    found = []
    for kind, pattern in SECRET_PATTERNS:
        if pattern.search(text) and kind not in found:
            found.append(kind)
    return found


def file_issues(path, display):
    issues = []
    try:
        if path.is_symlink():
            return [f"Niedozwolony link symboliczny w oddaniu: {display}"]
        if not path.is_file():
            return issues
        size = path.stat().st_size
    except OSError:
        return [f"Nie można odczytać pliku: {display}"]
    if size > MAX_FILE_BYTES:
        issues.append(size_message(display, size))
        return issues
    if is_dotenv(path.name):
        issues.append(f"Niedozwolony plik .env (sekrety nie mogą trafić do repozytorium): {display}")
    for kind in secret_kinds(path):
        if kind == "nieczytelny":
            issues.append(f"Nie można odczytać pliku: {display}")
        else:
            issues.append(
                f"Wykryto możliwy sekret ({kind}) w pliku {display}. "
                "Usuń klucz lub token z repozytorium i zrotuj go, jeśli był prawdziwy."
            )
    return issues


def rejection_message(display, item):
    reason = item.get("reason")
    if reason == "too_large":
        return size_message(display, int(item.get("bytes") or 0))
    if reason == "symlink":
        return f"Niedozwolony link symboliczny w oddaniu: {display}"
    if reason == "unreadable":
        return f"Nie można odczytać pliku: {display}"
    if reason == "escape":
        return f"Niedozwolona ścieżka pliku: {display}"
    return f"Niedozwolony typ pliku w oddaniu: {display}"


def load_report(path):
    if not path:
        return {}
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    found = {}
    for item in data.get("rejected", []):
        rel = normalize_rel(f"submissions/{item.get('rel', '')}")
        if rel:
            found[rel] = item
    return found


def classify(files, author):
    """Zwraca (problems, labs, project, inside) dla znormalizowanych ścieżek."""
    problems = []
    labs = []
    project = False
    inside = []
    seen = set()
    author_cf = author.casefold()
    for raw in files:
        norm = normalize_rel(raw)
        if norm is None:
            problems.append(f"Niedozwolona ścieżka pliku: {raw}")
            continue
        if norm in seen:
            continue
        seen.add(norm)
        match = re.match(r"submissions/([^/]+)(?:/(.*))?$", norm, re.I)
        if not match or match.group(1).casefold() != author_cf:
            problems.append(f"Plik poza submissions/{author}/: {norm}")
            continue
        inside.append(norm)
        rest = match.group(2) or ""
        lab = re.match(r"(lab\d\d)(?:/|$)", rest, re.I)
        if lab:
            name = lab.group(1).lower()
            if name not in labs:
                labs.append(name)
        if re.match(r"project(?:/|$)", rest, re.I):
            project = True
    labs.sort()
    return problems, labs, project, inside


def locate_dir(parent, name):
    if not parent.is_dir():
        return None
    exact = parent / name
    if exact.is_dir() and not exact.is_symlink():
        return exact
    folded = name.casefold()
    for child in parent.iterdir():
        if child.is_dir() and not child.is_symlink() and child.name.casefold() == folded:
            return child
    return None


def locate_submission(root, author, files):
    base = root / "submissions"
    hints = []
    author_cf = author.casefold()
    for raw in files:
        norm = normalize_rel(raw)
        if not norm:
            continue
        match = re.match(r"submissions/([^/]+)/", norm, re.I)
        if match and match.group(1).casefold() == author_cf:
            hints.append(match.group(1))
    if not base.is_dir():
        return None
    children = [c for c in base.iterdir() if c.is_dir() and not c.is_symlink()]
    by_name = {c.name: c for c in children}
    for hint in hints:
        if hint in by_name:
            return by_name[hint]
    for child in children:
        if child.name.casefold() == author_cf:
            return child
    return None


def branch_warning(head_ref, author):
    if not head_ref:
        return None
    if re.fullmatch(rf"lab\d\d-{re.escape(author)}", head_ref, re.I):
        return None
    return (
        f"Nazwa gałęzi „{head_ref}” nie pasuje do wzorca labNN-<login> "
        f"(oczekiwane np. lab01-{author}). To tylko ostrzeżenie — nie blokuje oceny."
    )


def changed_files(root, base):
    out = subprocess.run(
        ["git", "diff", "--name-only", f"{base}...HEAD"],
        cwd=root, capture_output=True, text=True, check=True,
    ).stdout
    return [line for line in out.splitlines() if line.strip()]


def parse_junit(path):
    """Zwraca {'a': (passed, total, failed_names), 'b': ...} albo None."""
    if path is None or not Path(path).is_file():
        return None
    try:
        tree = ET.parse(path)
    except ET.ParseError:
        return None
    parts = {"a": [0, 0, []], "b": [0, 0, []]}
    for case in tree.iter("testcase"):
        name = case.get("name") or ""
        if name.startswith("test_a_"):
            bucket = parts["a"]
        elif name.startswith("test_b_"):
            bucket = parts["b"]
        else:
            continue
        bucket[1] += 1
        bad = (
            case.find("failure") is not None
            or case.find("error") is not None
            or case.find("skipped") is not None
        )
        if bad:
            bucket[2].append(name)
        else:
            bucket[0] += 1
    return {key: tuple(value) for key, value in parts.items()}


def weight_for(lab, part, has_lab12, has_project):
    if lab in CORE_LABS and part == "a":
        return CORE_LAB_POINTS, "laboratoria"
    if lab in CORE_LABS and part == "b":
        return BONUS_PART_POINTS, "dodatkowe"
    if lab in BONUS_LABS:
        return BONUS_PART_POINTS, "dodatkowe"
    if (lab == "lab12" and part == "a") or lab == "project":
        both = has_lab12 and has_project
        return (PROJECT_COMPONENT / 2 if both else PROJECT_COMPONENT), "projekt"
    return 0.0, "dodatkowe"


def apply_points(rows):
    has_lab12 = any(r["lab"] == "lab12" and r["part"] == "a" for r in rows)
    has_project = any(r["lab"] == "project" for r in rows)
    for row in rows:
        maximum, bucket = weight_for(row["lab"], row["part"], has_lab12, has_project)
        total = row["total"]
        frac = (row["passed"] / total) if total else 0.0
        row["max_points"] = maximum
        row["points"] = frac * maximum
        row["bucket"] = bucket
    return has_lab12 and has_project


def run_pytest(root, lab, submission_dir):
    junit_dir = Path(tempfile.mkdtemp(prefix="ag-junit-"))
    junit = junit_dir / "results.xml"
    env = os.environ.copy()
    env["SUBMISSION_DIR"] = str(submission_dir)
    env["MPLBACKEND"] = "Agg"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTEST_ADDOPTS"] = ""
    env.pop("PYTHONPATH", None)
    for key in TOKEN_ENV:
        env[key] = ""
    proc = subprocess.run(
        [
            sys.executable, "-m", "pytest", f"tests/test_{lab}.py",
            "-q", "--tb=short", "-p", "no:cacheprovider", f"--junitxml={junit}",
        ],
        cwd=root, env=env, capture_output=True, text=True,
        encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL,
    )
    return proc, junit


def log_tail(lab, tail):
    safe = (tail or "")[-3000:].replace("```", "'''")
    return f"### {lab}\n```\n{safe}\n```"


def detail_counts(passed, total, failed_names):
    text = f"{passed}/{total} testów"
    if failed_names:
        shown = ", ".join(failed_names[:3])
        if len(failed_names) > 3:
            shown += ", …"
        text += f"; błędy: {shown}"
    return text


def rows_for_lab(root, lab, submission_dir, logs):
    test_file = root / "tests" / f"test_{lab}.py"
    if not test_file.is_file():
        return [{
            "lab": lab, "part": "a", "label": lab,
            "status": "❌ błędy", "detail": "brak testów dla tego labu",
            "passed": 0, "total": 0, "level": "fail",
        }]
    proc, junit = run_pytest(root, lab, submission_dir)
    parsed = parse_junit(junit)
    tail = (proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")
    no_cases = parsed is None or (parsed["a"][1] == 0 and parsed["b"][1] == 0)
    if no_cases:
        logs.append(log_tail(lab, tail))
        return [{
            "lab": lab, "part": "a", "label": f"{lab} – część A (wymagana)",
            "status": "❌ błędy",
            "detail": "testy zakończyły się bez raportu wyników",
            "passed": 0, "total": 0, "level": "fail",
        }]
    rows = []
    labels = {"a": "część A (wymagana)", "b": "część B (rozszerzenie)"}
    any_failed = False
    for part in ("a", "b"):
        passed, total, failed_names = parsed[part]
        if total == 0:
            continue
        # Kod wyjścia pytest dotyczy całego pliku. Część B może je ustawić na 1,
        # gdy część A przeszła — liczy się raport junit.
        ok = passed == total
        if part == "a":
            status = "✅ zaliczona" if ok else "❌ błędy"
            level = "pass" if ok else "fail"
        else:
            status = "✅ zaliczona" if ok else "⚠️ niezaliczona (nieobowiązkowa)"
            level = "pass" if ok else "warn"
        if not ok:
            any_failed = True
        rows.append({
            "lab": lab, "part": part, "label": f"{lab} – {labels[part]}",
            "status": status, "detail": detail_counts(passed, total, failed_names),
            "passed": passed, "total": total, "level": level,
        })
    if any_failed:
        logs.append(log_tail(lab, tail))
    if not rows:
        rows.append({
            "lab": lab, "part": "a", "label": lab,
            "status": "❌ błędy", "detail": "brak testów części A",
            "passed": 0, "total": 0, "level": "fail",
        })
    return rows


def project_result_row(project_dir):
    try:
        result = check_project(project_dir)
    except Exception as exc:  # noqa: BLE001 — komunikat dla studenta, nie surowy traceback
        return {
            "lab": "project", "part": "a", "label": "project – struktura",
            "status": "❌ błąd", "detail": sanitize_cell(repr(exc)[:120]),
            "passed": 0, "total": 5, "level": "fail",
        }
    missing = [key for key, ok in result.items() if not ok]
    passed = sum(1 for ok in result.values() if ok)
    if missing:
        detail = "brakuje: " + ", ".join(LABELS.get(key, key) for key in missing)
        status, level = "❌ braki", "fail"
    else:
        detail, status, level = "komplet", "✅ struktura OK", "pass"
    return {
        "lab": "project", "part": "a", "label": "project – struktura",
        "status": status, "detail": detail, "passed": passed, "total": 5, "level": level,
    }


def render(rows, problems, warnings, note, split):
    lines = [
        "### Wynik autogradingu",
        "",
        "| Element | Status | Szczegóły | Punkty |",
        "|---|---|---|---|",
    ]
    if rows:
        for row in rows:
            points = fmt_pts(row["points"]) + f" ({row['bucket']})"
            lines.append(
                f"| {sanitize_cell(row['label'])} | {sanitize_cell(row['status'])} | "
                f"{sanitize_cell(row['detail'])} | {points} |"
            )
    else:
        lines.append("| — | — | brak ocenianych elementów | — |")
    buckets = {"laboratoria": [0.0, 0.0], "projekt": [0.0, 0.0], "dodatkowe": [0.0, 0.0]}
    for row in rows:
        buckets[row["bucket"]][0] += row["points"]
        buckets[row["bucket"]][1] += row["max_points"]
    lines += [
        "",
        "### Punkty z tego PR",
        "",
        "| Składowa | Zdobyte | Maks. w tym PR | Próg przedmiotu |",
        "|---|---|---|---|",
    ]
    labels = {
        "laboratoria": ("Laboratoria 01–11 (60%)", "30 / 60 pkt (50%)"),
        "projekt": ("Projekt – lab 12 (40%)", "20 / 40 pkt (50%)"),
        "dodatkowe": ("Punkty dodatkowe (część B, laby 13–14)", "nie wliczają się do progu"),
    }
    for key, (title, threshold) in labels.items():
        earned, maximum = buckets[key]
        if maximum <= 0:
            got, cap = "brak w tym PR", "—"
        else:
            got, cap = fmt_pts(earned), fmt_pts(maximum)
        lines.append(f"| {title} | {got} | {cap} | {threshold} |")
    lines += [
        "",
        "Część A musi być zaliczona w całości, inaczej check jest czerwony. "
        "Część B to ostrzeżenie i daje tylko punkty dodatkowe.",
        "Próg 50% liczy się na koniec semestru z sumy laboratoriów 01–11 oraz osobno z projektu, nie z jednego PR.",
        "Jedno laboratorium 01–11 ma wagę 60/11 pkt za część A. "
        "Sam lab 12 albo sam folder `project/` ma wagę 40 pkt; gdy w PR są oba, każde ma 20 pkt.",
    ]
    if split:
        lines.append(
            "W tym PR są i testy lab12, i folder `project/`, więc 40 pkt projektu jest podzielone po połowie."
        )
    if note:
        lines += ["", note]
    if problems:
        lines += ["", "### Problemy"] + [f"- ❌ {item}" for item in problems]
    if warnings:
        lines += ["", "### Ostrzeżenia"] + [f"- ⚠️ {item}" for item in warnings]
    lines += [
        "",
        "_Autograder sprawdza poprawność funkcji testami z gałęzi prowadzącego. "
        "Jakość kodu i odpowiedzi oceniane są na review._",
    ]
    return "\n".join(lines)


def grade(files, author, root, head_ref="", import_report=None):
    root = Path(root)
    problems, labs, project_changed, inside = classify(files, author)
    if not files:
        problems.append("PR nie zmienia żadnych plików.")
    rejected = load_report(import_report) if import_report else {}
    for rel in inside:
        item = rejected.get(rel)
        if item:
            problems.append(rejection_message(rel, item))
            if is_dotenv(Path(rel).name):
                problems.append(
                    f"Niedozwolony plik .env (sekrety nie mogą trafić do repozytorium): {rel}"
                )
            continue
        path = root.joinpath(*rel.split("/"))
        try:
            path.lstat()
        except FileNotFoundError:
            if is_dotenv(Path(rel).name):
                problems.append(
                    f"Niedozwolony plik .env (sekrety nie mogą trafić do repozytorium): {rel}"
                )
            continue
        problems.extend(file_issues(path, rel))

    warnings = []
    warning = branch_warning(head_ref, author)
    if warning:
        warnings.append(warning)

    if files and not problems and not labs and not project_changed:
        problems.append(
            "PR nie zawiera zmian w folderze labNN/ ani project/ "
            "(np. zmieniono tylko notatki). Nie ma czego ocenić."
        )

    note = None
    rows = []
    logs = []
    if problems and (labs or project_changed):
        note = "Testy nie zostały uruchomione, bo oddanie narusza zasady (ścieżka, rozmiar lub sekrety)."
    elif not problems and (labs or project_changed):
        submission = locate_submission(root, author, inside)
        if submission is None:
            submission = root / "submissions" / author
        for lab in labs:
            rows.extend(rows_for_lab(root, lab, submission, logs))
        if project_changed:
            project_dir = locate_dir(submission, "project") if submission else None
            if project_dir is None:
                rows.append({
                    "lab": "project", "part": "a", "label": "project – struktura",
                    "status": "❌ braki",
                    "detail": f"nie znaleziono katalogu project/ w submissions/{author}/",
                    "passed": 0, "total": 5, "level": "fail",
                })
            else:
                rows.append(project_result_row(project_dir))

    split = apply_points(rows) if rows else False
    for row in rows:
        if row["level"] == "warn":
            warnings.append(f"{row['label']}: {row['detail']} — nie blokuje zaliczenia PR.")
    markdown = render(rows, problems, warnings, note, split)
    failed = bool(problems) or any(row["level"] == "fail" for row in rows)
    return GradeResult(1 if failed else 0, markdown, problems, warnings, rows, logs)


def read_file_list(path):
    text = Path(path).read_text(encoding="utf-8")
    return [line.strip() for line in text.splitlines() if line.strip()]


def annotate(level, message):
    if not os.environ.get("GITHUB_ACTIONS"):
        return
    safe = message.replace("%", "%25").replace("\r", "").replace("\n", "%0A")
    print(f"::{level}::{safe}")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--author", required=True)
    ap.add_argument("--files", nargs="*")
    ap.add_argument("--files-from")
    ap.add_argument("--head-ref", default="")
    ap.add_argument("--import-report")
    args = ap.parse_args(argv)
    if args.files is not None and args.files_from:
        ap.error("Podaj albo --files, albo --files-from.")
    root = repo_root()
    if args.files is not None:
        files = args.files
    elif args.files_from:
        files = read_file_list(args.files_from)
    else:
        files = changed_files(root, args.base)
    result = grade(
        files, args.author, root,
        head_ref=args.head_ref, import_report=args.import_report,
    )
    for chunk in result.logs:
        print(chunk)
        print()
    print(result.markdown)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        Path(summary).write_text(result.markdown + "\n", encoding="utf-8")
    for item in result.problems:
        annotate("error", item)
    for item in result.warnings:
        annotate("warning", item)
    return result.exit_code


if __name__ == "__main__":
    sys.exit(main())
