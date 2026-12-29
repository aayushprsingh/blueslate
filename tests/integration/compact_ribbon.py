# SPDX-License-Identifier: LGPL-2.1-or-later
"""The compact ribbon still reaches every command of the wide one, in every workbench, and fits the window."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403
from checks import check_no_overflow, choose_compact, groups, is_compact, shown_groups, tab_bar  # noqa: E402

WORKBENCHES = ("PartDesign", "Part", "Draft", "BIM", "TechDraw", "CAM", "Assembly", "Fem", "Spreadsheet", "Mesh")


def flat(actions):
    for a in actions:
        if a.menu():
            yield from flat(a.menu().actions())
        elif not a.isSeparator():
            yield a.text().replace("&", "")


def reachable():
    """The names of all commands that visible buttons run or list."""
    found = set()
    for group in shown_groups():
        for b in group.findChildren(QtWidgets.QToolButton):
            if not b.isVisible():
                continue
            if b.menu():                       # a drop-down's own name is not a command
                b.menu().aboutToShow.emit()
                found |= set(flat(b.menu().actions()))
            else:
                found.add(b.action.text().replace("&", ""))
    return found


def check_reach(where):
    resize_window()
    check(not is_compact(), f"{where}: compact in a wide window")
    wide, tall = reachable(), ribbon().height()
    resize_window(760, 900)
    check(is_compact(), f"{where}: not compact at 760 px")
    check(groups().height() <= 40 and ribbon().height() < tall - 40, f"{where}: {ribbon().height()} px high")
    rows = {b.mapTo(groups(), QtCore.QPoint(0, 0)).y() for b in groups().findChildren(QtWidgets.QToolButton)
            if b.isVisible()}
    check(max(rows) - min(rows) < 8, f"{where}: more than one row: {sorted(rows)}")
    right = max(g.geometry().right() for g in shown_groups())
    check(right < groups().width(), f"{where}: the groups need {right + 1} px of {groups().width()}")
    check(tab_bar().isVisible(), f"{where}: no tabs")
    missing = wide - reachable()
    check(not missing, f"{where}: not reachable: {sorted(missing)}")
    shot(where)


def main():
    doc = new_part()
    arrange_docked()
    model = dock("Model")
    for name in WORKBENCHES:
        resize_window()
        workbench(name + "Workbench")
        check_reach(name)
    workbench("PartDesignWorkbench")
    resize_window()
    Gui.ActiveDocument.setEdit(doc.getObject("Sketch"))
    wait(1500)
    check_reach("sketch")
    Gui.ActiveDocument.resetEdit()
    wait(800)

    resize_window()
    before = model.width()
    choose_compact("Always")
    check(is_compact() and model.width() == before, f"A docked panel went from {before} to {model.width()} px")
    trigger("Blueslate_ToggleRibbon")          # off and on in compact mode
    trigger("Blueslate_ToggleRibbon")
    check(is_compact(), "The ribbon came back wide")
    choose_compact("Automatic")
    check(not is_compact(), "The ribbon stayed compact")
    check_no_overflow("wide again")


run(main)
