# SPDX-License-Identifier: LGPL-2.1-or-later
"""The shortcut box stays out of the way: of typing, of FreeCAD's shortcuts, of a drawing and of the window's edge."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403
from checks import Runs, box, open_box, press  # noqa: E402


def viewer():
    return port().parentWidget()


def focus_view():
    mw().activateWindow()
    viewer().setFocus()
    wait(200)


def check_typing(doc):
    field = ribbon().findChild(QtWidgets.QLineEdit, "RibbonSearch")
    field.setFocus()
    press(Qt.Key_S, Qt.ShiftModifier)
    check(field.text() == "S" and box() is None, f"The search field has {field.text()!r}")
    press(Qt.Key_Escape)                       # the list of commands
    field.clear()

    console = dock("Python console")
    shown = console.isVisible()
    console.show()
    wait(500)
    editor = console.findChild(QtWidgets.QPlainTextEdit)
    editor.setFocus()
    press(Qt.Key_S, Qt.ShiftModifier)
    check(editor.toPlainText().endswith("S") and box() is None, "The Python console did not get the letter")
    press(Qt.Key_Backspace)
    console.setVisible(shown)

    Gui.ActiveDocument.setEdit(doc.getObject("Pad"))
    wait_until(lambda: Gui.Control.activeDialog(), "the pad's Tasks panel")
    wait(800)
    spin = next(w for w in mw().findChildren(QtWidgets.QAbstractSpinBox) if w.objectName() == "lengthEdit")
    spin.setFocus()
    press(Qt.Key_S, Qt.ShiftModifier)
    check(box() is None, "The box opens while typing a length")
    Gui.ActiveDocument.resetEdit()
    Gui.Control.closeDialog()
    wait(500)

    sheet = doc.addObject("Spreadsheet::Sheet", "Sheet")
    sheet.ViewObject.doubleClicked()
    wait(1000)
    cells = next(w for w in by_class("SpreadsheetGui::SheetView").findChildren(QtWidgets.QGraphicsView))
    cells.setFocus()
    click(cells.viewport(), QtCore.QPoint(150, 60))
    press(Qt.Key_S, Qt.ShiftModifier)
    check(box() is None, "The box opens in a spreadsheet")
    press(Qt.Key_Return)
    doc.recompute()
    used = [sheet.getContents(c) for c in sheet.getUsedCells()]
    check([u.strip("'") for u in used] == ["S"], f"The cell did not get the letter: {used}")
    mw().findChild(QtWidgets.QMdiArea).activeSubWindow().close()
    wait(500)


def check_focus():
    """Focus goes back to where it was, in the view and in the tree."""
    for name, widget in (("view", viewer()), ("tree", feature_tree())):
        widget.setFocus()
        wait(200)
        before = QtWidgets.QApplication.focusWidget()
        for how, close in (("Escape", lambda: press(Qt.Key_Escape)),
                           ("the same key", lambda: press(Qt.Key_S, Qt.ShiftModifier))):
            for _ in range(3):
                open_box()
                close()
                check(box() is None, f"{how} did not close the box")
                check(QtWidgets.QApplication.focusWidget() is before, f"{how} moved the focus away from the {name}")


def check_places(size):
    """In each corner, and beside panels, the box is all in the window and not under the pointer."""
    w, h = mw().width(), mw().height()
    for x, y in ((2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3), (w // 2, h // 2)):
        focus_view()
        at = mw().mapToGlobal(QtCore.QPoint(x, y))
        QtGui.QCursor.setPos(at)
        wait(150)
        frame = open_box()
        rect = QtCore.QRect(frame.mapToGlobal(QtCore.QPoint(0, 0)), frame.size())
        window = QtCore.QRect(mw().mapToGlobal(QtCore.QPoint(0, 0)), mw().size())
        shot(f"{size}-{x}-{y}")
        check(window.contains(rect), f"{size}, pointer at {x}, {y}: the box is at {rect}")
        check(not rect.contains(at), f"{size}, pointer at {x}, {y}: the box is under it")
        press(Qt.Key_Escape)


def check_outside(doc):
    """A click beside the box closes it and does nothing else."""
    QtGui.QCursor.setPos(port().mapToGlobal(port().rect().center()))
    focus_view()
    Gui.Selection.addSelection(doc.getObject("Pad"))
    open_box()
    layer = mw().findChild(QtWidgets.QWidget, "ShortcutLayer")
    click(layer, layer.mapFromGlobal(port().mapToGlobal(QtCore.QPoint(port().width() - 30, 300))))
    check(box() is None, "A click outside did not close the box")
    check(len(Gui.Selection.getSelection()) == 1, "The click also reached the 3D view")
    Gui.Selection.clearSelection()


def check_freecad_keys(doc):
    """S alone, and sequences that start with it, are still FreeCAD's."""
    focus_view()
    for name in ("Pad", "Pocket"):             # Selection Back needs a history
        Gui.Selection.clearSelection()
        Gui.Selection.addSelection(doc.getObject(name))
        Gui.Selection.pushSelStack()
    wait_until(lambda: action("Std_SelBack").isEnabled(), "Selection Back to be possible")
    back = Runs("Std_SelBack")
    press(Qt.Key_S)
    press(Qt.Key_B)
    check(back.count == 1 and box() is None, f"S, B ran {back.count} times")
    Gui.Selection.clearSelection()


