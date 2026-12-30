# SPDX-License-Identifier: LGPL-2.1-or-later
"""Space in the feature tree hides or shows the selected rows, not the body around them."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403
from checks import press  # noqa: E402


def space(*names):
    """Click the rows, press Space, and check that they are still selected."""
    for i, name in enumerate(names):
        QTest.mouseClick(feature_tree().viewport(), Qt.LeftButton, Qt.ControlModifier if i else Qt.NoModifier,
                         row_point(row_of(name)))
        wait(150)
    press(Qt.Key_Space)
    wait(500)
    chosen = {r.data(0, NAME) for r in feature_tree().selectedItems()}
    check(chosen == set(names), f"Space changed the selection from {names} to {chosen}")


def main():
    doc = new_part()
    body, sketch, pad, pocket, fillet = (doc.getObject(n) for n in ("Body", "Sketch", "Pad", "Pocket", "Fillet"))
    row_of("Pad").setExpanded(True)
    check(fillet.Visibility and not pocket.Visibility, "The part does not start with only its last feature shown")

    space("Fillet")
    check(body.Visibility, "Space hid the whole body")
    check(not fillet.Visibility, "Space did not hide the feature")
    space("Fillet")
    check(body.Visibility and fillet.Visibility, "A second Space did not show the feature")

    space("Pocket")                            # a body shows one of its features at a time
    check(body.Visibility and pocket.Visibility and not fillet.Visibility, "Space did not show the pocket instead")
    space("Pocket", "Fillet")
    check(fillet.Visibility and not pocket.Visibility, "Space did not swap the two features")

    shown = sketch.Visibility
    space("Pad", "Sketch")
    check(pad.Visibility and sketch.Visibility != shown, "Space missed one of the selected rows")

    field = feature_tree().window().findChild(QtWidgets.QLineEdit, "RibbonSearch")
    before = [o.Visibility for o in (body, pad, pocket, fillet)]
    field.setFocus()
    press(Qt.Key_Space)
    check([o.Visibility for o in (body, pad, pocket, fillet)] == before, "Space in a text field hid something")
    press(Qt.Key_Escape)
    field.clear()


run(main)
