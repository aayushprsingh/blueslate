# SPDX-License-Identifier: LGPL-2.1-or-later
"""Get the FreeCAD files the build needs: the SVG icons and the stylesheets, at one pinned commit.

The clone is shallow, blobless and sparse, so only those files are downloaded.
"""
import argparse
import os
import pathlib
import subprocess
import sys

URL = "https://github.com/FreeCAD/FreeCAD"
# The commit the committed files were made from, on releases/FreeCAD-26-3. Tag 26.3 differs in one icon.
COMMIT = "c00b027e0e07224c0fbfa6a79664cf45b1424a6d"
PATTERNS = ("/src/Gui/**/*.svg", "/src/Mod/**/*.svg", "/src/Gui/Stylesheets/")
DEFAULT = pathlib.Path(__file__).resolve().parent.parent / ".cache" / "freecad"


def git(folder, *args, **options):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    return subprocess.run(["git", "-C", str(folder), *args], env=env, check=True, **options)


def head(folder):
    """The commit that is checked out, or "" if there is none."""
    if not (folder / ".git").is_dir():         # git would answer for the repository around it
        return ""
    try:
        done = git(folder, "rev-parse", "--verify", "-q", "HEAD", stdout=subprocess.PIPE, text=True)
    except subprocess.CalledProcessError:
        return ""
    return done.stdout.strip()


def fetch(folder=DEFAULT):
    folder = pathlib.Path(folder)
    if head(folder) == COMMIT:
        return folder
    print(f"Fetching FreeCAD {COMMIT[:12]} into {folder}", file=sys.stderr)
    folder.mkdir(parents=True, exist_ok=True)
    if not (folder / ".git").is_dir():
        git(folder, "init", "-q")
        git(folder, "remote", "add", "origin", URL)
    # before the checkout, or every file of FreeCAD would be downloaded
    git(folder, "sparse-checkout", "set", "--no-cone", *PATTERNS)
    git(folder, "fetch", "-q", "--depth", "1", "--filter=blob:none", "origin", COMMIT)
    git(folder, "checkout", "-q", "--detach", COMMIT)
    return folder


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", nargs="?", type=pathlib.Path, default=DEFAULT)
    try:
        print(fetch(parser.parse_args().folder))
    except (OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"Could not fetch FreeCAD: {error}")


if __name__ == "__main__":
    main()
