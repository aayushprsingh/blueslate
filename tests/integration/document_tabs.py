# SPDX-License-Identifier: LGPL-2.1-or-later
"""Document tabs keep their close buttons with the ribbon, without it, and under a stock theme."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403


def area():
    return mw().findChild(QtWidgets.QMdiArea)


def check_close_buttons(when):
    tabs = area().findChild(QtWidgets.QTabBar)
    check(tabs.count() >= 2, f"{when}: only {tabs.count()} document tabs")
    for i in range(tabs.count()):
        button = tabs.tabButton(i, QtWidgets.QTabBar.RightSide) or tabs.tabButton(i, QtWidgets.QTabBar.LeftSide)
        check(button is not None and button.isVisible(), f"{when}: {tabs.tabText(i)!r} has no close button")


def main():
    first, second = new_document("First"), new_document("Second")
    wait(500)
    check(area().tabPosition() == QtWidgets.QTabWidget.North, "The ribbon did not move the tabs to the top")
    check_close_buttons("With the ribbon")
    shot("ribbon")
    trigger("Blueslate_ToggleRibbon")
    wait(500)
    check(area().tabPosition() == QtWidgets.QTabWidget.South, "The tabs did not go back to the bottom")
    check_close_buttons("With the ribbon off")
    trigger("Blueslate_ToggleRibbon")
    wait(500)
    check_close_buttons("With the ribbon on again")
    apply_theme("FreeCAD Dark")
    wait(1000)
    check_close_buttons("Under a stock theme")
    apply_theme("Blueslate Dark")
    wait(1000)

    tabs = area().findChild(QtWidgets.QTabBar)
    index = next(i for i in range(tabs.count()) if tabs.tabText(i).startswith(second.Label))
    button = tabs.tabButton(index, QtWidgets.QTabBar.RightSide) or tabs.tabButton(index, QtWidgets.QTabBar.LeftSide)
    names = first.Name, second.Name
    click(button)
    wait_until(lambda: names[1] not in App.listDocuments(), "the close button to close its document")
    check(names[0] in App.listDocuments(), "It closed the other document too")


run(main)
