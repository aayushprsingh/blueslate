# SPDX-License-Identifier: LGPL-2.1-or-later
"""The rollback bar can be dropped in the empty space below the tree."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403


def drag_bar(body, end):
    """Drag the bar of a body to a point of the tree's viewport."""
    viewport = feature_tree().viewport()
    bar = next(r for r in rows() if r.data(0, KIND) == "bar" and r.data(0, NAME) == body)
    start = row_point(bar)
    QTest.mousePress(viewport, Qt.LeftButton, Qt.NoModifier, start)
    for step in range(1, 6):
        QTest.mouseMove(viewport, start + (end - start) * step / 5)
        wait(30)
    shot("drag")
    QTest.mouseRelease(viewport, Qt.LeftButton, Qt.NoModifier, end)
    wait(600)


def empty():
    """A point below the last row."""
    viewport = feature_tree().viewport()
    last = max(feature_tree().visualItemRect(r).bottom() for r in rows())
    check(last + 40 < viewport.height(), "There is no empty space below the tree")
    return QtCore.QPoint(viewport.width() // 2, last + 30)


def main():
    doc = new_part()
    body, pad, fillet = (doc.getObject(n) for n in ("Body", "Pad", "Fillet"))
    drag_bar("Body", row_point(row_of("Pad")))
    check(body.Tip == pad, "Dragging the bar up did not roll back")
    outside = QtCore.QPoint(feature_tree().viewport().width() + 200, empty().y())
    drag_bar("Body", outside)
    check(body.Tip == pad, "Dropping the bar outside the tree moved it")
    drag_bar("Body", empty())
    check(body.Tip == fillet, f"Dropped below the tree, the tip is {body.Tip.Label}")
    doc.undo()
    wait(600)
    check(body.Tip == pad, "One undo did not put the bar back")

    other = doc.addObject("PartDesign::Body", "Other")
    box = other.newObject("PartDesign::AdditiveBox", "Box")
    doc.recompute()
    wait(600)
    drag_bar("Body", row_point(row_of("Box")))
    check(body.Tip == pad and other.Tip == box, "Dropping the bar on another body changed something")
    drag_bar("Body", empty())
    check(body.Tip == fillet and other.Tip == box, "With two bodies, the bar did not go to the end of its own")


run(main)
