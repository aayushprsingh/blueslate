# SPDX-License-Identifier: LGPL-2.1-or-later
"""A tool shows its panel at a collapsed side, and View > Panels opens it."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403
from checks import (Paints, check_collapsed, check_open, fold_buttons, part_with_panels, press,  # noqa: E402
                    tasks_height, tree_height)

FLOATING = OPTIONS["layout"].startswith("floating")


def end_tool(how):
    if how == "Escape":
        press(Qt.Key_Escape)
    else:
        box = next(b for b in dock("Tasks").findChildren(QtWidgets.QDialogButtonBox) if b.isVisible())
        click(box.button(getattr(QtWidgets.QDialogButtonBox, how)))
    wait_until(lambda: not Gui.Control.activeDialog(), f"{how} to close the tool")
    wait(1000)


def check_tool(doc, name, opened, how):
    when = f"{name}, {'open' if opened else 'collapsed'}, {how}"
    if opened:
        click(fold_buttons()[0])
        wait(400)
    paints = Paints()
    Gui.ActiveDocument.setEdit(doc.getObject(name))
    wait_until(lambda: Gui.Control.activeDialog(), "the Tasks panel")
    wait(1300)
    check(tasks_height() > 200, f"{when}: {tasks_height()} px of Tasks are visible")
    drawn = paints.stop()
    check(tree_height() == 0, f"{when}: the tree is visible")
    check(opened or drawn == 0, f"{when}: the tree flashed")
    check(not fold_buttons(), f"{when}: there is a button beside a tool")
    if how == "Ok":
        shot("tool")
    if how == "Close":
        Gui.ActiveDocument.resetEdit()
        Gui.Control.closeDialog()
        wait(1000)
    else:
        end_tool(how)
    check_open(when, button=True) if opened else check_collapsed(when)
    if opened:
        click(fold_buttons()[0])
        wait(400)


def check_tools(doc):
    for opened in (False, True):
        for how in ("Ok", "Cancel", "Escape"):
            check_tool(doc, "Pad", opened, how)
        check_tool(doc, "Sketch", opened, "Close")
    trigger("Blueslate_OnePanel")              # off: the panels share the place
    wait(500)
    check_collapsed("without One Panel at a Time")
    Gui.ActiveDocument.setEdit(doc.getObject("Pad"))
    wait(1500)
    check(tasks_height() > 100, "Without One Panel at a Time there is no Tasks panel")
    end_tool("Cancel")
    check_collapsed("without One Panel at a Time, after a tool")
    trigger("Blueslate_OnePanel")
    wait(500)
    check_collapsed("with One Panel at a Time again")


def tree_dock():
    return dock("Model" if OPTIONS["layout"].endswith("combined") else "Tree view")


def check_panels_menu():
    """View > Panels opens collapsed panels, and what the user hides there stays hidden."""
    tree_dock().toggleViewAction().trigger()
    wait(800)
    check_open("opened in View > Panels", button=True)
    click(fold_buttons()[0])
    wait(400)
    check_collapsed("after View > Panels")
    if FLOATING:
        return
    resize_window()
    tree_dock().toggleViewAction().trigger()
    wait(400)
    for width in (760, 1400):
        resize_window(width, 900)
        check(tree_height() == 0, f"At {width} px a panel came back that the user hid")
        check(not fold_buttons(), f"At {width} px there is a button for no panels")
    tree_dock().toggleViewAction().trigger()
    wait(400)
    check_open("shown by the user")
    resize_window(760, 900)


def main():
    doc = part_with_panels()
    resize_window(760, 900)
    check_collapsed("at 760 px")
    check_tools(doc)
    check_panels_menu()
    resize_window()
    check_open("wide again")


run(main)
