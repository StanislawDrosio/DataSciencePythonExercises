"""Uruchamia testy na szablonach labs/ i wymaga NotImplementedError w każdym.

Szablon bez implementacji ma oblać test. Test, który na szablonie przechodzi
albo pada z innego powodu, oznacza rozjechaną treść labu albo zepsuty test.
"""
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    env = os.environ.copy()
    env.pop("SUBMISSION_DIR", None)
    env["MPLBACKEND"] = "Agg"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTEST_ADDOPTS"] = ""
    junit = Path(tempfile.mkdtemp(prefix="selftest-junit-")) / "results.xml"
    proc = subprocess.run(
        [
            sys.executable, "-m", "pytest", "tests",
            "--tb=line", "-p", "no:cacheprovider", f"--junitxml={junit}",
        ],
        cwd=ROOT, env=env, capture_output=True, text=True,
        encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL,
    )
    if not junit.is_file():
        sys.stdout.write(proc.stdout or "")
        sys.stderr.write(proc.stderr or "")
        print("Nie udało się zebrać testów szablonów (brak raportu junit).", file=sys.stderr)
        return 1
    try:
        tree = ET.parse(junit)
    except ET.ParseError as exc:
        print(f"Uszkodzony raport junit: {exc}", file=sys.stderr)
        return 1

    bad = []
    total = 0
    for case in tree.iter("testcase"):
        total += 1
        name = f"{case.get('classname', '')}::{case.get('name', '')}"
        failure = case.find("failure")
        error = case.find("error")
        skipped = case.find("skipped")
        node = error if error is not None else failure
        if node is None:
            why = "pominięty" if skipped is not None else "przeszedł na szablonie"
            bad.append(f"{name}: {why}")
            continue
        blob = " ".join(filter(None, (node.get("type"), node.get("message"), node.text)))
        if "NotImplementedError" not in blob:
            kind = node.get("type") or "błąd"
            bad.append(f"{name}: oczekiwano NotImplementedError, jest {kind}")
    if total == 0:
        print("Nie zebrano żadnego testu szablonu.", file=sys.stderr)
        return 1
    if bad:
        print(f"Szablony: {len(bad)}/{total} testów nie kończy się oczekiwanym NotImplementedError.", file=sys.stderr)
        for line in bad[:40]:
            print(f"- {line}", file=sys.stderr)
        if len(bad) > 40:
            print(f"- … i {len(bad) - 40} kolejnych", file=sys.stderr)
        return 1
    print(f"Szablony: {total} testów, każdy kończy się NotImplementedError.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
