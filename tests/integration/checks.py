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


# the shortcut box ----------------------------------------------------------
def box():
    """The open shortcut box, or None."""
    return next((f for f in mw().findChildren(QtWidgets.QFrame, "ShortcutBox") if f.isVisible()), None)


def box_commands():
    """The texts of its buttons, in order."""
    return [b.text().replace("\n", " ") for b in box().findChildren(QtWidgets.QToolButton, "ShortcutButton")]


def press(key, modifiers=Qt.NoModifier, times=1):
    """Press and release a key where the focus is, as a keyboard does. A held key is pressed several times."""
    if modifiers == Qt.ShiftModifier and Qt.Key_A <= key <= Qt.Key_Z:
        key = chr(int(key))                    # QTest sends the text of a key code in lower case
    window = mw().windowHandle()               # not a widget: the release goes to whatever has the focus by then
    for _ in range(times):
        QTest.keyPress(window, key, modifiers)
        wait(30)
    QTest.keyRelease(window, key, modifiers)
    wait(150)


def open_box():
    check(box() is None, "The shortcut box is already open")
    press(Qt.Key_S, Qt.ShiftModifier)
    return wait_until(box, "Shift+S to open the shortcut box", 3)


class Runs:
    """Counts how often a command runs."""

    def __init__(self, command):
        self.count, self.action = 0, action(command)
        self.action.triggered.connect(self.add)

    def add(self, *_):
        self.count += 1

    def stop(self):
        self.action.triggered.disconnect(self.add)
