# SPDX-License-Identifier: LGPL-2.1-or-later
"""Hide, Suppress and Appearance in the tree's menu apply to every selected row."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403


def select(*names):
    """Click the first row and Ctrl+click the others."""
    Gui.Selection.clearSelection()
    wait(300)
    for i, name in enumerate(names):
        QTest.mouseClick(feature_tree().viewport(), Qt.LeftButton, Qt.ControlModifier if i else Qt.NoModifier,
                         row_point(row_of(name)))
        wait(150)
    chosen = {r.data(0, NAME) for r in feature_tree().selectedItems()}
    check(chosen == set(names), f"Selected {chosen}, not {names}")


def menu(name, entry):
    feature_tree().customContextMenuRequested.emit(row_point(row_of(name)))
    popup = wait_until(lambda: QtWidgets.QApplication.activePopupWidget(), "the context menu")
    found = next((a for a in popup.actions() if a.text() == entry), None)
    check(found, f"No {entry!r} for {name}: {[a.text() for a in popup.actions()]}")
    found.trigger()
    popup.close()
    wait(500)


def main():
    doc = new_part()
    sketch, pad, pocket, fillet = (doc.getObject(n) for n in ("Sketch", "Pad", "Pocket", "Fillet"))
    row_of("Pad").setExpanded(True)
    features = pad, pocket, fillet

    select("Pad", "Pocket", "Fillet")
    menu("Fillet", "Hide")                     # the fillet is shown and the others are hidden already
    check(not any(o.Visibility for o in features), "Hide left a selected feature visible")
    select("Pad", "Sketch")
    menu("Sketch", "Show")
    check(pad.Visibility and sketch.Visibility, "Show left a selected row hidden")
    menu("Pad", "Hide")
    check(not pad.Visibility and not sketch.Visibility, "Hide left a selected row visible")

    fillet.Visibility = True
    wait(300)
    select("Pad", "Sketch")
    menu("Fillet", "Hide")                     # not part of the selection
    check(not fillet.Visibility, "Hide did not work on a row outside the selection")

    select("Pocket", "Fillet", "Sketch")       # a sketch can't be suppressed
    menu("Fillet", "Suppress")
    check(pocket.Suppressed and fillet.Suppressed and not pad.Suppressed, "Not every selected feature is suppressed")
    doc.undo()
    wait(500)
    check(not pocket.Suppressed and not fillet.Suppressed, "One undo did not bring all features back")
    pocket.Suppressed = True
    doc.recompute()
    wait(500)
    select("Pocket", "Fillet")
    menu("Fillet", "Suppress")                 # one was suppressed already
    check(pocket.Suppressed and fillet.Suppressed, "Suppress switched a suppressed feature on again")
    menu("Fillet", "Unsuppress")
    check(not pocket.Suppressed and not fillet.Suppressed, "Unsuppress missed a selected feature")

    select("Pad", "Fillet")
    menu("Fillet", "Appearance")
    used = {o.Name for o in Gui.Selection.getSelection()}
    check(used == {"Pad", "Fillet"}, f"Appearance is for {used}")
    for w in QtWidgets.QApplication.topLevelWidgets():
        if isinstance(w, QtWidgets.QDialog) and w.isVisible():
            w.close()
    Gui.Control.closeDialog()
    wait(500)


run(main)
