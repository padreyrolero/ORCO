---
name: Hexmapa
description: Aethelgard hex-map editor built as the d30 Hex Crawl Worksheet turned into an instrument.
colors:
  cool-paper: "#EDF0EF"
  paper-shade: "#E3E8E8"
  sheet: "#FAFBFA"
  field-white: "#FFFFFF"
  graphite: "#1A1D20"
  graphite-soft: "#59626A"
  dropout-teal: "#3F767C"
  dropout-teal-pale: "#9FC3C7"
  rule: "#B9CACC"
  rule-faint: "#DCE5E6"
  vermilion: "#C33B24"
  vermilion-deep: "#A32F1B"
  survey-green: "#2E6B57"
  fog-ground: "#DCE3E3"
  river-blue: "#7FB1CC"
  river-edge: "#2D6383"
typography:
  wordmark:
    fontFamily: "Archivo, 'Helvetica Neue', Arial, sans-serif"
    fontSize: "15px"
    fontWeight: 800
    lineHeight: 1
    letterSpacing: "0.16em"
    fontVariation: "'wdth' 118"
  headline:
    fontFamily: "Archivo, 'Helvetica Neue', Arial, sans-serif"
    fontSize: "22px"
    fontWeight: 800
    lineHeight: 1
    letterSpacing: "0.04em"
    fontFeature: "'tnum'"
    fontVariation: "'wdth' 110"
  title:
    fontFamily: "Archivo, 'Helvetica Neue', Arial, sans-serif"
    fontSize: "18px"
    fontWeight: 700
    lineHeight: 1.15
  body:
    fontFamily: "Archivo, 'Helvetica Neue', Arial, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.4
    fontFeature: "'tnum'"
  body-small:
    fontFamily: "Archivo, 'Helvetica Neue', Arial, sans-serif"
    fontSize: "12.5px"
    fontWeight: 600
    lineHeight: 1.4
    fontFeature: "'tnum'"
  label:
    fontFamily: "Archivo, 'Helvetica Neue', Arial, sans-serif"
    fontSize: "10.5px"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "0.1em"
    fontVariation: "'wdth' 88"
  mono:
    fontFamily: "'JetBrains Mono', monospace"
    fontSize: "12.5px"
    fontWeight: 400
    lineHeight: 1.5
rounded:
  none: "0px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "10.5px"
  lg: "12.5px"
  xl: "18px"
components:
  button-action:
    backgroundColor: "{colors.vermilion}"
    textColor: "{colors.field-white}"
    typography: "{typography.body-small}"
    rounded: "{rounded.none}"
    padding: "9px 12.5px"
  button-action-hover:
    backgroundColor: "{colors.vermilion-deep}"
  button-cell:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.graphite}"
    typography: "{typography.body-small}"
    rounded: "{rounded.none}"
    padding: "9px 12.5px"
  button-cell-hover:
    backgroundColor: "{colors.cool-paper}"
  button-cell-pressed:
    backgroundColor: "{colors.graphite}"
    textColor: "{colors.sheet}"
  chip-layer:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.graphite-soft}"
    typography: "{typography.body-small}"
    rounded: "{rounded.none}"
    height: "28px"
    padding: "0 10.5px"
  chip-layer-on:
    backgroundColor: "{colors.graphite}"
    textColor: "{colors.sheet}"
  input-field:
    backgroundColor: "{colors.field-white}"
    textColor: "{colors.graphite}"
    typography: "{typography.body}"
    rounded: "{rounded.none}"
    padding: "6px 8px"
  rail-cell:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.graphite}"
    rounded: "{rounded.none}"
    width: "50px"
    height: "44px"
  form-strip:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.graphite}"
    height: "46px"
    padding: "0 14px"
  tooltip:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.graphite}"
    typography: "{typography.body-small}"
    rounded: "{rounded.none}"
    padding: "5px 10.5px"
---

# Design System: Hexmapa

## Overview

