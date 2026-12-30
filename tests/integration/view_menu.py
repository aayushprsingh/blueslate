# SPDX-License-Identifier: LGPL-2.1-or-later
"""Blueslate's entries are in one submenu of the View menu, always in the same order."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403
from checks import press  # noqa: E402


ORDER = ["Ribbon", "Feature Tree", "Settings…"]
UNLISTED = ["Compact Mode", "Collapse Panels", "Reorder by Dragging", "One Panel at a Time", "Fit Beside Panels",
            "Selection Toolbar", "Shortcut Box"]   # on the settings page


def texts(menu):
    return [a.text().replace("&", "") for a in menu.actions()]


def check_menu(where):
    entries = texts(blueslate_menu())
    check(entries == ORDER, f"{where}: {entries}")
    view = texts(menu_of(mw().menuBar(), "View"))
    check(view.count("Blueslate") == 1, f"{where}: {view.count('Blueslate')} submenus")
    check(view.index("Blueslate") == view.index("Panels") + 1, f"{where}: the submenu is not below Panels: {view}")
    left = [t for t in view if t in ORDER + UNLISTED]
    check(not left, f"{where}: still in the View menu itself: {left}")


def main():
    for name in ("PartDesign", "Sketcher", "TechDraw", "PartDesign"):
        workbench(name + "Workbench")
        wait(500)
        check_menu(name)

    # a key that the user gave an entry still works from inside the submenu
    ribbon_switch = action("Blueslate_ToggleRibbon")
    ribbon_switch.setShortcut("Ctrl+Alt+F9")
    for shown in (False, True):
        press(Qt.Key_F9, Qt.ControlModifier | Qt.AltModifier)
        wait(600)
        visible = ribbon() is not None and ribbon().isVisible()
        check(visible == shown, f"The key left the ribbon {'shown' if visible else 'hidden'}")
    ribbon_switch.setShortcut("")
    box_switch = action("Blueslate_ToggleShortcutBox")   # and one that is in no menu
    box_switch.setShortcut("Ctrl+Alt+F10")
    for on in (False, True):
        press(Qt.Key_F10, Qt.ControlModifier | Qt.AltModifier)
        wait(300)
        check(box_switch.isChecked() == on == param("Mod/Blueslate").GetBool("ShortcutBox", True),
              f"The key left the shortcut box {'off' if on else 'on'}")
    box_switch.setShortcut("")

    stock = theme()
    apply_theme("FreeCAD Dark")
    check_menu("Under a stock theme")          # as before: the entries stay, so that they are easy to find
    apply_theme(stock)
    check_menu("Back in Blueslate")


run(main)
