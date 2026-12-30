# SPDX-License-Identifier: LGPL-2.1-or-later
"""Blueslate's entries in the View menu always come in the same order."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403


ORDER = ["Ribbon", "Compact Mode", "Feature Tree", "Reorder by Dragging", "One Panel at a Time", "Fit Beside Panels",
         "Selection Toolbar", "Shortcut Box", "Zoom Settings…"]


def entries():
    menu = next(a.menu() for a in mw().menuBar().actions() if a.text() == "&View")
    menu.aboutToShow.emit()
    texts = [a.text().replace("&", "") for a in menu.actions()]
    return [t for t in texts if t in ORDER]


def main():
    for name in ("PartDesign", "Sketcher", "TechDraw", "PartDesign"):
        workbench(name + "Workbench")
        wait(500)
        check(entries() == ORDER, f"In {name}: {entries()}")


run(main)
