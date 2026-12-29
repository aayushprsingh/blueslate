# SPDX-License-Identifier: LGPL-2.1-or-later
"""Run Blueslate's tests.

python3 tests/run.py static    checks that need no FreeCAD
"""
import argparse
import pathlib
import sys
import unittest

sys.dont_write_bytecode = True

TESTS = pathlib.Path(__file__).resolve().parent


def static():
    suite = unittest.defaultTestLoader.discover(str(TESTS / "static"), top_level_dir=str(TESTS / "static"))
    return unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("group", choices=("static",))
    parser.parse_args()
    sys.exit(0 if static() else 1)


if __name__ == "__main__":
    main()
