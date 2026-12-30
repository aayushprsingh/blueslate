# SPDX-License-Identifier: LGPL-2.1-or-later
"""The ribbon follows FreeCAD's toolbar icon size, and stays as it was at the medium size."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403


SIZES = {16: (13, 19), 24: (20, 28), 32: (27, 37), 48: (40, 56)}


def icons():
    return {b.iconSize().width() for b in ribbon().findChildren(QtWidgets.QToolButton)
            if b.isVisible() and b.objectName() in ("RibbonSmall", "RibbonLarge")}


def set_size(size):
    param("General").SetInt("ToolbarIconSize", size)
    mw().setIconSize(QtCore.QSize(size, size))
    wait(800)


def main():
    new_part()
    heights = []
    for size, expected in SIZES.items():
        set_size(size)
        check(icons() == set(expected), f"At {size} px the ribbon has {icons()}, not {expected}")
        for b in ribbon().findChildren(QtWidgets.QToolButton):
            if b.isVisible() and b.objectName() == "RibbonSmall":
                check(b.height() >= b.iconSize().height(), f"At {size} px a small button cuts its icon")
        check(ribbon().width() <= mw().width(), f"At {size} px the ribbon is wider than the window")
        heights.append(ribbon().height())
        shot(f"icons-{size}")
    check(heights == sorted(heights) and heights[0] < heights[-1], f"Heights of the ribbon: {heights}")
    resize_window(1280, 440)                   # the groups open over the view
    drop = mw().findChild(QtWidgets.QFrame, "RibbonDrop")
    tabs = ribbon().findChild(QtWidgets.QTabBar, "RibbonTabs")
    for size, (small, _) in SIZES.items():
        set_size(size)
        click(tabs, tabs.tabRect(tabs.currentIndex()).center())
        wait(300)
        buttons = [b for b in drop.findChildren(QtWidgets.QToolButton) if b.isVisible()]
        check(buttons and {b.iconSize().width() for b in buttons} == {small}, f"Low at {size} px: other icon sizes")
        check(all(small <= b.height() <= drop.height() for b in buttons), f"Low at {size} px: a button is cut")
        shot(f"low-{size}")
        QTest.keyClick(mw().windowHandle(), Qt.Key_Escape)
        wait(200)
        check(not drop.isVisible(), "The groups stay open")
    resize_window()
    set_size(24)
    check(ribbon().height() == heights[1], "The medium size did not come back")


run(main)
