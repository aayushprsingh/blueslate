# SPDX-License-Identifier: LGPL-2.1-or-later
"""With panels at both sides, the widest side collapses first, and each has its own button."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403
from checks import dock_settings, fold_buttons, panels_now, tree_height  # noqa: E402

FLOATING = OPTIONS["layout"].startswith("floating")


def right_height():
    return dock("Property view").visibleRegion().boundingRect().height()


def check_sides(when, left, right):
    """A busy computer can be late to move a panel, so give it time to get there."""
    clock = QtCore.QElapsedTimer()
    clock.start()
    while clock.elapsed() < 5000 and ((tree_height() > 200, right_height() > 200) != (left, right)
                                      or len(fold_buttons()) != (not left) + (not right)):
        wait(50)
    check((tree_height() > 200, right_height() > 200) == (left, right),
          f"{when}: {tree_height()} and {right_height()} px, not {left} and {right}")
    check(len(fold_buttons()) == (not left) + (not right), f"{when}: {len(fold_buttons())} buttons")


def widths(left, right):
    if not FLOATING:
        mw().resizeDocks([dock("Tree view"), dock("Property view")], [left, right], Qt.Horizontal)
        wait(400)


def check_drawing(doc):
    """The button of the other side works while a line is being drawn."""
    resize_window(760, 900)
    Gui.ActiveDocument.setEdit(doc.getObject("Sketch"))
    wait_until(lambda: Gui.Control.activeDialog(), "the sketch")
    wait(1200)
    sketch = doc.getObject("Sketch")
    before = sketch.GeometryCount
    trigger("Sketcher_CreateLine")
    start = QtCore.QPoint(port().width() - 260, port().height() - 160)
    click(port(), start)
    check(len(fold_buttons()) == 1, f"{len(fold_buttons())} buttons beside the sketch")
    for _ in range(2):
        click(fold_buttons()[-1])
        wait(300)
    for step in (40, 80):
        QtGui.QCursor.setPos(port().mapToGlobal(start + QtCore.QPoint(-step, step)))
        QTest.mouseMove(port(), start + QtCore.QPoint(-step, step))
        wait(80)
    click(port(), start + QtCore.QPoint(-80, 80))
    wait(300)
    check(sketch.GeometryCount == before + 1, f"{sketch.GeometryCount - before} lines were drawn, not 1")
    Gui.ActiveDocument.resetEdit()
    Gui.Control.closeDialog()
    wait(1200)
    check_sides("after the sketch", False, False)


def main():
    if not FLOATING:
        arrange_docked()
        mw().addDockWidget(Qt.RightDockWidgetArea, dock("Property view"))
        dock("Property view").show()
        wait(500)
        trigger("Blueslate_OnePanel")          # Properties are no tab at another side
        trigger("Blueslate_OnePanel")
        dock("Property view").show()
    doc = new_part()
    widths(300, 300)
    check_sides("at the start", True, True)
    before = panels_now(), dock_settings()
    resize_window(1000, 900)
    check_sides("equal widths at 1000 px", False, True)
    resize_window(760, 900)
    check_sides("at 760 px", False, False)
    shot("both")
    left, right = fold_buttons()
    area = mw().findChild(QtWidgets.QMdiArea)
    check(left.x() - area.x() < 20 and area.geometry().right() - right.geometry().right() < 20, "Buttons out of place")
    check(right.y() >= left.y() + 132, "The button at the right covers the navigation cube")
    click(right)
    wait(400)
    check_sides_open = right_height() > 200 and tree_height() == 0
    check(check_sides_open, "The button at the right opened the wrong side")
    shot("right-open")
    click(right)
    wait(400)
    check_sides("closed again", False, False)
    resize_window(1000, 900)
    check_sides("back at 1000 px", False, True)
    resize_window()
    check_sides("wide again", True, True)
    check((panels_now(), dock_settings()) == before, f"Wide again: {before} became {panels_now(), dock_settings()}")
    if not FLOATING:
        widths(220, 330)
        resize_window(1000, 900)
        check_sides("the right one is wider", True, False)
        resize_window()
    check_drawing(doc)


run(main)
