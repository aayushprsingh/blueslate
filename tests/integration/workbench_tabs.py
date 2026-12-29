# SPDX-License-Identifier: LGPL-2.1-or-later
"""The workbench tabs are never cut off at 1400 px, whichever workbench FreeCAD starts in."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403
from checks import check_tabs, shown_groups, tab_bar  # noqa: E402

VISITS = ("PartDesignWorkbench", "AssemblyWorkbench", "TechDrawWorkbench", "SketcherWorkbench", "CAMWorkbench")


def main():
    start = OPTIONS["workbench"]
    check(Gui.activeWorkbench().name() == start, f"Started in {Gui.activeWorkbench().name()}")
    check_tabs("at start in " + start)
    for name in VISITS:
        workbench(name)
        check(tab_bar().tabData(tab_bar().currentIndex()) == name, f"The tab of {name} is not current")
        check_tabs(name)

    resize_window(900, 900)                    # arrows are fine here, the ribbon only has to keep working
    check(mw().width() <= 900, f"The window is {mw().width()} px wide")
    workbench("PartDesignWorkbench")
    check(shown_groups() and tab_bar().isVisible(), "The ribbon stopped working at 900 px")


run(main)