def view_click(x, y):
    """A real click in the 3D view, with the pointer there."""
    window = mw().windowHandle()
    at = window.mapFromGlobal(port().mapToGlobal(QtCore.QPoint(x, y)))
    QtGui.QCursor.setPos(window.mapToGlobal(at))
    QTest.mouseMove(window, at)
    wait(150)
    QTest.mouseClick(window, Qt.LeftButton, Qt.NoModifier, at)
    wait(300)


def check_drawing(doc):
    """Opening and closing the box leaves a line that is being drawn alone."""
    sketch = doc.getObject("Sketch001")
    Gui.ActiveDocument.setEdit(sketch)
    wait(1500)
    wait_still()                               # FreeCAD turns the camera to face the sketch
    focus_view()
    symmetric = Runs("Sketcher_ConstrainSymmetric")
    press(Qt.Key_S)
    check(symmetric.count == 1 and box() is None, f"S ran the symmetric constraint {symmetric.count} times")
    press(Qt.Key_Escape)
    x, y = port().width() // 2, port().height() // 2

    def draw(name, before_first=None, before_second=None):
        """Draw a line, with something in between, and check that it is there."""
        count = sketch.GeometryCount
        Gui.runCommand("Sketcher_CreateLine")
        wait(500)
        if before_first:
            before_first()
        view_click(x + 150, y - 120)
        if before_second:
            before_second()
        view_click(x + 220, y - 60)
        check(sketch.GeometryCount == count + 1, f"{name}: the line was lost")
        press(Qt.Key_Escape)
        wait(300)

    def with_box(*keys):
        focus_view()
        open_box()
        press(*keys, times=3)                  # held a little too long

    def in_length_field():
        check(isinstance(QtWidgets.QApplication.focusWidget(), QtWidgets.QAbstractSpinBox), "No length field")
        press(Qt.Key_S, Qt.ShiftModifier)
        check(box() is None, "The box opens while typing the length of a line")
        press(Qt.Key_Backspace)
    draw("Without the box")
    for name, keys in (("Escape", (Qt.Key_Escape,)), ("The same key", (Qt.Key_S, Qt.ShiftModifier))):
        draw(name + " before the first point", before_first=lambda k=keys: with_box(*k))
        draw(name + " after the first point", before_second=lambda k=keys: with_box(*k))
    draw("Typing", before_second=in_length_field)
    Gui.ActiveDocument.resetEdit()
    wait(1000)


def check_draft():
    """Shift+S is Draft's Snap Lock in Draft and BIM, and opens the box again elsewhere."""
    for name in ("DraftWorkbench", "BIMWorkbench"):
        workbench(name)
        focus_view()
        lock = Runs("Draft_Snap_Lock")
        press(Qt.Key_S, Qt.ShiftModifier)
        check(box() is None, f"The box opens in {name}")
        check(lock.count == 1, f"{name}: Snap Lock ran {lock.count} times")
        press(Qt.Key_S, Qt.ShiftModifier)
        lock.stop()
    workbench("PartDesignWorkbench")
    focus_view()
    for _ in range(3):                         # Qt takes turns when two shortcuts want the same key
        open_box()
        press(Qt.Key_Escape)


def main():
    doc = new_part()
    arrange_docked()
    focus_view()
    check_focus()
    check_places("wide")
    resize_window(760, 900)
    check_places("narrow")
    resize_window()
    check_outside(doc)
    check_drawing(doc)                         # first: with a selection history, FreeCAD waits for S, B
    check_freecad_keys(doc)
    check_typing(doc)                          # late: after closing a sheet, the view ignores one click
    check_draft()


run(main)
