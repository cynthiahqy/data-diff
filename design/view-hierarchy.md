# Hierarchy of views: summary of requirements and ideas

This consolidates the proposal and the follow-up comments. It is exploratory and changes nothing in `design.md` or the tool.

## Requirements

1. **Preserve the invariants.** Reconciliation stays deterministic, no event is inferred without evidence, and the complete cell-level diff stays accessible.
2. **Rank findings by what the reader needs:** caveats, settled facts, loss, changes of meaning, patterned edits, new material, then sporadic cells.
3. **Let size change the level of description, not the finding.** Show counts with proportions, and never only the net change.
4. **Show competing readings** where there is a real fork, with one default and a bounded list of alternatives.
5. **Let the reader ignore nuisance changes,** such as reordering and differences beyond a chosen numeric precision.
6. **Link the levels of view,** so that a reader can move from an overview to a list of findings to the actual data.

## Ignoring nuisance changes

Ignoring is proposed as a choice about the view. Ignored differences are collapsed and counted (for example, "412 cells differ only beyond 3 significant figures: hidden"), can be shown again, and remain in the complete diff. The ignore rules should be written down with the output so that a view can be reproduced.

### Reordering

When rows can be matched, the view should align each old row with its new row, so that changes within a row are visible independently of changes in position. Movement is reported separately, and can be hidden.

| Row matching | Can reordering be ignored? |
|---|---|
| Declared key | Yes |
| Discovered key | Yes, with the guessed key shown as a caveat |
| Similarity of values, with no usable key | Not supported today |
| Row position (current fallback) | No, because a moved row appears as edits |

Matching by similarity is not fully covered by key discovery. A discovered key needs a column, or combination of columns, that is unique in `old`. Rows can be recognisably alike without any such key, and the tool then falls back to row position.

### Numeric precision

Exact comparison remains the default. A tolerance needs a stated rule (absolute, relative, or significant figures), probably per column. Rounding to significant figures can separate two very close values that fall on either side of a rounding boundary, so the rule should be explicit about this.

## Sketches

### Change in size

Tables can grow (rows, columns, or both), stay the same size, shrink (rows, columns, or both), or gain and lose at once. Equal size does not mean equal content.

![Four cases of size change: larger, equal, smaller, and mixed](sketches/size-diffs.png)

### Order against values

A grid of cases: same order, different row order, or different column order, against same values, values differing by whole rows or columns, or values differing in scattered cells. It raises two questions: when do scattered cells compose into a row or column change, and how does the reading differ when a key is specified (containers move around, then compare contents) from when it is not (first label the containers, then compare contents)?

![Grid of ordering cases against value cases](sketches/value-diffs.png)

### Showing movement

Lines between old and new positions. One row moving from the bottom to the top shifts all the others, and the view should make the single move stand out from the resulting shifts.

![Slope lines between old and new positions, with one row moved from bottom to top](sketches/reordering.png)

### Zooming and overview

An overview or minimap of old against new, which zooms in to the actual data (by hover or a side panel) and zooms out to bands that each stand for many rows, coloured by same, added, moved and dropped, with colours in a consistent order.

![Minimap with zoom in to data and zoom out to coloured bands](sketches/zoom-views.png)

### Linked summaries

Three linked panels: a fixed-height overview, a scrollable list or movement view for the selected region, and the data table for the selection within that. Small data does not need to be packed into the fixed height.

![Three linked panels: overview, detail list, and data table](sketches/linked-summaries.png)

## Open questions

* Should ignore rules affect only the view, or also key discovery and rename inference? Starting with the view only keeps reconciliation unchanged.
* Is matching by similarity worth adding, and what evidence and limits would it need?
* When do scattered cell changes compose into a row or column change?
* How often do competing readings occur?
* What is the reader's main task: checking an intended transformation, or exploring an unfamiliar pair of files?
