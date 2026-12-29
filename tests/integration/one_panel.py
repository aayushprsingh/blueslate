# SPDX-License-Identifier: LGPL-2.1-or-later
"""A tool's Tasks panel replaces the tree, and properties are a tab of it."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403


def height(widget):
    return widget.visibleRegion().boundingRect().height()


def tasks_alone():
    tree, tasks = feature_tree(), dock("Tasks")
    return height(tasks) > 200 and height(tree) == 0


def tree_back():
    return height(feature_tree()) > 200


def check_properties(when):
    view = by_class("Gui::PropertyView")
    tabs = mw().findChild(QtWidgets.QTabBar, "FeatureTreeTabs")
    check(tabs.isVisible(), f"{when}: there are no Features and Properties tabs")
    check(tabs.currentIndex() == 0, f"{when}: the Features tab is not the current one")
    check(not view.isVisible(), f"{when}: the Properties widget shows on the Features tab")


def main():
    floating = OPTIONS["layout"].startswith("floating")
    arrange_docked()
    doc = new_part()
    row_of("Pad")
    wait_until(tree_back, "the tree")
    check_properties("At the start")

    tabs = mw().findChild(QtWidgets.QTabBar, "FeatureTreeTabs")
    click(tabs, tabs.tabRect(1).center())
    wait_until(lambda: by_class("Gui::PropertyView").isVisible(), "the Properties tab to show the properties")
    click(tabs, tabs.tabRect(0).center())
    wait(300)
    check_properties("Back on Features")

    for round_ in (1, 2):
        Gui.ActiveDocument.setEdit(doc.getObject("Pad"))
        wait_until(lambda: Gui.Control.activeDialog(), "the pad's Tasks panel")
        wait(1000)
        shot(f"editing-{round_}")
        wait_until(tasks_alone, "Tasks to take the tree's place "
                   f"(tree {height(feature_tree())} px, Tasks {height(dock('Tasks'))} px)")
        if floating:
            shown = mw().findChild(QtWidgets.QTabWidget, "OverlayLeft")
            split = next(s for s in shown.findChildren(QtWidgets.QSplitter)
                         if s.metaObject().className() == "Gui::OverlaySplitter")
            used = [split.widget(i).objectName() for i, size in enumerate(split.sizes()) if size]
            check(used == ["Tasks"], f"Panels with room while editing: {used}")
        Gui.ActiveDocument.resetEdit()
        Gui.Control.closeDialog()
        wait(1500)
        wait_until(tree_back, "the tree to come back")
        check_properties(f"After closing tool {round_}")


run(main)
