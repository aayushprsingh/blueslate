# SPDX-License-Identifier: LGPL-2.1-or-later
"""Fit All and window resizing keep the part in the middle of what a floating panel leaves free."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403


def panel_edge():
    """The right edge of the panel floating at the left, in the viewport's pixels."""
    panel = mw().findChild(QtWidgets.QTabWidget, "OverlayLeft")
    check(panel is not None and panel.isVisible(), "No panel floats at the left")
    return port().mapFromGlobal(panel.mapToGlobal(QtCore.QPoint(panel.width(), 0))).x()


def check_fit(when, body):
    wait(900)
    wait_still()
    box = body.Shape.BoundBox
    edge = panel_edge()
    check(50 < edge < port().width() - 100, f"{when}: the panel ends at {edge} of {port().width()}")
    centre = screen_point(box.Center)
    free = QtCore.QPointF((edge + port().width()) / 2, port().height() / 2)
    off = centre - free
    check(abs(off.x()) <= 2 and abs(off.y()) <= 2,
          f"{when}: the part's centre is {off.x():.1f}, {off.y():.1f} px from the free area's")
    corners = [screen_point(box.getPoint(i)) for i in range(8)]
    left, right = min(c.x() for c in corners), max(c.x() for c in corners)
    check(left > edge, f"{when}: the panel covers the part ({left:.0f} < {edge})")
    check(right < port().width(), f"{when}: the part leaves the view")
    shot(when.replace(" ", "-"))


def check_busy(body):
    """On a busy computer a resize can settle while the view still glides from the one before."""
    import blueslate_panels
    resize_window(1400, 900)
    wait_still()
    mw().setGeometry(0, 0, 760, 900)
    wait_until(lambda: blueslate_panels._panels.glide, "the view to glide")
    mw().setGeometry(0, 0, 1400, 900)
    wait_for = QtCore.QElapsedTimer()
    wait_for.start()
    while port() not in blueslate_panels._panels.resizing and wait_for.elapsed() < 2000:
        QtWidgets.QApplication.processEvents()
    check(blueslate_panels._panels.glide, "The view stopped before the second resize")
    QtCore.QThread.msleep(300)                 # longer than a resize takes to settle
    check_fit("after a busy resize", body)


def main():
    doc = new_part()
    body = doc.getObject("Body")
    view().setCameraType("Orthographic")
    wait(1000)

    view().fitAll()                            # off-centre first, so that Fit All has work to do
    wait(300)
    trigger("Std_ViewFitAll")
    check_fit("after Fit All", body)

    resize_window(760, 900)
    check(mw().width() <= 760, f"The window is {mw().width()} px wide")
    check_fit("at 760 px", body)
    resize_window(1400, 900)
    check_fit("restored", body)
    check_busy(body)

    resize_window(700, 1050)
    check(port().height() > port().width(), f"The view is {port().width()}x{port().height()}, not tall")
    check_fit("in a tall view", body)
    trigger("Std_ViewFitAll")
    check_fit("after Fit All in a tall view", body)


run(main)
