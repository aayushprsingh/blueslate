# SPDX-License-Identifier: LGPL-2.1-or-later
"""Command search lists the entries of a command group by name, and runs the one that was picked."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403
from checks import search  # noqa: E402

PICK = [Qt.Key_Down, Qt.Key_Return]


def rows():
    field = ribbon().findChild(QtWidgets.QLineEdit, "RibbonSearch")
    field.reload()
    return [field.model.item(i).text() for i in range(field.model.rowCount())]


def ticked(group):
    return [a.text().replace("&", "") for a in Gui.Command.get(group).getAction() if a.isChecked()]


def check_choice(title, group, names):
    for name in names:
        search(f"{title}: {name}", PICK)
        check(ticked(group) == [name], f"{title}: ticked {ticked(group)}, not {name}")


def main():
    doc = new_part()
    wait(800)
    check_choice("Draw Style", "Std_DrawStyle", ("Points", "Wireframe", "As Is"))
    # FreeCAD has another command called Transform, which must not hide this one
    check_choice("Edit Mode", "Std_UserEditMode", ("Cutting", "Transform", "Default"))

    view().setActiveObject("pdbody", doc.Body)   # a tool from a dropdown, not the first one
    search("Additive Cylinder", PICK)
    made = [o.TypeId for o in doc.Objects if o.TypeId.startswith("PartDesign::Additive")]
    check(made == ["PartDesign::AdditiveCylinder"], f"The search made {made}")
    Gui.Control.closeDialog()
    Gui.ActiveDocument.resetEdit()
    wait(800)

    found = rows()
    for title in ("Draw Style", "Edit Mode", "Workbench"):
        check(title + "   (Std)" not in found, f"The search still lists {title} itself")
    check(not [r for r in found if r.startswith("Workbench: ")], "The search lists the workbenches twice")
    # an entry that is also a command of its own is there once
    undocked = [r for r in found if "Undocked" in r]
    check(len(undocked) == 1, f"Undocked: {undocked}")

    workbench("DraftWorkbench")
    found = rows()
    for name in ("Polar Array", "Circular Array"):
        entries = [r for r in found if r.split("   ")[0].split(": ")[-1] == name]
        check(len(entries) == 1, f"{name}: {entries}")
    check("Arc   (Draft)" in found, "Arc is not listed")      # it is in Arc Tools and in the Drafting menu
    styles = [r.split(": ")[1].split("   ")[0] for r in found if r.startswith("Draw Style: ")]
    check(styles[:3] == ["As Is", "Points", "Wireframe"], f"Not in the order of the menu: {styles}")


run(main)
