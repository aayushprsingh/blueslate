# SPDX-License-Identifier: LGPL-2.1-or-later
"""One wheel click zooms by FreeCAD's own step, in every view and with smooth zoom on or off."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403

STEP = 0.1


class Pace(Frames):
    """Also counts the turns of a timer as fast as the zoom's own, from the first scroll to the last."""

    def __init__(self):
        super().__init__()
        self.ticks = self.turns = 0
        self.timer = QtCore.QTimer(self, interval=8)
        self.timer.setTimerType(Qt.PreciseTimer)
        self.timer.timeout.connect(self.tick)
        self.timer.start()

    def tick(self):
        self.ticks += 1

    def eventFilter(self, widget, event):
        if event.type() == QtCore.QEvent.Wheel:
            if not self.count:
                self.ticks = 0
            self.turns = self.ticks
        return super().eventFilter(widget, event)

    def stop(self):
        self.timer.stop()
        super().stop()


def one_click(where, delta):
    """Scroll one notch over empty space and check how far the camera went."""
    view().fitAll()
    wait(300)
    wait_still()
    frames = Pace()
    before = camera()
    scroll(QtCore.QPointF(port().width() * 0.85, port().height() * 0.8), delta)
    wait(100)
    wait_still()
    frames.stop()
    ratio = log_ratio(before, camera())
    zooms_in = (delta > 0) == param("View").GetBool("InvertZoom", True)
    expected = -STEP if zooms_in else STEP
    check(abs(ratio - expected) < 0.001, f"{where}: ln(ratio) is {ratio:.5f}, expected {expected}")
    if param("Mod/Blueslate").GetBool("ZoomSmooth", True):
        # A busy computer holds up every timer, so fewer than 5 frames are right only if this one was late as well.
        # The two aren't in step, so allow one turn of difference.
        check(frames.count >= min(5, frames.turns), f"{where}: {frames.count} frames in {frames.turns} turns")
    else:
        check(frames.count == 1, f"{where}: {frames.count} scrolls with smooth zoom off")


def every_case(where):
    for smooth in (True, False):
        param("Mod/Blueslate").SetBool("ZoomSmooth", smooth)
        for inverted in (True, False):
            param("View").SetBool("InvertZoom", inverted)
            wait(300)                          # the navigation style reads the change
            for delta in (120, -120):
                one_click(f"{where}, smooth {smooth}, inverted {inverted}, delta {delta}", delta)
    param("View").SetBool("InvertZoom", True)
    param("Mod/Blueslate").SetBool("ZoomSmooth", True)


def main():
    param("View").SetFloat("ZoomStep", STEP)
    arrange_docked()
    doc = new_part()
    for projection in ("Orthographic", "Perspective"):
        view().setCameraType(projection)
        wait(500)
        check(camera()["ortho"] == (projection == "Orthographic"), f"The view is not {projection}")
        every_case(projection)

    view().setCameraType("Orthographic")
    wait(300)
    Gui.ActiveDocument.setEdit(doc.getObject("Sketch001"))
    wait(2000)
    check(Gui.ActiveDocument.getInEdit() is not None, "The sketch is not open")
    every_case("In a sketch")
    Gui.ActiveDocument.resetEdit()
    Gui.Control.closeDialog()


run(main)
