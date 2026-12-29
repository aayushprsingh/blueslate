# SPDX-License-Identifier: LGPL-2.1-or-later
"""Assertions about the ribbon that more than one scenario needs."""
from harness import *  # noqa: F403


def tab_bar():
    return ribbon().findChild(QtWidgets.QTabBar, "RibbonTabs")


def arrows():
    return [b for b in tab_bar().findChildren(QtWidgets.QToolButton) if b.isVisible()]


def check_tabs(where):
    bar = tab_bar()
    check(bar.count() >= 8, f"{where}: only {bar.count()} tabs")
    check(not arrows(), f"{where}: the tabs have scroll arrows")
    last = bar.tabRect(bar.count() - 1)
    check(last.right() < bar.width(), f"{where}: the last tab is cut off ({last.right()} of {bar.width()})")


def groups():
    return ribbon().findChild(QtWidgets.QWidget, "RibbonGroups")


def shown_groups():
    return [g for g in groups().findChildren(QtWidgets.QFrame, "RibbonGroup") if g.isVisible()]


def check_no_overflow(where):
    row, shown = groups(), shown_groups()
    check(shown, f"{where}: the ribbon has no groups")
    right = max(g.geometry().right() for g in shown)
    check(right < row.width(), f"{where}: the groups need {right + 1} px of {row.width()}")
    check(ribbon().width() <= mw().width(), f"{where}: the ribbon is wider than the window")
    extension = ribbon().findChild(QtWidgets.QToolButton, "qt_toolbar_ext_button")
    check(extension is None or not extension.isVisible(), f"{where}: the ribbon has an overflow button")
    check_tabs(where)
