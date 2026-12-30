# SPDX-License-Identifier: LGPL-2.1-or-later
"""Blueslate's submenu in the View menu.

FreeCAD runs its workbench manipulators in the order of their addresses in memory, which changes at every start.
One manipulator adds all entries, so that they keep their order.
"""
import FreeCADGui as Gui
from PySide import QtCore, QtWidgets

ENTRIES = ("ToggleRibbon", "CompactMode", "ToggleFeatureTree", "ToggleReorder", "OnePanel", "FitFree",
           "ToggleSelectionToolbar", "ToggleShortcutBox", "ZoomSettings")


class MenuEntries:
    def modifyMenuBar(self):
        QtCore.QTimer.singleShot(0, group)     # FreeCAD builds the menus right after this
        # each one goes right below Panels and pushes the earlier ones down
        return [{"insert": "Blueslate_" + e, "menuItem": "Std_DockViewMenu", "after": ""} for e in reversed(ENTRIES)]


def group():
    """Move the entries into a submenu.

    A manipulator can only insert commands. A command group would make a submenu, but FreeCAD gives the members of a
    group no actions of their own, and the command search and the switches need those.
    """
    # FreeCAD makes new menus for every workbench. The object name isn't translated.
    view = next((a.menu() for a in Gui.getMainWindow().menuBar().actions() if a.objectName() == "&View"), None)
    if not view:
        return
    names = ["Blueslate_" + e for e in ENTRIES]
    entries = [a for a in view.actions() if a.data() in names]
    if not entries:
        return
    menu = QtWidgets.QMenu("Blueslate", view)
    menu.setObjectName("BlueslateMenu")
    menu.menuAction().setData("Blueslate")     # FreeCAD sets the title from this when the language changes
    view.insertMenu(entries[0], menu)
    for action in entries:
        view.removeAction(action)
        menu.addAction(action)


def register():
    Gui.addWorkbenchManipulator(MenuEntries())
