# SPDX-License-Identifier: LGPL-2.1-or-later
"""A body or variable set stays in the tree when a drawing, link, binder or expression refers to it."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403


def tops():
    """Names of the rows directly under the document, and under its Equations folder."""
    root = feature_tree().topLevelItem(0)
    found = [root.child(i) for i in range(root.childCount())]
    found += [f.child(i) for f in found if f.data(0, KIND) == "folder" for i in range(f.childCount())]
    return {i.data(0, NAME) for i in found}


def names():
    return {r.data(0, NAME) for r in rows()}


def main():
    doc = new_part()
    row_of("Pad")
    sizes = doc.addObject("App::VarSet", "Sizes")
    sizes.addProperty("App::PropertyLength", "Height", "Sizes")
    sizes.Height = 12
    doc.recompute()
    wait(500)
    check({"Body", "Sizes"} <= tops(), f"Before anything refers to them: {tops()}")

    doc.Pad.setExpression("Length", "Sizes.Height")
    doc.recompute()
    wait(500)
    check("Sizes" in tops(), "The variable set vanished when an expression used it")

    page = doc.addObject("TechDraw::DrawPage", "Page")
    page.Template = doc.addObject("TechDraw::DrawSVGTemplate", "Template")
    page.Template.Template = App.getResourceDir() + "Mod/TechDraw/Templates/ISO/A4_Landscape_blank.svg"
    view = doc.addObject("TechDraw::DrawViewPart", "View")
    page.addView(view)
    view.Source = [doc.Body]
    doc.recompute()
    wait(800)
    check({"Body", "Page"} <= tops(), f"With a drawing of the body: {tops()}")
    check({"Pad", "Pocket", "Fillet"} <= names(), f"Features with a drawing of the body: {names()}")
    check("View" in names() and "View" not in tops(), "The drawing view is not inside its page")

    link = doc.addObject("App::Link", "Link")
    link.LinkedObject = doc.Body
    doc.recompute()
    wait(500)
    check({"Body", "Link"} <= tops(), f"With a link to the body: {tops()}")

    other = doc.addObject("PartDesign::Body", "Other")
    binder = other.newObject("PartDesign::SubShapeBinder", "Binder")
    binder.Support = [(doc.Body, ("Face1",))]
    doc.recompute()
    wait(500)
    check({"Body", "Other"} <= tops(), f"With a binder in another body: {tops()}")
    check("Binder" not in tops(), "The binder is not inside its body")

    part = doc.addObject("App::Part", "Part")
    part.addObject(other)
    doc.recompute()
    wait(500)
    check("Part" in tops() and "Other" not in tops() and "Other" in names(), f"A body inside a part: {tops()}")


run(main)
