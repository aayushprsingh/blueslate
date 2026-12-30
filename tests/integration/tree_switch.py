# SPDX-License-Identifier: LGPL-2.1-or-later
"""Switching the feature tree on or off keeps the same document in front."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403


def front():
    window = mw().findChild(QtWidgets.QMdiArea).activeSubWindow()
    return window.windowTitle() if window else None


def main():
    Gui.runCommand("Start_Start")
    wait(1000)
    doc = new_part()
    area = mw().findChild(QtWidgets.QMdiArea)
    check(len(area.subWindowList()) >= 2, "The Start page is not open")
    mine = wait_until(lambda: (t := front()) and t.startswith(doc.Label) and t, "the document to be in front")
    for start in ("our tree", "FreeCAD's tree"):
        if start == "our tree":
            click(feature_tree().viewport(), row_point(row_of("Fillet")))
        else:                                  # off, a click in FreeCAD's tree, and on again
            native = by_class("Gui::TreeWidget")
            click(native.viewport(), native.visualItemRect(native.topLevelItem(0)).center())
        wait(500)
        trigger("Blueslate_ToggleFeatureTree")
        wait(1000)
        check((front() or "").startswith(doc.Label), f"From {start}: {front()!r} is in front, not {mine!r}")

    click(feature_tree().viewport(), row_point(row_of("Fillet")))
    wait(500)
    apply_theme("FreeCAD Dark")
    wait(1000)
    check((front() or "").startswith(doc.Label), f"After a stock theme: {front()!r} is in front")


run(main)