**Creative North Star: "The Hex Crawl Worksheet"**

Every hex is a record sheet. The app is a technical survey form made into an instrument: cool paper, graphite data ink, and form furniture (rules, labels, numbered fields, the hex grid itself) printed in a drop-out teal, the color a scanner or copier would ignore. Data is what the GM writes; furniture is what the form printed. One vermilion marks the selected hex and the single committing action. The map fills the window edge to edge; the chrome is ruled cells laid over it like the margins of a sheet.

Density is that of a working form: 14px body, 10.5px caps labels, 1px rules everywhere, square corners throughout. Figures are tabular so hex numbers, counts and distances line up. Map states are carried by fill and line, as on a printed key: fog is diagonal hatching, explored ground is a dotted contour, a described hex gets a double inner rule. Icons are Lucide line icons and mapping-key symbols drawn at one stroke weight. No raster assets ship; everything is CSS, inline SVG, or canvas.

The system refuses two things by construction: the dark studio-tool shell (everything sits on light paper) and the parchment fantasy skin (no textures, no scrolls, no aged color; the terrain palette is a pale survey tint, not an illustration).

**Key Characteristics:**
- Cool paper ground, graphite ink, drop-out teal furniture, one vermilion.
- 1px rules and square corners; no radius anywhere.
- Tiny caps labels in condensed Archivo over every field and cell.
- Tabular figures for all numbers.
- Map states by fill and line: hatch, dotted contour, double rule.
- Focusing a hex dims the rest of the map one step while the sheet fills.

## Colors

A cool, low-chroma paper-and-ink palette where hue is reserved for meaning: teal means "printed by the form", vermilion means "selected or commit".

### Primary
- **Survey Vermilion** (`vermilion`): the selected hex outline (2.5px plus a faint 1px halo ring), the selected hex number, the one strong action per surface (sheet header action, dialog commit), the frontier tool's dash-dot line and hover edge, the players'-view toggle checkmark fill, danger hover in menus, links in rendered Markdown, and text selection. **Vermilion Deep** (`vermilion-deep`) is its hover/pressed state only.

### Secondary
- **Drop-out Teal** (`dropout-teal`): all form furniture. Field labels, column heads, the numbered field boxes, keyboard letters on the rail, select carets, list markers, focus rings, the hex grid strokes on the map (at 18-42% alpha), the fog hatching, the dot grid of the empty sheet (16% alpha), and the hover hex number. **Pale Teal** (`dropout-teal-pale`) is the same furniture reversed out of graphite: key letters on a pressed rail cell or a highlighted menu row.

### Tertiary
- **Survey Green** (`survey-green`): the explored contour on the map and the "done" state of the mark-explored action. It means "visited", nothing else.
- **River Blue / River Edge** (`river-blue`, `river-edge`): rivers on the map, a light core stroked over a darker bank. Map ink only, never chrome.

### Neutral
- **Cool Paper** (`cool-paper`): the page and the map ground; also hover fill on cells, and the color of the focus-dim veil.
- **Paper Shade** (`paper-shade`): separators inside the tool rail.
- **Sheet** (`sheet`): every floating sheet: form strip, rail, hex sheet, legend, palette, tooltip, menu, dialogs.
- **Field White** (`field-white`): writable fields (inputs, selects, rendered Markdown box, checkboxes) so the place to write reads whiter than the sheet.
- **Graphite** (`graphite`): data ink; body text, map labels, roads, described double rule, borders of tooltip, menu and dialog, and the pressed state of any toggle (reversed fill).
- **Graphite Soft** (`graphite-soft`): secondary text: coordinates, hints, status, unpressed chips.
- **Rule** (`rule`) and **Rule Faint** (`rule-faint`): the two rule weights. Rule frames panels and fields; Rule Faint divides cells and rows inside them.
- **Fog Ground** (`fog-ground`): the flat fill of a fogged hex in the players' view, under the teal hatching.

