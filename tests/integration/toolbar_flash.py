# SPDX-License-Identifier: LGPL-2.1-or-later
"""FreeCAD's toolbars are not drawn under the ribbon when a workbench or a sketch opens."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403


class Painted(QtCore.QObject):
    """Notes every native toolbar that is drawn."""

    def __init__(self):
        super().__init__(mw())
        self.names = set()
        QtWidgets.QApplication.instance().installEventFilter(self)

    def eventFilter(self, obj, event):
        if event.type() == QtCore.QEvent.Paint and isinstance(obj, QtWidgets.QToolBar) and obj.parent() is mw() \
                and obj is not ribbon() and obj.width() and obj.height():
            self.names.add(obj.objectName())
        return False


def main():
    doc = new_part()
    painted = Painted()
    try:
        for name in ("Sketcher", "Part", "TechDraw", "Assembly", "CAM", "PartDesign", "Part"):
            painted.names.clear()
            workbench(name + "Workbench")
            wait(1000)
            check(not painted.names, f"Drawn while {name} opened: {sorted(painted.names)}")
        workbench("PartDesignWorkbench")
        painted.names.clear()
        Gui.ActiveDocument.setEdit(doc.getObject("Sketch"))
        wait(1500)
        check(not painted.names, f"Drawn while a sketch opened: {sorted(painted.names)}")
        check(ribbon().findChildren(QtWidgets.QToolButton), "The ribbon is empty in a sketch")
        Gui.ActiveDocument.resetEdit()
        wait(500)
        for name in ("PartDesign", "Sketcher", "TechDraw"):    # one row, only the tabs, and back
            workbench(name + "Workbench")
            wait(800)
            painted.names.clear()
            for height in (580, 440, 580, 900, 440, 900):
                resize_window(1280, height)
            check(not painted.names, f"Drawn while the ribbon changed in {name}: {sorted(painted.names)}")
        resize_window(1280, 440)
        painted.names.clear()
        for name in ("Part", "PartDesign", "Assembly"):
            workbench(name + "Workbench")
            wait(1000)
        check(not painted.names, f"Drawn in a low window: {sorted(painted.names)}")
        resize_window()
    finally:
        QtWidgets.QApplication.instance().removeEventFilter(painted)

    workbench("DraftWorkbench")                # its tray can't be mirrored, so it has to come back
    wait(1500)
    tray = mw().findChild(QtWidgets.QToolBar, "Draft tray")
    check(tray and tray.isVisible() and tray.height() > 0, "Draft's tray is not shown")

    trigger("Blueslate_ToggleRibbon")
    wait(1000)
    left = [t.objectName() for t in mw().findChildren(QtWidgets.QToolBar) if t.maximumHeight() == 0]
    check(not left, f"Still squeezed without the ribbon: {left}")


run(main)
