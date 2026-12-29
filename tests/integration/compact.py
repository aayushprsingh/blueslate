# SPDX-License-Identifier: LGPL-2.1-or-later
"""In a narrow window floating panels give way to the model, and get the user's own widths back afterwards."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403
from checks import choose_compact, drag_edge, is_compact, panel, saved_width  # noqa: E402

OWN = OPTIONS["width"]


def edge():
    return port().mapFromGlobal(panel().mapToGlobal(QtCore.QPoint(panel().width(), 0))).x()


def check_wide(when):
    check(not is_compact(), f"{when}: the ribbon is compact")
    check(saved_width() == OWN and panel().width() == OWN,
          f"{when}: the panel is {panel().width()} px, saved as {saved_width()}, not {OWN}")


def check_narrow(when):
    check(is_compact(), f"{when}: the ribbon is not compact")
    check(210 <= panel().width() < OWN, f"{when}: the panel is {panel().width()} px")
    free = port().width() - edge()
    check(free >= port().width() / 2, f"{when}: {free} of {port().width()} px are free")


def check_centred(when, doc):
    """The same rule as in fit_panels: the part is in the middle of the free area."""
    wait(900)
    wait_still()
    centre = screen_point(doc.getObject("Body").Shape.BoundBox.Center)
    off = centre - QtCore.QPointF((edge() + port().width()) / 2, port().height() / 2)
    check(abs(off.x()) <= 2 and abs(off.y()) <= 2, f"{when}: the part is {off.x():.1f}, {off.y():.1f} px off")


def check_limits():
    """On below 1,100 px, off above 1,160 px, and unchanged in between."""
    for width, wanted in ((1130, False), (1101, False), (1099, True), (1130, True), (1159, True), (1161, False)):
        resize_window(width, 900)
        check(mw().width() == width, f"The window is {mw().width()} px wide, not {width}")
        check(is_compact() == wanted, f"At {width} px the ribbon is {'wide' if wanted else 'compact'}")


def check_drag():
    """A width dragged in compact mode stays until compact mode ends."""
    resize_window(760, 900)
    drag_edge(300)
    resize_window(900, 900)
    resize_window(700, 900)
    wait(700)
    check(saved_width() == 300, f"Compact mode changed the dragged width to {saved_width()}")
    resize_window()
    check_wide("after a drag in compact mode")
    drag_edge(400)                             # in a wide window it is the user's new width
    resize_window(760, 900)
    check(saved_width() < 400, "The panel did not get narrower after a drag in a wide window")
    resize_window()
    check(saved_width() == 400, f"The new width of 400 came back as {saved_width()}")
    drag_edge(OWN)


def check_choices(doc):
    menu = next(a.menu() for a in mw().menuBar().actions() if a.text() == "&View")
    menu.aboutToShow.emit()
    entry = next((a.menu() for a in menu.actions() if a.menu() and "Compact" in a.text()), None)
    check(entry is not None, "Compact Mode is not a submenu of the View menu")
    check([a.text() for a in entry.actions()] == ["Automatic", "Always", "Never"], "The menu has other choices")
    trigger("Std_ViewFitAll")
    choose_compact("Always")
    choose_compact("Always")                   # again: it stays ticked
    check(is_compact(), "Always: the ribbon is wide in a wide window")
    check_centred("Always", doc)
    choose_compact("Never")
    check_wide("Never")
    resize_window(760, 900)
    check(not is_compact() and saved_width() == OWN, "Never: compact in a narrow window")
    choose_compact("Automatic")
    check_narrow("Automatic")
    resize_window()
    check_wide("Automatic")


def check_tool(doc):
    """A tool's panel is compact too, and closing it changes nothing."""
    resize_window(760, 900)
    before = saved_width()
    Gui.ActiveDocument.setEdit(doc.getObject("Pad"))
    wait_until(lambda: Gui.Control.activeDialog(), "the pad's Tasks panel")
    wait(1200)
    check_narrow("with a tool open")
    shot("tool")
    Gui.ActiveDocument.resetEdit()
    Gui.Control.closeDialog()
    wait(1000)
    check(saved_width() == before, f"A tool changed the width from {before} to {saved_width()}")
    resize_window()


def check_without_ribbon(doc):
    """Only the panel changes then, and the view keeps its size."""
    choose_compact("Never")
    resize_window(900, 900)
    trigger("Blueslate_ToggleRibbon")
    trigger("Std_ViewFitAll")
    check_centred("no ribbon", doc)
    choose_compact("Always")
    check(saved_width() < OWN, "Always, no ribbon: the panel is still wide")
    check_centred("Always, no ribbon", doc)
    choose_compact("Never")
    check(saved_width() == OWN, f"Never, no ribbon: the panel is {saved_width()} px")
    check_centred("Never, no ribbon", doc)
    trigger("Blueslate_ToggleRibbon")
    choose_compact("Automatic")
    resize_window()
    check_wide("with the ribbon back")


def main():
    doc = new_part()
    view().setCameraType("Orthographic")
    wait(800)
    check_wide("at the start")
    trigger("Std_ViewFitAll")
    check_centred("wide", doc)
    shot("wide")
    resize_window(760, 900)
    check_narrow("at 760 px")
    check_centred("at 760 px", doc)
    shot("narrow")
    resize_window()
    check_centred("wide again", doc)
    for _ in range(10):
        resize_window(760, 900)
        resize_window()
    check_wide("after ten times")
    check_centred("after ten times", doc)
    check_limits()
    resize_window()
    check_drag()
    check_choices(doc)
    check_tool(doc)
    check_without_ribbon(doc)

    resize_window(760, 900)
    apply_theme("FreeCAD Light")
    wait(1000)
    check(saved_width() == OWN, f"A stock theme left the panel at {saved_width()} px")
    check(not param("Mod/Blueslate").GetInt("CompactOverlayLeft"), "The stored width was left behind")


run(main)
