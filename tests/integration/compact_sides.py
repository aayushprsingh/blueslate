# SPDX-License-Identifier: LGPL-2.1-or-later
"""With panels floating at both sides, compact mode narrows both, and each gets its own width back."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403
from checks import choose_compact, is_compact, panel, saved_width  # noqa: E402

SIDES = ("OverlayLeft", "OverlayRight")
OWN = [OPTIONS["width"]] * 2


def widths():
    return [saved_width(s) for s in SIDES]


def check_edges(when):
    """The panels are as wide as FreeCAD thinks, and each is at its own edge of the view."""
    left, right = (panel(s) for s in SIDES)
    check([left.width(), right.width()] == widths(), f"{when}: {left.width()}, {right.width()}, saved as {widths()}")
    area = mw().findChild(QtWidgets.QMdiArea).geometry()
    gaps = left.geometry().left() - area.left(), area.right() - right.geometry().right()
    check(all(0 <= g <= 2 for g in gaps), f"{when}: {gaps} px from the edges")


def main():
    doc = new_part()
    trigger("Blueslate_CollapsePanels")        # this is about the width of open panels
    check(all(panel(s) and panel(s).count() for s in SIDES), "There are no panels at both sides")
    check(widths() == OWN, f"The panels start at {widths()}")
    for tool, side in ((False, "OverlayLeft"), (False, "OverlayRight"), (True, "OverlayRight")):
        # FreeCAD sends mouse events through a see-through panel when the pointer is over it
        QtGui.QCursor.setPos(panel(side).mapToGlobal(QtCore.QPoint(100, 450)))
        wait(200)
        if tool:                               # shows the Tasks panel, which is hidden or see-through otherwise
            Gui.ActiveDocument.setEdit(doc.getObject("Pad"))
            wait_until(lambda: Gui.Control.activeDialog(), "the pad's Tasks panel")
            wait(1500)
            check_edges("wide, with a tool")
        for width in (1090, 760):
            resize_window(width, 900)
            wait(500)
            limit = max(210, int(port().width() * 0.45 / 2))
            check(is_compact() and widths() == [limit] * 2, f"At {width} px, tool {tool}: {widths()}, not {limit}")
            if tool:
                check_edges(f"at {width} px")
                shot(f"tool-{width}")
        resize_window()
        wait(500)
        check(widths() == OWN, f"Wide again, tool {tool}: {widths()}")
    check_edges("wide again")
    Gui.ActiveDocument.resetEdit()
    Gui.Control.closeDialog()
    wait(1000)
    choose_compact("Always")
    limit = int(port().width() * 0.45 / 2)
    check(widths() == [limit] * 2, f"Always, in a wide window: {widths()}, not {limit}")
    choose_compact("Never")
    check(widths() == OWN, f"Never: {widths()}")


run(main)
