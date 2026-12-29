# SPDX-License-Identifier: LGPL-2.1-or-later
"""What the static tests share."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
SKIP = {".git", ".cache", "output", "__pycache__"}
THEMES = ("Blueslate Dark", "Blueslate Light")


def files(*suffixes):
    """Every project file with one of these suffixes."""
    return sorted(p for p in ROOT.rglob("*")
                  if p.suffix in suffixes and p.is_file() and not SKIP & set(p.relative_to(ROOT).parts))


def name(path):
    return path.relative_to(ROOT).as_posix()


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")
