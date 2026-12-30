# SPDX-License-Identifier: LGPL-2.1-or-later
"""Command search turns a switch off and on again, and its tick in the menu follows."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403
from checks import search  # noqa: E402


def check_switch(text, command, is_on):
    for expected in (False, True, False, True):
        search(text, [Qt.Key_Down, Qt.Key_Return])
        check(is_on() == expected, f"{text}: the search left it {'on' if is_on() else 'off'}")
        ticked = action(command).isChecked()
        check(ticked == expected, f"{text}: {'on' if expected else 'off'}, but its tick is {'on' if ticked else 'off'}")


def main():
    saved = param("Mod/Blueslate")
    check_switch("Shortcut Box", "Blueslate_ToggleShortcutBox", lambda: saved.GetBool("ShortcutBox", True))
    check_switch("Reorder by", "Blueslate_ToggleReorder", lambda: saved.GetBool("ReorderFeatures", True))
    check_switch("Status Bar", "Std_ViewStatusBar", mw().statusBar().isVisible)      # one of FreeCAD's own

    before = len(App.listDocuments())          # a command that is not a switch
    search("New Document", [Qt.Key_Down, Qt.Key_Return])
    check(len(App.listDocuments()) == before + 1, "The search did not make a document")


run(main)
