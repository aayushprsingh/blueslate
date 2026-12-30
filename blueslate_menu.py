# SPDX-License-Identifier: LGPL-2.1-or-later
"""Blueslate's entries in the View menu.

FreeCAD runs its workbench manipulators in the order of their addresses in memory, which changes at every start.
One manipulator adds all entries, so that they keep their order.
"""
import FreeCADGui as Gui

ENTRIES = ("ToggleRibbon", "CompactMode", "ToggleFeatureTree", "ToggleReorder", "OnePanel", "FitFree",
           "ToggleSelectionToolbar", "ToggleShortcutBox", "ZoomSettings")


class MenuEntries:
    def modifyMenuBar(self):
        # each one goes right below Panels and pushes the earlier ones down
        return [{"insert": "Blueslate_" + e, "menuItem": "Std_DockViewMenu", "after": ""} for e in reversed(ENTRIES)]


def register():
    Gui.addWorkbenchManipulator(MenuEntries())
