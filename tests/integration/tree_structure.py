# SPDX-License-Identifier: LGPL-2.1-or-later
"""Features are listed in build order, each sketch inside the feature that uses it."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403


def main():
    doc = new_part()
    pad = row_of("Pad")
    wait(500)
    root = feature_tree().topLevelItem(0)
    children = [root.child(i) for i in range(root.childCount())]
    check(root.text(0) == doc.Label, f"The first row is {root.text(0)!r}")
    order = [c.data(0, NAME) for c in children if c.data(0, KIND) in ("step", "object")]
    check(order == ["Pad", "Pocket", "Fillet"], f"Features in the order {order}")
    check(children[-1].data(0, KIND) == "bar", "The rollback bar is not after the last feature")
    for feature, sketch in (("Pad", "Sketch"), ("Pocket", "Sketch001")):
        item = row_of(feature)
        inside = [item.child(i).data(0, NAME) for i in range(item.childCount())]
        check(inside == [sketch], f"Under {feature}: {inside}")
    check(not pad.isHidden() and feature_tree().isVisible(), "The tree is not visible")

    loose, fixed = doc.getObject("Sketch"), doc.getObject("Sketch001")
    check(not loose.FullyConstrained and fixed.FullyConstrained, "The test sketches are not as expected")
    check(row_of("Sketch").text(0) == "(-) " + loose.Label, f"Under-constrained: {row_of('Sketch').text(0)!r}")
    check(row_of("Sketch001").text(0) == fixed.Label, f"Constrained: {row_of('Sketch001').text(0)!r}")


run(main)
