# SPDX-License-Identifier: LGPL-2.1-or-later
"""The tree sits where FreeCAD's tree was, in every panel layout, and stays fast."""
import os
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403


def main():
    where, panels = OPTIONS["layout"].split("-")
    name = "Model" if panels == "combined" else "Tree view"
    arrange_docked()
    new_part()
    row_of("Pad")
    tree, home = feature_tree(), dock(name)
    check(home is not None, f"There is no {name} panel")
    check(home.isAncestorOf(tree), f"The tree is not in the {name} panel")
    check(tree.isVisible() and tree.width() > 150 and tree.height() > 150,
          f"The tree is not usable: {tree.isVisible()} {tree.width()}x{tree.height()}")
    check(not by_class("Gui::TreePanel").isVisible(), "FreeCAD's own tree still shows")
    parent = tree
    while parent and parent.metaObject().className() != "Gui::OverlayTabWidget":
        parent = parent.parentWidget()
    check((parent is not None) == (where == "floating"), f"The panel is not {where}")

    doc = new_document("Many")
    for i in range(500):
        doc.addObject("Part::Box", f"Box{i}").Placement.Base.x = i * 12
    doc.recompute()
    row_of("Box499")
    wait(1000)
    panel = tree.parentWidget()
    while not hasattr(panel, "rebuild"):
        panel = panel.parentWidget()
    start = time.perf_counter()
    panel.rebuild()
    took = time.perf_counter() - start
    check(sum(1 for r in rows() if r.data(0, NAME).startswith("Box")) == 500, "Not all objects are listed")
    check(took < 0.5, f"Rebuilding 500 objects took {took:.2f} s")
    print(f"500 objects rebuilt in {took * 1000:.0f} ms")


run(main)
