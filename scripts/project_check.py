"""Checklista struktury projektu końcowego. Kod prowadzącego — nie z lab12 studenta.

Kryteria są te same co w `labs/lab12/exercises.py`:
  has_readme        – README.md o długości >= 300 znaków,
  has_notebook      – co najmniej jeden plik *.ipynb w katalogu projektu,
  has_requirements  – requirements.txt albo environment.yml,
  has_data_policy   – żaden plik nie jest większy niż 5 MB,
  has_results       – katalog figures/ z co najmniej dwoma plikami .png.
"""
from pathlib import Path

MAX_FILE_BYTES = 5 * 1024 * 1024

LABELS = {
    "has_readme": "README.md (min. 300 znaków)",
    "has_notebook": "plik .ipynb",
    "has_requirements": "requirements.txt lub environment.yml",
    "has_data_policy": "brak plików większych niż 5 MB",
    "has_results": "figures/ z min. 2 plikami PNG",
}


def check_project(project_dir):
    p = Path(project_dir)
    readme = p / "README.md"
    try:
        readme_text = readme.read_text(encoding="utf-8", errors="replace") if readme.is_file() else ""
    except OSError:
        readme_text = ""
    has_readme = readme.is_file() and not readme.is_symlink() and len(readme_text) >= 300
    has_notebook = any(
        item.is_file() and not item.is_symlink() and item.suffix.lower() == ".ipynb"
        for item in p.glob("*")
    ) if p.is_dir() else False
    has_requirements = any(
        (p / name).is_file() and not (p / name).is_symlink()
        for name in ("requirements.txt", "environment.yml")
    )
    has_data_policy = True
    if p.is_dir():
        for item in p.rglob("*"):
            if item.is_symlink():
                continue
            try:
                if item.is_file() and item.stat().st_size > MAX_FILE_BYTES:
                    has_data_policy = False
                    break
            except OSError:
                has_data_policy = False
                break
    figures = p / "figures"
    pngs = []
    if figures.is_dir() and not figures.is_symlink():
        pngs = [item for item in figures.glob("*.png") if item.is_file() and not item.is_symlink()]
    has_results = len(pngs) >= 2
    return {
        "has_readme": has_readme,
        "has_notebook": has_notebook,
        "has_requirements": has_requirements,
        "has_data_policy": has_data_policy,
        "has_results": has_results,
    }
