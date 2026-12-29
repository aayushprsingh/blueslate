# SPDX-License-Identifier: LGPL-2.1-or-later
"""Smooth wheel and touchpad zoom, with a drift towards the view centre when zooming out.

A scroll of d units is replayed as many small scrolls that decay exponentially, so FreeCAD's own
zoom code still does the work and its zoom step, direction and Sketcher handling keep applying.
Zooming out, the pivot moves from the cursor s towards the view centre c: c + (1 - k)(s - c).
"""
import math
import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtCore, QtGui, QtWidgets

import blueslate_panels

Qt = QtCore.Qt
PARAM = App.ParamGet("User parameter:BaseApp/Preferences/Mod/Blueslate")
VIEW = App.ParamGet("User parameter:BaseApp/Preferences/View")
VIEWER = "Gui::View3DInventorViewer"
NOTCH = 120                                    # one wheel click, in Qt's units


def smooth():
    return PARAM.GetBool("ZoomSmooth", True)


def duration():
    return min(max(PARAM.GetInt("ZoomDuration", 130), 40), 400)


def drift():
    return min(max(PARAM.GetInt("ZoomDrift", 30), 0), 100) / 100


class CloseWatcher:
    """Stops at once when a document closes: FreeCAD crashes if a dying view gets a scroll."""

    def __init__(self, stop):
        self.stop = stop

    def slotDeletedDocument(self, doc):
        self.stop()


class Zoomer(QtCore.QObject):
    def __init__(self, parent):
        super().__init__(parent)
        self.ports = []
        self.port = None                       # the 3D view being zoomed
        self.pending = 0.0                     # scroll units still to replay
        self.tau = 40.0
        self.sending = False
        self.clock = QtCore.QElapsedTimer()
        self.timer = QtCore.QTimer(self, interval=8)
        self.timer.setTimerType(Qt.PreciseTimer)
        self.timer.timeout.connect(self.tick)
        self.mdi = parent.findChild(QtWidgets.QMdiArea)
        self.mdi.subWindowActivated.connect(self.attach)
        self.closing = CloseWatcher(self.stop)
        App.addDocumentObserver(self.closing)
        self.attach()

    def attach(self, *_):
        for view in self.mdi.findChildren(QtWidgets.QGraphicsView):
            port = view.viewport()
            if view.metaObject().className() == VIEWER and port not in self.ports:
                port.installEventFilter(self)
                port.destroyed.connect(self.stop)
                self.ports.append(port)

    def detach(self):
        self.stop()
        App.removeDocumentObserver(self.closing)
        self.mdi.subWindowActivated.disconnect(self.attach)
        for port in self.ports:
            try:
                port.removeEventFilter(self)
            except RuntimeError:               # that view is already closed
                pass
        self.ports = []

    def stop(self, *_):
        self.timer.stop()
        self.pending, self.port = 0.0, None

    def eventFilter(self, port, event):
        kind = event.type()
        if kind == QtCore.QEvent.Wheel and not self.sending:
            return self.scrolled(port, event)
        if kind == QtCore.QEvent.MouseButtonPress and self.port:
            self.stop()                        # a click or drag takes over at once
        return False

    def scrolled(self, port, event):
        dx, dy = event.angleDelta().x(), event.angleDelta().y()
        if not dy or abs(dx) > abs(dy):
            return False
        precise = not event.pixelDelta().isNull() or event.phase() != Qt.NoScrollPhase
        pans = VIEW.GetBool("TouchpadScrollPans", False)
        if precise and pans and not event.modifiers() & Qt.ControlModifier:
            return False                       # this scroll pans or orbits
        if not smooth() and not drift():
            return False
        if port.parentWidget().itemAt(event.position().toPoint()):
            return False                       # a widget drawn inside the view
        if port is not self.port or self.pending * dy < 0:
            self.pending = 0.0                 # another view, or the direction changed
        self.port = port
        self.pending += dy
        event.accept()
        self.state = (event.position(), event.globalPosition(), event.buttons(), event.modifiers())
        if not smooth():
            self.send(round(self.pending))
            self.stop()
            return True
        # the tail e^(-t/tau) is down to 5% after 3 tau; a touchpad stream is already fine-grained
        self.tau = duration() / 3 * (1.0 if abs(dy) >= NOTCH / 2 else 0.5)
        if not self.timer.isActive():
            self.clock.start()
            self.timer.start()
            self.advance(8)
        return True

    def tick(self):
        self.advance(self.clock.restart())

    def advance(self, ms):
        if not self.port:
            return self.stop()
        part = self.pending * (1 - math.exp(-ms / self.tau))
        units = int(math.copysign(max(1, round(abs(part))), self.pending))
        if abs(units) >= abs(self.pending):
            units = round(self.pending)
        self.pending -= units
        self.send(units)
        if abs(self.pending) < 1:
            self.stop()

    def send(self, units):
        try:
            if not units or not self.port or not self.port.isVisible():
                return self.stop()             # closed, or another tab came forward
        except RuntimeError:
            return self.stop()
        pos, at, buttons, modifiers = self.state
        zooming_out = (units > 0) != VIEW.GetBool("InvertZoom", True)
        if zooming_out and drift():
            c = blueslate_panels.free_center(self.port)
            pos = c + (pos - c) * (1 - drift())
        step = QtGui.QWheelEvent(pos, at, QtCore.QPoint(), QtCore.QPoint(0, units), buttons, modifiers,
                                 Qt.NoScrollPhase, False)
        self.sending = True
        try:
            # Qt forwards only real scrolls from the viewport to the viewer, which does the zooming
            QtWidgets.QApplication.sendEvent(self.port.parentWidget(), step)
        except RuntimeError:
            self.stop()
        finally:
            self.sending = False