### Terrain palette
Terrain fills live in the `TERRENOS` table in the script (ocean `#9FBDC9` through desert `#F1E5C3`; full list in the sidecar). They are pale survey tints, all close to the paper in lightness so graphite glyphs and labels read on every one. New terrains follow the same rule: light, desaturated, and distinct from vermilion and teal.

### Named Rules
**The Drop-out Rule.** Anything the form printed (labels, rules, grid, numbering, carets, hatching) is teal or a rule gray; anything the GM wrote is graphite. Never swap them.

**The One Vermilion Rule.** Vermilion marks the selection and the single committing action on a surface. One strong button per sheet or dialog; never a second vermilion fill beside it.

**The Pressed-Is-Graphite Rule.** A pressed toggle (rail tool, layer chip, palette swatch, tab) is a solid graphite cell with sheet-colored text. Selection on the map is vermilion; selection in the chrome is graphite.

## Typography

**Display Font:** Archivo variable (wdth 62-125, wght 300-800), with "Helvetica Neue", Arial fallback
**Body Font:** Archivo
**Label/Mono Font:** JetBrains Mono (400, 600), only for editing Markdown and inline code

**Character:** One grotesque stretched along its width axis: condensed for labels so tiny caps fit narrow cells, expanded for the wordmark and hex number so they read like stamped form numbers. Both families load from Google Fonts.

### Hierarchy
- **Wordmark** (800, 15px, wdth 118, tracking 0.16em, caps): HEXMAPA in the form strip only.
- **Headline** (800, 22px, wdth 110, tracking 0.04em): the four-digit hex number at the head of the sheet.
- **Title** (700, 18px, line-height 1.15): the hex name on the sheet. Dialog titles use 800 at 17px, wdth 110, caps.
- **Body** (400, 14px, line-height 1.4, tabular): fields, menus, tables, Markdown view (max 70ch).
- **Body Small** (600, 12.5px): chips, buttons, status, hints, tooltip body, readouts.
- **Label** (600, 10.5px, wdth 88, tracking 0.1em, caps, teal): every field label, cell label, column head and key letter.
- **Mono** (400, 12.5px, line-height 1.5): the Markdown textarea.

Map text on the canvas uses Archivo too: hex labels 700 scaled with zoom (min 10.5px) on a white 88% plate, region names 700 caps with a white halo, hex numbers 600 in teal (vermilion when selected).

### Named Rules
**The Tabular Rule.** All numerals are tabular (`font-variant-numeric: tabular-nums` on the body). Hex numbers, counts and distances must align in columns.

**The Width-Axis Rule.** Hierarchy comes from Archivo's width axis and weight, not from large sizes. Nothing in the chrome goes above 22px.

## Layout

The map canvas is fixed and full-bleed beneath everything. Chrome floats over it as ruled sheets:

- **Form strip** (46px high, top, full width): a single row of ruled cells, each a caps label over a value: wordmark, map, location breadcrumb, cursor readout, layer chips, players' view, save state (right-aligned, takes remaining width).
- **Tool rail** (50px wide, left, 10px inset below the strip): stacked 44px cells with a key letter in the bottom-right corner; a 6px paper-shade bar separates edit tools from navigation.
- **Hex sheet** (right, max 400px, 10px inset, from strip to 12px above the bottom): sticky head row (number | title | close), action row, then numbered fields 1-8.
- **Scale and key block** (284px, bottom-left beside the rail, scrolls when taller than the viewport): two independently collapsible sections. *Escala*: hex size, scale bar (equivalence on its own line), zoom levels. *Clave del mapa*: the terrains present in the open map (most frequent first, players' view counts only unfogged hexes) as miniature hex samples, then the states and lines (fog, explored, described, has region, frontier, river, road, trail; the GM-only ones hidden in players' view), in two columns of 28×24 samples with 12.5px names that wrap.

