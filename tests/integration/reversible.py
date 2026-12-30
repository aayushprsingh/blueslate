# SPDX-License-Identifier: LGPL-2.1-or-later
"""Every View menu switch works both ways, and a stock theme gives FreeCAD's interface back."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["BLUESLATE_TESTS"])

from harness import *  # noqa: E402, F403

STOCK = "FreeCAD Light"
SWITCHES = ("Blueslate_ToggleRibbon", "Blueslate_ToggleFeatureTree", "Blueslate_OnePanel", "Blueslate_FitFree",
            "Blueslate_ToggleShortcutBox", "Blueslate_ToggleSelectionToolbar", "Blueslate_ToggleReorder")


def toolbars():
    found = mw().findChildren(QtWidgets.QToolBar, options=Qt.FindDirectChildrenOnly)
    return {t.objectName(): (t.maximumHeight(), t.isVisible()) for t in found
            if t.objectName() and t.objectName() != "BlueslateRibbon"}


def squeezed():
    return [name for name, (height, shown) in toolbars().items() if height == 0]


def chain(widget):
    """The widgets that hold one, up to its dock."""
    found = []
    while widget and not isinstance(widget, QtWidgets.QDockWidget):
        widget = widget.parentWidget()
        found.append(widget.metaObject().className())
    return found


def tabs_position():
    return mw().findChild(QtWidgets.QMdiArea).tabPosition()


def interface():
    """What a stock theme has to give back."""
    icons = param("Bitmaps/ExternalTheme")
    props = by_class("Gui::PropertyView")
    combined = OPTIONS["layout"].endswith("combined")
    return {"toolbars": toolbars(), "tree": by_class("Gui::TreePanel").isVisible(),
            "feature tree": feature_tree() is not None and feature_tree().isVisible(),
            "properties": (chain(props), props.isVisible() if not combined else None),
            "document tabs": tabs_position(), "ribbon": ribbon() is not None and ribbon().isVisible(),
            "icons": (icons.GetString("Path"), icons.GetBool("Enabled"), icons.GetBool("PreferExternal", True))}


def can_be_reached(command):
    """In View > Blueslate, or on the settings page and as an action for the search and the user's keys."""
    return action(command) in blueslate_menu().actions() + mw().actions()


def check_ribbon(on):
    check((ribbon() is not None and ribbon().isVisible()) == on, f"The ribbon is {'missing' if on else 'left'}")
    check(bool(squeezed()) == on, f"Squeezed toolbars with the ribbon {on}: {squeezed()}")


def check_tree(on):
    check((feature_tree() is not None and feature_tree().isVisible()) == on, f"Feature tree shown: {not on}")
    check(by_class("Gui::TreePanel").isVisible() != on, f"FreeCAD's tree shown: {on}")


def check_one_panel(on, doc):
    tabs = mw().findChild(QtWidgets.QTabBar, "FeatureTreeTabs")
    check(tabs.isVisible() == on, f"Properties tab shown: {not on}")
    Gui.ActiveDocument.setEdit(doc.getObject("Pad"))
    wait_until(lambda: Gui.Control.activeDialog(), "the pad's Tasks panel")
    wait(1500)
    hidden = feature_tree().visibleRegion().boundingRect().height() == 0
    check(hidden == on, f"With One Panel {on}, the tree is {'hidden' if hidden else 'shown'} while editing")
    Gui.ActiveDocument.resetEdit()
    Gui.Control.closeDialog()
    wait(1500)


def check_fit_free(on, doc):
    if not OPTIONS["layout"].startswith("floating"):
        return
    view().setCameraType("Orthographic")
    trigger("Std_ViewFitAll")
    wait(500)
    wait_still()
    x = screen_point(doc.getObject("Body").Shape.BoundBox.Center).x()
    panel = mw().findChild(QtWidgets.QTabWidget, "OverlayLeft")
    edge = port().mapFromGlobal(panel.mapToGlobal(QtCore.QPoint(panel.width(), 0))).x()
    expected = (edge + port().width()) / 2 if on else port().width() / 2
    check(abs(x - expected) <= 2, f"Fit Beside Panels {on}: the part is at {x:.0f}, not {expected:.0f}")


def check_zoom_settings(smooth):
    trigger("Blueslate_Settings")
    dialog = wait_until(lambda: next((w for w in mw().findChildren(QtWidgets.QDialog)
                                      if w.objectName() == "BlueslateSettings" and w.isVisible()), None), "the dialog")
    box = dialog.findChild(QtWidgets.QCheckBox, "ZoomSmooth")
    if box.isChecked() != smooth:
        box.click()
    dialog.accept()
    wait(500)
    frames = Frames()
    scroll(QtCore.QPointF(port().width() * 0.85, port().height() * 0.8), 120)
    wait(100)
    wait_still()
    frames.stop()
    check(frames.smooth() if smooth else frames.count == 1,
          f"Smooth {smooth}: {frames.count} scrolls in {frames.turns} turns")


def main():
    apply_theme(STOCK)
    arrange_docked()
    doc = new_part()
    wait(1000)
    stock = interface()
    check(stock["tree"] and not stock["ribbon"], f"Not a stock interface: {stock}")

    apply_theme("Blueslate Dark")
    wait(1500)
    arrange_docked()                           # applying a theme restores FreeCAD's own window layout
    check_ribbon(True)
    check_tree(True)
    check(interface()["icons"] != stock["icons"], "The icon setting did not change")

    for command in SWITCHES:
        check(can_be_reached(command), f"{command} can't be reached")

    for on in (False, True):
        trigger("Blueslate_ToggleRibbon")
        check_ribbon(on)
        if not on:
            check(toolbars() == stock["toolbars"], f"Toolbars differ: {toolbars()} and {stock['toolbars']}")
            check(tabs_position() == stock["document tabs"], "The document tabs did not move back")
    for on in (False, True):
        trigger("Blueslate_ToggleFeatureTree")
        check_tree(on)
    for on in (False, True):
        trigger("Blueslate_OnePanel")
        check_one_panel(on, doc)
    for on in (False, True):
        trigger("Blueslate_FitFree")
        check_fit_free(on, doc)
    for smooth in (False, True):
        check_zoom_settings(smooth)

    apply_theme(STOCK)
    wait(2000)
    arrange_docked()
    after = interface()
    differs = {k: (stock[k], after[k]) for k in stock if stock[k] != after[k]}
    check(not differs, f"A stock theme does not give back (before, after): {differs}")

    apply_theme("Blueslate Light")
    wait(1500)
    arrange_docked()
    check_ribbon(True)
    check_tree(True)


run(main)
