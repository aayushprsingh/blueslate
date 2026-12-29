# SPDX-License-Identifier: LGPL-2.1-or-later
"""The shortcut box shows the commands of what is open, runs each one once, and can be switched off."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403
from checks import Runs, box, box_commands, open_box, press  # noqa: E402

SETTINGS = param("Mod/Blueslate")
PART = ["New Sketch", "Pad", "Pocket", "Hole", "Fillet", "Chamfer", "Linear Pattern", "Mirror", "Measure",
        "Align to Selection"]
SKETCH = ["Polyline", "Circle From Center", "Rectangle", "Arc From Center", "Dimension", "Trim Edge",
          "External Projection", "Toggle Construction Geometry", "Tangent/Collinear Constraint", "Leave Sketch"]
ASSEMBLY = ["Insert Component", "Fixed Joint", "Revolute Joint", "Slider Joint", "Distance Joint",
            "Toggle Grounded", "Solve Assembly", "Measure"]


def middle():
    QtGui.QCursor.setPos(port().mapToGlobal(port().rect().center()))
    port().parentWidget().setFocus()
    wait(200)


def check_set(wanted, where):
    middle()
    open_box()
    shot(where)
    check(box_commands() == wanted, f"{where}: {box_commands()}")
    press(Qt.Key_Escape)
    check(box() is None, f"{where}: Escape did not close the box")


def button(index):
    return box().findChildren(QtWidgets.QToolButton, "ShortcutButton")[index]


def check_runs(doc):
    """By click, by digit and with the arrows and Enter: each runs one command, once."""
    def by_click():
        click(button(8))

    def by_digit():
        press(Qt.Key_9)

    def by_arrows():
        for key in (Qt.Key_Down, Qt.Key_Right, Qt.Key_Right, Qt.Key_Right):
            press(key)
        press(Qt.Key_Return)
    for way in (by_click, by_digit, by_arrows):
        middle()
        runs = Runs("Std_Measure")
        open_box()
        way()
        wait(800)
        check(runs.count == 1, f"{way.__name__}: the command ran {runs.count} times")
        check(box() is None, f"{way.__name__}: the box stayed open")
        runs.stop()
        Gui.Control.closeDialog()
        wait(500)


def check_not_loaded():
    """The part set works before Part Design was ever opened."""
    workbench("TechDrawWorkbench")
    check(not (Gui.Command.get("PartDesign_NewSketch") and Gui.Command.get("PartDesign_NewSketch").getAction()),
          "Part Design is loaded already, so this checks nothing")
    doc = new_document("Early")
    doc.addObject("PartDesign::Body", "Body")
    doc.recompute()
    check_set(PART, "techdraw")
    ran = []
    original, Gui.runCommand = Gui.runCommand, lambda name, *_: ran.append(name)
    try:
        middle()
        open_box()
        press(Qt.Key_2)
        wait(300)
    finally:
        Gui.runCommand = original
    check(ran == ["PartDesign_Pad"], f"2 ran {ran}")
    App.closeDocument(doc.Name)


def check_settings():
    SETTINGS.SetString("ShortcutsPart", "Std_New, No_SuchCommand,Std_Measure")
    check_set(["New Document", "Measure"], "own-set")
    SETTINGS.RemString("ShortcutsPart")
    SETTINGS.SetString("ShortcutKey", "Ctrl+Shift+Y")
    ribbon().findChild(QtWidgets.QLineEdit, "RibbonSearch").setFocus()   # editing a setting moves the focus
    middle()
    press(Qt.Key_S, Qt.ShiftModifier)
    check(box() is None, "The old key still opens the box")
    press(Qt.Key_Y, Qt.ControlModifier | Qt.ShiftModifier)
    check(box() is not None, "The new key does not open the box")
    press(Qt.Key_Y, Qt.ControlModifier | Qt.ShiftModifier)
    check(box() is None, "The new key does not close the box")
    SETTINGS.RemString("ShortcutKey")
    ribbon().findChild(QtWidgets.QLineEdit, "RibbonSearch").setFocus()
    middle()


def check_switch():
    middle()
    open_box()
    trigger("Blueslate_ToggleShortcutBox")
    check(box() is None, "Switching off left the box open")
    middle()
    press(Qt.Key_S, Qt.ShiftModifier)
    check(box() is None, "The box opens while it is switched off")
    trigger("Blueslate_ToggleShortcutBox")
    check_set(PART, "on-again")


def main():
    check_not_loaded()
    workbench("PartDesignWorkbench")
    doc = new_part()
    check_set(PART, "part")
    check_runs(doc)
    workbench("AssemblyWorkbench")
    check_set(ASSEMBLY, "assembly")
    workbench("PartDesignWorkbench")
    Gui.ActiveDocument.setEdit(doc.getObject("Sketch"))
    wait(1500)
    check_set(SKETCH, "sketch")
    middle()
    open_box()
    press(Qt.Key_0)                            # Leave Sketch
    wait(1000)
    check(Gui.ActiveDocument.getInEdit() is None, "0 did not leave the sketch")
    workbench("PartDesignWorkbench")
    check_settings()
    check_switch()

    middle()
    open_box()
    App.closeDocument(doc.Name)                # with the box open
    wait(500)
    press(Qt.Key_Escape)
    check(box() is None, "The box stayed after its document closed")
    apply_theme("FreeCAD Light")
    press(Qt.Key_S, Qt.ShiftModifier)
    check(box() is None, "The box opens under a stock theme")


run(main)
