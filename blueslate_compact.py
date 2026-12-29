# SPDX-License-Identifier: LGPL-2.1-or-later
"""Compact mode: in a narrow window, a one-row ribbon and narrower floating panels.

FreeCAD saves every change of a floating panel's width as the user's own. The width from before is therefore kept in
Mod/Blueslate until it is given back: when the window grows, when compact mode or the theme is switched off, or at the
next start if FreeCAD was closed in between.
"""
import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtCore, QtWidgets

import blueslate_panels
import blueslate_ribbon

Qt = QtCore.Qt
PARAM = App.ParamGet("User parameter:BaseApp/Preferences/Mod/Blueslate")
MODES = ("Automatic", "Always", "Never")
BELOW, ABOVE = 1100, 1160                      # window widths; the gap keeps it from flickering
SHARE = 0.45                                   # of the view's width, for all side panels together
NARROWEST = 210
SIDES = ("OverlayLeft", "OverlayRight")


def mode():
    found = PARAM.GetString("CompactMode", MODES[0])
    return found if found in MODES else MODES[0]


class Side:
    """The panels floating at one side."""

    def __init__(self, window, name):
        self.window, self.name = window, name
        self.saved = App.ParamGet("User parameter:BaseApp/MainWindow/DockWindows/" + name)
        self.key = "Compact" + name            # where the user's own width waits
        self.last = None                       # the width set here; another one means that the user dragged the edge

    def panel(self):
        found = self.window.findChild(QtWidgets.QTabWidget, self.name)
        return found if found and found.count() else None

    def width(self):
        """FreeCAD's own record. A hidden panel's widget can be narrower."""
        return self.saved.GetInt("Width", 0)

    def own_width(self):
        return PARAM.GetInt(self.key, 0)

    def set_width(self, width):
        """Move the panel's edge with FreeCAD's own handle, as a drag does.

        This emits the handle's signal. FreeCAD can send a mouse event to what is behind the panel instead,
        depending on where the pointer is.
        """
        panel = self.panel()
        grip = next((w for w in panel.findChildren(QtWidgets.QWidget)
                     if w.metaObject().className() == "Gui::OverlaySizeGrip"), None) if panel else None
        if not grip or self.width() == width:
            return
        if blueslate_panels._panels:
            blueslate_panels._panels.hold()    # keeps the model centred beside the panel
        x = width - 1 if self.name == "OverlayLeft" else panel.width() - width
        QtCore.QMetaObject.invokeMethod(grip, "dragMove", Qt.DirectConnection,
                                        QtCore.Q_ARG(QtCore.QPoint, panel.mapToGlobal(QtCore.QPoint(x, 0))))

    def narrow(self, limit):
        if not self.panel() or not self.width():
            return
        if self.last is not None and self.width() != self.last:
            return                             # the user's choice, until compact mode ends
        if not self.own_width():
            PARAM.SetInt(self.key, self.width())
        self.set_width(min(self.own_width(), limit))
        self.last = self.width()

    def give_back(self):
        self.last = None
        if self.own_width() and self.panel():
            self.set_width(self.own_width())
            if self.width() == self.own_width():
                PARAM.RemInt(self.key)


class Compact(QtCore.QObject):
    def __init__(self, window):
        super().__init__(window)
        self.window, self.on = window, False
        self.sides = [Side(window, name) for name in SIDES]
        self.mdi = window.findChild(QtWidgets.QMdiArea)
        self.soon = QtCore.QTimer(self, singleShot=True, interval=30)
        self.soon.timeout.connect(self.check)
        self.look = QtCore.QTimer(self, interval=500)   # panels can be made to float at any time
        self.look.timeout.connect(self.check)
        window.installEventFilter(self)
        self.look.start()
        self.check()

    def eventFilter(self, _, event):
        if event.type() == QtCore.QEvent.Resize:
            self.soon.start()
        return False

    def wanted(self):
        if mode() != "Automatic":
            return mode() == "Always"
        return self.window.width() < (ABOVE if self.on else BELOW)

    def check(self):
        self.on = self.wanted()
        blueslate_ribbon.set_compact(self.on)
        shown = [s for s in self.sides if s.panel()]
        for side in shown:
            if self.on:
                side.narrow(max(NARROWEST, int(self.mdi.width() * SHARE / len(shown))))
            else:
                side.give_back()

    def close(self):
        self.look.stop()
        self.soon.stop()
        self.window.removeEventFilter(self)
        blueslate_ribbon.set_compact(False)


class CompactMode:
    """A submenu with the three choices."""

    def GetResources(self):
        return {"MenuText": "Compact Mode", "ToolTip": "Narrows the ribbon and the floating panels"}

    def GetCommands(self):
        return tuple("Blueslate_Compact" + m for m in MODES)


class Choice:
    TIPS = {"Automatic": "Compact mode in windows narrower than 1,100 pixels", "Always": "Compact mode in any window",
            "Never": "No compact mode"}

    def __init__(self, name):
        self.name = name

    def GetResources(self):
        return {"MenuText": self.name, "ToolTip": self.TIPS[self.name], "Checkable": mode() == self.name}

    def IsActive(self):
        return _compact is not None

    def Activated(self, *_):
        PARAM.SetString("CompactMode", self.name)
        mark()
        if _compact:
            _compact.check()


def mark():
    """Tick the current choice."""
    # FreeCAD keeps the actions of a submenu with its parent
    for m, action in zip(MODES, Gui.Command.get("Blueslate_CompactMode").getAction()):
        action.setChecked(m == mode())


class MenuEntry:
    def modifyMenuBar(self):
        return [{"insert": "Blueslate_CompactMode", "menuItem": "Std_DockViewMenu", "after": ""}]


_compact = None


def update():
    """Run while a Blueslate theme is active."""
    global _compact
    theme = App.ParamGet("User parameter:BaseApp/Preferences/MainWindow").GetString("Theme", "")
    on = theme.startswith("Blueslate ")
    if on and not _compact:
        _compact = Compact(Gui.getMainWindow())
    elif not on:
        if _compact:
            _compact.close()
            _compact.deleteLater()
            _compact = None
        for name in SIDES:                     # also when the theme changed while FreeCAD was closed
            Side(Gui.getMainWindow(), name).give_back()


def register():
    for m in MODES:
        Gui.addCommand("Blueslate_Compact" + m, Choice(m))
    Gui.addCommand("Blueslate_CompactMode", CompactMode())
    Gui.addWorkbenchManipulator(MenuEntry())
    QtCore.QTimer.singleShot(100, update)      # after the ribbon and the panels are in place
