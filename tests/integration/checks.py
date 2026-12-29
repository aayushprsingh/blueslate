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


# the camera ----------------------------------------------------------------
def spin(after_step=None):
    """Turn the view by a drag. Return whether it turned.

    Which button turns depends on the navigation style. In Blender's it is the middle one alone.
    """
    style = view().getNavigationType()
    view().setNavigationType("Gui::BlenderNavigationStyle")
    before, start = view().getCameraOrientation(), port().rect().center() + QtCore.QPoint(150, 150)
    QtGui.QCursor.setPos(port().mapToGlobal(start))
    QTest.mouseMove(port(), start)             # FreeCAD measures the drag from the pointer's last place
    wait(20)
    QTest.mousePress(port(), Qt.MiddleButton, Qt.NoModifier, start)
    for i in range(1, 11):
        to = start + QtCore.QPoint(8 * i, 5 * i)
        event = QtGui.QMouseEvent(QtCore.QEvent.MouseMove, QtCore.QPointF(to), QtCore.QPointF(port().mapToGlobal(to)),
                                  Qt.NoButton, Qt.MiddleButton, Qt.NoModifier)
        QtWidgets.QApplication.sendEvent(port(), event)
        wait(10)                               # FreeCAD ignores moves that come all at once
        if after_step:
            after_step()
    turned = not view().getCameraOrientation().isSame(before, 1e-3)
    QTest.mouseRelease(port(), Qt.MiddleButton, Qt.NoModifier, start + QtCore.QPoint(80, 50))
    view().setNavigationType(style)
    return turned


# compact mode --------------------------------------------------------------
def panel(side="OverlayLeft"):
    return mw().findChild(QtWidgets.QTabWidget, side)


def saved_width(side="OverlayLeft"):
    """The width that FreeCAD would use at the next start."""
    return App.ParamGet("User parameter:BaseApp/MainWindow/DockWindows/" + side).GetInt("Width")


def drag_edge(width):
    """Drag the edge of the panel at the left, as the user does."""
    QtGui.QCursor.setPos(port().mapToGlobal(QtCore.QPoint(port().width() - 40, port().height() - 40)))
    grip = next(w for w in panel().findChildren(QtWidgets.QWidget)
                if w.metaObject().className() == "Gui::OverlaySizeGrip")
    to = grip.mapFromGlobal(panel().mapToGlobal(QtCore.QPoint(width - 1, 5)))
    QTest.mousePress(grip, Qt.LeftButton)
    event = QtGui.QMouseEvent(QtCore.QEvent.MouseMove, QtCore.QPointF(to), QtCore.QPointF(grip.mapToGlobal(to)),
                              Qt.NoButton, Qt.LeftButton, Qt.NoModifier)
    QtWidgets.QApplication.sendEvent(grip, event)
    QTest.mouseRelease(grip, Qt.LeftButton)
    wait(900)
    check(saved_width() == width, f"The drag gave {saved_width()}, not {width}")


def compact_choices():
    """The three choices in the View menu, by name."""
    return {a.text(): a for a in Gui.Command.get("Blueslate_CompactMode").getAction()}


def choose_compact(name):
    compact_choices()[name].trigger()
    wait(600)
    ticked = [n for n, a in compact_choices().items() if a.isChecked()]
    check(ticked == [name], f"Ticked: {ticked}, not {name}")


def is_compact():
    """Whether the ribbon is one row of small icons without names."""
    names = [g.label for g in shown_groups() if g.label.isVisible()]
    large = [b for b in groups().findChildren(QtWidgets.QToolButton, "RibbonLarge") if b.isVisible()]
    check(names or not large, f"The ribbon is half compact: no names, but {len(large)} large buttons")
    return not names


# selection toolbar ---------------------------------------------------------
def bar():
    return next((b for b in mw().findChildren(QtWidgets.QFrame, "SelectionBar") if b.isVisible()), None)


def bar_commands():
    return [b.command for b in bar().buttons] if bar() else []


def drawn_point(point):
    """Where a point of the model is drawn. getPointOnScreen is wrong in a view that is taller than wide."""
    middle = QtCore.QPointF(port().width() / 2, port().height() / 2)
    return middle + (screen_point(point) - middle) * min(1, port().width() / port().height())


def pick(point, modifiers=Qt.NoModifier):
    """Click a point of the model, as the user does. Return where that is in the view."""
    pos = drawn_point(point).toPoint()
    QtGui.QCursor.setPos(port().mapToGlobal(pos))
    wait(150)
    for step in (4, 0):                        # FreeCAD selects what it highlighted
        QTest.mouseMove(port(), pos + QtCore.QPoint(step, 0))
        wait(80)
    QTest.mouseClick(port(), Qt.LeftButton, modifiers, pos)
    return pos


def run_button(command):
    click(next(b for b in bar().buttons if b.command == command))
    wait(1300)
