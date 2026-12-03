"""Wypisuje requirements.txt bez JupyterLab (CI go nie uruchamia)."""
import re
import sys
from pathlib import Path

SKIP = re.compile(r"^(jupyterlab|jupyter|notebook)([=<>!~\[]|$)", re.I)


def filtered_lines(text):
    kept = []
    for line in text.splitlines():
        if SKIP.match(line.strip()):
            continue
        kept.append(line)
    return kept


def main():
    root = Path(__file__).resolve().parents[1]
    text = (root / "requirements.txt").read_text(encoding="utf-8")
    sys.stdout.write("\n".join(filtered_lines(text)) + "\n")


if __name__ == "__main__":
    main()