Spacing steps are 4, 8, 10.5, 12.5 and 18px; cells pad 10.5-12.5px horizontally, dialogs 18px. Breakpoints: below 1380px (1560px with the surroundings chip) layer chips drop their words; below 1100px the cursor readout goes; below 820px the strip compresses to icons; below 700px the rail becomes a horizontal bar at the bottom center, the sheet a bottom panel at 58vh, and the legend hides.

**Players' view** (`body.mesa`, key J) is a layout state, not a theme: it strips the instrument chrome (rail, readout, status, layer chips, palette, hex sheet), leaving map, wordmark, map selector and location, and the map hides fogged terrain under flat fog ground with hatching.

## Elevation & Depth

Mostly flat and ruled: depth is said by a 1px border first. Floating sheets that sit over the map (rail, palette, legend, hex sheet, tooltip, menu) carry one soft ambient shadow so they lift off the busy terrain; dialogs carry a deeper one over a graphite 38% backdrop. The form strip has no shadow, only a bottom rule. On the map itself depth is a veil, not a shadow: the focus dim paints cool paper at 52% over everything except the focused hex.

### Shadow Vocabulary
- **Sheet over map** (`box-shadow: 0 8px 24px -6px rgba(26,29,32,.22), 0 2px 6px -2px rgba(26,29,32,.12)`): every floating panel over the canvas.
- **Dialog** (`box-shadow: 0 24px 60px -12.5px rgba(26,29,32,.45)`): modal dialogs only.

### Named Rules
**The Rule-Before-Shadow Rule.** A surface is defined by its 1px rule. The shadow exists only to separate a sheet from the map beneath; never use it inside a sheet or on a cell.

## Shapes

Square corners everywhere (0px radius), including inputs, checkboxes, chips, dialogs and the tooltip. Form language is the ruled cell: adjacent cells share 1px rules instead of gaps (the rail, the action row, tabs with collapsed borders, the palette grid, dialog footers). Hierarchy of rules: graphite rule under a head row or around a transient surface (tooltip, menu, dialog), `rule` around panels and fields, `rule-faint` between rows. The one recurring silhouette is the hexagon: the logo, the scale-block glyph, and the map itself. A hex that contains a region shows a folded corner (a graphite triangle in its upper-right).

## Components

### Buttons
Ruled cells, not pills.
- **Shape:** square (0px), share rules with neighbors.
- **Action (strong):** vermilion fill, white 600 12.5px text, 9px 12.5px padding; hover vermilion-deep. One per sheet or dialog.
- **Cell:** transparent on sheet, graphite text, separated by rule-faint; hover cool-paper fill.
- **Outline:** 1px graphite border (add-place line button) or 1px vermilion border with vermilion text (populate region); hover fills with the border color and reverses the text.
- **Mini (28px square):** 1px rule border; hover graphite fill, or vermilion for delete.
- **Focus:** 2px teal outline, 1px offset, on every focusable element.

### Chips
- **Style:** 28px high, 1px rule border, graphite-soft 600 12.5px text, line icon plus a bold tabular count.
- **State:** pressed is solid graphite with sheet text (layer on); hover darkens the border to graphite.

### Cards / Containers
- **Corner Style:** square.
- **Background:** sheet.
- **Shadow Strategy:** sheet-over-map shadow when floating over the canvas (see Elevation).
- **Border:** 1px rule; head rows ruled in graphite.
- **Internal Padding:** 8-10.5px vertical, 12.5px horizontal per field.

### Inputs / Fields
- **Style:** field-white, 1px rule border, square, 6px 8px padding, 14px text. Selects use a two-triangle teal caret.
- **Field frame:** each sheet field has a numbered teal box (16px square, 1px teal border, 700 10.5px numeral) before its caps label.
- **Die button:** a 36px paper-filled cell joined to the right of an input (no left border), dices icon; hover graphite.
- **Focus:** border turns teal plus a 1px inset teal ring; no glow.
- **Checkbox:** 15px square, 1px graphite border; checked is a vermilion fill with a white tick.

