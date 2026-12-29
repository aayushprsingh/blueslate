# Blueslate: dark and light themes for FreeCAD 26.3

## Install
1. In FreeCAD's Python console run `App.getUserAppDataDir()` to find your user data folder.
2. Copy the `Blueslate` folder into its `Mod` folder (create `Mod` if it is missing).
3. Restart FreeCAD, then pick **Blueslate Dark** or **Blueslate Light** in Preferences > General > Theme.
4. Restart once more to load the matching icons. Changing theme later also needs a restart for the icons.

To remove it, choose another theme first, then delete the folder.

## Edit
- Interface colours: `Blueslate Dark/parameters/Blueslate Dark.yaml` (same for Light).
- 3D view, sketcher and editor colours: the `.cfg` file. Reapply the theme after editing it.
- Shapes and spacing: the "Blueslate" section at the end of `Blueslate.qss`.

## Ribbon
With a Blueslate theme active, a ribbon replaces the toolbars along the top edge. Tabs switch workbench, groups
mirror the workbench's own toolbars, and Ctrl+K searches commands.
- Switch it off or on: View > Ribbon.
- Hide a group: View > Toolbars, as usual. Toolbars moved to another edge stay as normal toolbars.
- Choose the tabs: Tools > Edit parameters > BaseApp/Preferences/Mod/Blueslate, text value `Tabs`, for example
  `PartDesignWorkbench,SketcherWorkbench,AssemblyWorkbench`.

## Feature tree
The Model panel shows features in build order, with each sketch inside the feature that uses it.
- Drag the blue bar to roll a body back or forward, or right-click a feature.
- `(-)` marks a sketch that is not fully constrained. Double-click edits, F2 renames, the eye shows or hides.
- FreeCAD's own tree: the button beside the filter, or View > Feature Tree.

## Zoom
Scrolling zooms smoothly, and zooming out drifts towards the view centre. Adjust or switch off both in
View > Zoom Settings. The size of each step is still FreeCAD's own: Preferences > Display > Navigation > Zoom step.

## Panels
- One Panel at a Time: a tool's Tasks panel replaces the tree while it is open, and properties are a tab of the tree.
  It applies to panels that share a side of the window.
- Fit Beside Panels: Fit All, Fit Selection and window resizing keep the model in the area that overlay panels leave free.
Both can be switched off in the View menu.

## Icons
The icon set follows the theme: `InitGui.py` points FreeCAD's external icon folder setting at the active
Blueslate theme and restores your previous setting when you choose another theme.
Qt's standard icons (dialog buttons, message boxes, Qt's file dialog toolbar) come from `blueslate_images`, set in
`Blueslate.qss`. Folder and file icons, and the desktop's own file dialog, are left to the desktop.
To keep FreeCAD's icons, delete the `icons` folder inside each theme folder.

If you delete this add-on while its theme is active, FreeCAD falls back to its own icons.

## Credits
- The Qt standard icons are original drawings.
- The other icons are recoloured copies of FreeCAD's own. Author and licence details remain in each SVG's metadata.
- `Blueslate.qss` extends FreeCAD's `FreeCAD.qss` (LGPL-2.1-or-later, see `LICENSE`).
- Palette values come from SolidCraft's built-in themes (MIT, see `LICENSE-MIT-palette`).
- Not affiliated with or endorsed by SolidCraft. None of its icons, logo or fonts are included.
