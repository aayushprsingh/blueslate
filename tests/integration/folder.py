# SPDX-License-Identifier: LGPL-2.1-or-later
"""Icons load from a folder with any name, and a stock theme restores the user's icon setting."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403

MINE = "/somewhere/my-icons"                    # the user's own setting from before Blueslate


def mark_icon():
    """Replace one icon in the installed copy, so that drawing it shows where FreeCAD read it from."""
    path = os.path.join(ADDON, "Blueslate Dark", "icons", "Std_Alignment.svg")
    with open(path, "w", encoding="utf-8") as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64">'
                '<rect width="64" height="64" fill="#ff00ff"/></svg>')


def drawn_from_addon():
    image = Gui.getIcon("Std_Alignment").pixmap(32, 32).toImage()
    return image.pixelColor(16, 16).name() == "#ff00ff"


def check_icons():
    path = param("Bitmaps/ExternalTheme").GetString("Path")
    mine = os.path.realpath(os.path.join(ADDON, "Blueslate Dark", "icons"))
    check(os.path.realpath(path) == mine, f"Icon folder is {path!r}, the add-on is in {ADDON!r}")
    check("\\" not in path, "Backslashes in the stored path")
    check(drawn_from_addon(), "FreeCAD did not load the add-on's icons")
    check(QtCore.QFile.exists("qss:blueslate_images/qt-ok-dark.svg"), "The stylesheet's images are not found")


def check_restored():
    apply_theme("FreeCAD Dark")
    icons = param("Bitmaps/ExternalTheme")
    check(icons.GetString("Path") == MINE, f"Restored icon folder: {icons.GetString('Path')!r}")
    check(not icons.GetBool("Enabled", True), "The icon folder was left on")
    check(not icons.GetBool("PreferExternal", True), "PreferExternal was not restored")


def main():
    icons = param("Bitmaps/ExternalTheme")
    if PHASE == 1:
        icons.SetString("Path", MINE)
        icons.SetBool("Enabled", False)
        icons.SetBool("PreferExternal", False)
        mark_icon()
        apply_theme("Blueslate Dark")
        check(param("Mod/Blueslate").GetString("PreviousPath") == MINE, "The user's setting was not saved")
        return
    check(theme() == "Blueslate Dark", f"The theme is {theme()!r}")
    check(param("Mod/Blueslate").GetString("PreviousPath") == MINE,
          f"Saved as the user's setting: {param('Mod/Blueslate').GetString('PreviousPath')!r}")
    if OPTIONS.get("moved") and PHASE == 2:
        # FreeCAD reads icons before the add-on starts, so the first start after a move only fixes the path
        path = os.path.realpath(icons.GetString("Path"))
        check(path.startswith(os.path.realpath(ADDON) + os.sep), f"The old path was not replaced: {path!r}")
        return
    check_icons()
    check_restored()


run(main)