class SettingsDialog(QtWidgets.QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.setWindowTitle("Zoom Settings")
        form = QtWidgets.QFormLayout(self)
        box = QtWidgets.QCheckBox("Smooth zoom")
        box.setChecked(smooth())
        box.toggled.connect(lambda on: PARAM.SetBool("ZoomSmooth", on))
        form.addRow(box)
        time = self.slider(form, "Duration", 40, 400, duration(), " ms", "ZoomDuration")
        time.setEnabled(smooth())
        box.toggled.connect(time.setEnabled)
        self.slider(form, "Drift to centre when zooming out", 0, 100, round(drift() * 100), " %", "ZoomDrift")
        buttons = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Close)
        buttons.rejected.connect(self.reject)
        form.addRow(buttons)

    @staticmethod
    def slider(form, text, low, high, value, unit, key):
        s = QtWidgets.QSlider(Qt.Horizontal)
        s.setRange(low, high)
        s.setValue(value)
        s.setMinimumWidth(200)
        label = QtWidgets.QLabel(f"{value}{unit}")
        label.setMinimumWidth(52)

        def changed(v):
            label.setText(f"{v}{unit}")
            PARAM.SetInt(key, v)
        s.valueChanged.connect(changed)
        row = QtWidgets.QHBoxLayout()
        row.addWidget(s)
        row.addWidget(label)
        form.addRow(text, row)
        return s


class ZoomSettings:
    def GetResources(self):
        return {"MenuText": "Zoom Settings…", "ToolTip": "Smooth zoom and drift to the view centre"}

    def IsActive(self):
        return _zoomer is not None

    def Activated(self):
        SettingsDialog(Gui.getMainWindow()).show()


class MenuEntry:
    def modifyMenuBar(self):
        return [{"insert": "Blueslate_ZoomSettings", "menuItem": "Std_DockViewMenu", "after": ""}]


_zoomer = None


def update():
    """Run while a Blueslate theme is active."""
    global _zoomer
    theme = App.ParamGet("User parameter:BaseApp/Preferences/MainWindow").GetString("Theme", "")
    on = theme.startswith("Blueslate ")
    if on and not _zoomer:
        _zoomer = Zoomer(Gui.getMainWindow())
    elif not on and _zoomer:
        _zoomer.detach()
        _zoomer.deleteLater()
        _zoomer = None


def register():
    Gui.addCommand("Blueslate_ZoomSettings", ZoomSettings())
    Gui.addWorkbenchManipulator(MenuEntry())
    QtCore.QTimer.singleShot(0, update)