### Navigation
- **Tool rail:** 44px cells, 19px Lucide icon centered, key letter (label style) bottom-right. Hover cool-paper; pressed graphite with pale-teal key letter. A graphite tooltip appears to the right after 350ms.
- **Breadcrumb:** location parts as graphite-soft text buttons separated by a rule-gray chevron; hover graphite with underline.
- **Context menu:** sheet with graphite border; rows highlight to solid graphite with pale-teal key letters; danger rows are vermilion and fill vermilion on hover.

### Hex Sheet (signature)
The record sheet of the focused hex. It slides in 14px from the right with opacity over 220ms (`cubic-bezier(.16,1,.3,1)`) while the map veil fades in by easing a quarter of the remaining distance per frame. Head row: teal HEX label over the 22px number, name and coordinates, close cell. Then the action row, then numbered fields: 1 label on map, 2 category, 3 natural feature (with die), 4 habitation (with die), 5 Markdown sheet (View/Edit tabs), 6 places, 7 rivers and roads, 8 icons, and a collapsed details field for fog and map links.

### Hover Tooltip
A sheet with a 1px graphite border: bold name, caps teal coordinate line, ruled detail rows, and an optional vermilion hint row for the double-click action. Its placement avoids the hex sheet and the focused hex, and stays below the form strip and inside the viewport.

### Map Key
- **Fog:** GM view gets a 50% paper veil with teal diagonal hatching; players' view gets flat fog ground with hatching and no terrain.
- **Explored:** a dotted survey-green contour over a white casing around the whole explored area.
- **Described:** a double graphite inner rule (at 86% and 78% of the hex); with the layer off, a small graphite square.
- **Rivers:** light blue over a darker bank. **Roads:** graphite with a white core. **Trails:** dashed graphite. **Frontiers:** vermilion dash-dot over a white casing.
- **Terrain symbols — one pen:** every terrain glyph is drawn with the same graphite pen (60% alpha, line width max(0.8px, hex radius/20), round caps and joins), outline only; the only fill a symbol carries is its own terrain tint, used to let trees and peaks occlude what is behind them. Peaks are profile outlines shaded with three strokes parallel to the right slope; snow is a broken line across the peak; a volcano is a truncated peak with a smoke curl; trees are open crowns or open pine triangles with a trunk; hills are arcs with a shadow stroke; marsh is water lines with reeds; dunes are crest arcs; rocky ground adds pebbles; beach is a stipple; grass is a three-blade tuft. Water waves use the river ink at 50%. New terrains follow the same pen.
- **Hover:** 1.5px graphite outline (tinted with the brush terrain when painting). **Selection:** 2.5px vermilion outline plus a 1px vermilion halo.

## Do's and Don'ts

### Do:
- **Do** print form furniture in drop-out teal and data in graphite (The Drop-out Rule).
- **Do** keep every corner square and every boundary a 1px rule.
- **Do** put a 10.5px caps teal label over every value in a cell, the way a form names its boxes.
- **Do** use tabular figures for every number.
- **Do** show map state by fill and line (hatch, dotted contour, double rule), never by color alone.
- **Do** draw icons as Lucide line icons at a 1.75 stroke, 16px in chrome, 19px on the rail, 24px in the palette, inlined as SVG.
- **Do** dim the rest of the map one step (cool paper at 52%) when a hex is focused.
- **Do** honor `prefers-reduced-motion` by removing all animation and transitions.

### Don't:
- **Don't** use a dark shell; the instrument lives on light paper.
- **Don't** add parchment, paper textures, aged tints or fantasy ornament; the terrain stays a pale survey tint.
- **Don't** round corners or use pills.
- **Don't** place a second vermilion fill on a surface that already has its action button.
- **Don't** ship raster images; draw with CSS, SVG or canvas.
- **Don't** let the tooltip cover the hex sheet or the focused hex.
- **Don't** show instrument chrome (rail, sheet, readouts, layer chips) in the players' view.
