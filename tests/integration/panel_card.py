# SPDX-License-Identifier: LGPL-2.1-or-later
"""The header of the feature tree: search, the More menu, the arrow, and what fits in a narrow panel."""
import os
import sys

sys.path.insert(0, os.environ["BLUESLATE_TESTS"])
from harness import *                          # noqa: E402,F403
from checks import *                           # noqa: E402,F403

FLOATING = OPTIONS["layout"].startswith("floating")


def button(name):
    return mw().findChild(QtWidgets.QToolButton, "FeatureTree" + name)


def field():
    return next(e for e in mw().findChildren(QtWidgets.QLineEdit) if e.placeholderText() == "Filter")


def shown():
    tree = feature_tree()
    return [n for n in ("Pad", "Pocket", "Fillet") if not next(
        i for i in tree.findItems(n, Qt.MatchExactly | Qt.MatchRecursive)).isHidden()]


def holes():
    return [w for w in mw().findChildren(QtWidgets.QTabWidget)
            if w.metaObject().className() == "Gui::OverlayTabWidget" and not w.mask().isEmpty()]


def away(name):
    """A picture without the pointer: a floating panel looks different then."""
    QtGui.QCursor.setPos(mw().mapToGlobal(QtCore.QPoint(mw().width() - 40, mw().height() - 120)))
    wait(700)
    shot(name)


def choose(text):
    click(button("More"))
    menu = wait_until(lambda: QtWidgets.QApplication.activePopupWidget(), "the More menu")
    action = next((a for a in menu.actions() if a.text() == text), None)
    check(action, f"No {text} in {[a.text() for a in menu.actions()]}")
    click(menu, menu.actionGeometry(action).center())
    wait(300)


def press(key):
    QTest.keyClick(mw().windowHandle(), key)
    wait(150)


def main():
    arrange_docked()
    new_part()
    resize_window(1250, 760)
    trigger("Std_ViewFitAll")
    wait_still()
    away("wide")
    check(field().isHidden(), "The search field is open before anybody asked for it")

    # search
    if button("Search").isHidden():
        choose("Search")
    else:
        click(button("Search"))
    for letter in "bore":
        press(letter)
    wait(300)
    check(field().text() == "bore", f"Typing after Search went elsewhere: {field().text()!r}")
    away("search")
    press(Qt.Key_Escape)
    check(field().isHidden() and not field().text(), "Escape does not close the search")
    check(shown() == ["Pad", "Pocket", "Fillet"], f"Rows stay hidden after the search: {shown()}")

    # the arrow leaves the header
    narrow = button("Arrow").isHidden()
    fold = (lambda: choose("Collapse Panel")) if narrow else (lambda: click(button("Arrow")))
    unfold = (lambda: choose("Expand Panel")) if narrow else (lambda: click(button("Arrow")))
    fold()
    check(not feature_tree().isVisible(), "The tree is still there")
    away("folded")
    if FLOATING:
        # the empty space below belongs to the model
        Gui.Selection.clearSelection()
        trigger("Std_ViewFitAll")
        wait_still()
        panel = mw().findChild(QtWidgets.QWidget, "FeatureTreePanel")
        view().setCameraType("Orthographic")
        view().zoomIn()
        for _ in range(12):
            view().zoomIn()
        wait_still()
        at = panel.mapToGlobal(QtCore.QPoint(panel.width() // 2, panel.height() // 2))
        QtGui.QCursor.setPos(at)
        wait(500)
        away("below")
        QtGui.QCursor.setPos(at)
        wait(500)
        QTest.mouseClick(mw().windowHandle(), Qt.LeftButton, Qt.NoModifier, mw().windowHandle().mapFromGlobal(at))
        wait(400)
        check(Gui.Selection.getSelection(), "A click below the folded panel does not reach the model")
        Gui.Selection.clearSelection()
    unfold()
    check(feature_tree().isVisible(), "The tree does not come back")
    check(not holes(), "The open panel keeps its hole")

    # a tab opens a folded panel, and the names are whole
    tabs = mw().findChild(QtWidgets.QTabBar, "FeatureTreeTabs")
    if tabs.isVisible():
        pages = mw().findChild(QtWidgets.QWidget, "FeatureTreePanel").findChild(QtWidgets.QStackedWidget)
        for i in (1, 0):
            fold()
            click(tabs, tabs.tabRect(i).center())
            check(tabs.currentIndex() == i and pages.isVisible(),
                  f"Tab {i} does not open the panel")
            check(tabs.width() >= tabs.sizeHint().width(), f"Names cut: {tabs.width()} < {tabs.sizeHint().width()}")

    # the menu
    choose("Collapse All")
    root = feature_tree().topLevelItem(0)
    check(not root.isExpanded(), "Collapse All leaves the tree open")
    choose("Expand All")
    check(feature_tree().topLevelItem(0).isExpanded(), "Expand All leaves the tree closed")
    away("end")
    fold()
    check(bool(holes()) == FLOATING, "Only a floating panel needs a hole below its header")
    choose("FreeCAD's Own Tree")
    wait_until(lambda: not (feature_tree() and feature_tree().isVisible()), "FreeCAD's tree")
    check(not holes(), "FreeCAD's own tree has a hole")
    trigger("Blueslate_ToggleFeatureTree")
    wait_until(lambda: feature_tree() and feature_tree().isVisible(), "the feature tree again")


run(main)
