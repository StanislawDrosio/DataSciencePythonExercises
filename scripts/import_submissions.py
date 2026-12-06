"""Bezpiecznie kopiuje submissions/ z PR do drzewa z gałęzi bazowej.

Kopiowane są wyłącznie zwykłe pliki. Linki symboliczne i pliki powyżej limitu
5 MB nie są kopiowane — trafiają do raportu JSON, który czyta grade.py.
"""
import argparse
import json
import os
import shutil
import sys
from pathlib import Path

from project_check import MAX_FILE_BYTES


def import_tree(src, dst, replace=False):
    src = Path(src)
    dst = Path(dst)
    rejected = []
    copied = 0
    if replace and dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True, exist_ok=True)
    if not src.exists():
        return {"rejected": [], "copied": 0, "source_missing": True}
    if src.resolve() == dst.resolve():
        raise SystemExit("Źródło i cel importu submissions/ nie mogą być tym samym katalogiem.")

    dst_root = dst.resolve()
    for dirpath, dirnames, filenames in os.walk(src, followlinks=False):
        kept = []
        for name in dirnames:
            path = Path(dirpath) / name
            rel = path.relative_to(src).as_posix()
            if path.is_symlink():
                rejected.append({"rel": rel, "reason": "symlink", "bytes": 0})
                continue
            kept.append(name)
        dirnames[:] = kept
        for name in filenames:
            path = Path(dirpath) / name
            rel = path.relative_to(src).as_posix()
            if path.is_symlink():
                rejected.append({"rel": rel, "reason": "symlink", "bytes": 0})
                continue
            if not path.is_file():
                rejected.append({"rel": rel, "reason": "special", "bytes": 0})
                continue
            try:
                size = path.stat().st_size
            except OSError:
                rejected.append({"rel": rel, "reason": "unreadable", "bytes": 0})
                continue
            if size > MAX_FILE_BYTES:
                rejected.append({"rel": rel, "reason": "too_large", "bytes": size})
                continue
            target = dst.joinpath(*Path(rel).parts)
            try:
                target.resolve().relative_to(dst_root)
            except ValueError:
                rejected.append({"rel": rel, "reason": "escape", "bytes": size})
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, target)
            copied += 1
    return {"rejected": rejected, "copied": copied, "source_missing": False}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Kopiuje submissions/ bez linków i bez plików > 5 MB.")
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("report")
    ap.add_argument("--replace", action="store_true")
    args = ap.parse_args(argv)
    report = import_tree(args.src, args.dst, replace=args.replace)
    Path(args.report).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
