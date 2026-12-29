# Roadmap

Improvements under consideration, in suggested order. Nothing here is promised or scheduled. What annoys people in real use
comes before this list.

Size: **S** is hours, **M** is a few days, **L** is longer.

## Next

### 1. Theme colours for previews (S)

While a tool such as Pad is open, FreeCAD draws its preview in bright green, which clashes with the theme.

- Use accent blue for added material, coral for removed material, and matching colours for common and dress-up previews.
- FreeCAD reads these from theme parameters: `PreviewAdditiveColor`, `PreviewSubtractiveColor`, `PreviewCommonColor` and
  `PreviewDressUpColor`. They go in both YAML files, so no code is needed.
- **Done when** Pad, Pocket, a boolean and Fillet are easy to tell apart, and errors still stand out, in both themes.

### 2. Shortcut box (M)

Reaching the ribbon takes long pointer moves, above all on a touchpad.

- Pressing `Shift+S` opens a small palette of commands at the pointer, like the `S` key in SolidWorks.
- The commands depend on what is open: sketch, part or assembly. The user can change them.
- `S` is taken by FreeCAD (symmetric constraint, slider joint, and shortcuts such as `S, B`). `Shift+S` is free.
- **Done when** it opens and closes with the keyboard alone, never covers its own pointer position, and runs each command once.
- **Open question:** which 8 to 10 commands belong in each set.

### 3. Compact mode for narrow windows (M)

Panels keep their width when the window shrinks. In one test, a half-width window left only 192 px for the model.

- Below about 1,100 px, show the ribbon as one row of icons and narrow the floating panels.
- Restore the user's own sizes when the window grows again.
- **Done when** a 760 px window leaves at least half its width to the model, and going back changes nothing.

## Later

### 4. Selection toolbar (M)

Click a face or an edge and get the usual next steps beside it: New Sketch, Pad, Pocket, Fillet, Normal To.

- It must not cover the selection, take keyboard focus, or appear while a tool is open.

### 5. Reorder features by dragging (L)

The feature tree can roll back but can't change the order of features.

- Refuse a move that puts a feature before something it needs, and say why.
- One undo step restores the old order. Test it well, because a mistake here changes the user's model.

### 6. Navigation cube in the theme's style (S)

The cube only takes its base colour from the theme.

- FreeCAD also has settings for its text colour, highlight, border, font, size and opacity. Set them in both themes.

### 7. Hand-drawn icons for the most used tools (L)

The icons are recoloured, so they keep FreeCAD's shapes.

- Draw 20 to 30 original icons for the commands used most. Don't copy those of other products.

### 8. One settings page (M)

The View menu has five Blueslate entries, and more features would add more.

- Put all options on one page, and keep only the switches people use often in the menu.

### 9. Sketch view (S)

Look straight at the sketch when it opens, and go back to the earlier view when it closes.

- FreeCAD already has sketch settings for this, such as `RestoreCamera`. Check what is missing before building anything.

## Project

- **Setup:** build scripts, automated tests, GitHub checks, complete package metadata, and icons that load from a folder with
  any name.
- **Add-on catalogue:** submit Blueslate to FreeCAD's catalogue once the setup is done.
- **FreeCAD 27.1:** rebuild the stylesheet from the new version and rerun every test before saying it is supported.
- **Windows, macOS and touchpads:** none has been tested yet. Help is welcome.
- **Report a crash to FreeCAD:** calling `isActive()` on every command crashes 26.3. Find which command does it first.

## Decided against

- **History timeline** along the bottom, as in Fusion: the rollback bar in the feature tree covers most of it.
- **Icons from SolidCraft:** its licence needs written permission for use in another program.
- **Restyling the desktop's own file dialog:** an add-on can't do that.