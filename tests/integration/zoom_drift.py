# SPDX-License-Identifier: LGPL-2.1-or-later
"""Zooming in keeps the point under the cursor. Zooming out moves it towards the view centre."""
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403

STEP = 0.1


def projected(point):
    """Where an orthographic camera draws a model point, in fractions of a pixel."""
    cam, rotation = camera(), view().getCameraOrientation()
    right, up = rotation.multVec(App.Vector(1, 0, 0)), rotation.multVec(App.Vector(0, 1, 0))
    offset = point - App.Vector(*cam["position"])
    scale = port().height() / cam["size"]
    return QtCore.QPointF(port().width() / 2 + offset.dot(right) * scale,
                          port().height() / 2 - offset.dot(up) * scale)


def distance(a, b):
    return math.hypot(a.x() - b.x(), a.y() - b.y())


def main():
    param("View").SetFloat("ZoomStep", STEP)
    arrange_docked()
    new_part()
    view().setCameraType("Orthographic")
    view().fitAll()
    wait(500)
    wait_still()
    check(port().width() > port().height(), "The view is not wider than tall")
    drift = param("Mod/Blueslate").GetInt("ZoomDrift", 30) / 100
    centre = QtCore.QPointF(port().width() / 2, port().height() / 2)
    for x, y in ((0.85, 0.8), (0.1, 0.15)):
        cursor = QtCore.QPointF(int(port().width() * x), int(port().height() * y))
        for delta, zooming in ((120, "in"), (-120, "out")):   # InvertZoom is on by default
            under = model_point(cursor)
            start = projected(under)
            check(distance(start, cursor) <= 1.5, f"The test reads the view wrongly: {start} for {cursor}")
            before = camera()
            scroll(cursor, delta)
            wait(100)
            wait_still()
            check((log_ratio(before, camera()) < 0) == (zooming == "in"), f"Did not zoom {zooming}")
            end = projected(under)
            if zooming == "in":
                moved = distance(start, end)
                check(moved <= 0.5, f"Zooming in moved the point under the cursor {moved:.2f} px")
                continue
            part = drift * (1 - math.exp(-STEP))
            expected = start - (start - centre) * part
            off = distance(end, expected)
            print(f"moved {distance(start, end):.1f} px, expected {distance(start, expected):.1f} px")
            check(distance(start, expected) > 8, "The cursor is too near the centre to tell")
            check(off <= 2, f"Zooming out: the point is {off:.1f} px from where drift should put it")


run(main)
