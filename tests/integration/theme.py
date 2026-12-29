# SPDX-License-Identifier: LGPL-2.1-or-later
"""Both themes are listed in Preferences and apply, and survive a restart."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403


def icon_folder(name):
    return os.path.join(App.getUserAppDataDir(), "Mod", "Blueslate", name, "icons").replace("\\", "/")


def applied(name):
    icons = param("Bitmaps/ExternalTheme")
    check(theme() == name, f"The theme is {theme()!r}")
    check(icons.GetString("Path") == icon_folder(name), f"Icon folder: {icons.GetString('Path')!r}")
    check(icons.GetBool("Enabled"), "The icon folder is off")
    check(ribbon() is not None and ribbon().isVisible(), "No ribbon")
    style = QtWidgets.QApplication.instance().styleSheet() + mw().styleSheet()
    check("RibbonTabs" in style and "@Blueslate" not in style, "Blueslate's stylesheet is not applied")


def main():
    if PHASE == 1:
        listed = apply_theme("Blueslate Dark")
        check({"Blueslate Dark", "Blueslate Light"} <= set(listed), f"Listed: {listed}")
        applied("Blueslate Dark")
    elif PHASE == 2:
        applied("Blueslate Dark")              # after a restart
        apply_theme("Blueslate Light")
        applied("Blueslate Light")
    else:
        applied("Blueslate Light")


run(main)
