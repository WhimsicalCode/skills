# Positioning Content on Boards

## Coordinates and anchors

Give both `x` and `y`, or neither, on anything new. A lone axis refuses before requested writes, on new boards too. An `edit_board` update may give one axis: the object keeps its other coordinate. Null, false and non-finite coordinates refuse. Zero, negative and fractional coordinates work.

- `edit_board` adds, tables included, and position updates: board **top-left**.
- `create` tables, diagrams, `add_board_content` and wireframe creation: **centre**.
- Replies always report the actual final **top-left** `{x,y,width,height}`, not the requested centre. Coordinates round down; sizes round up.

Explicit coordinates are exact, even if the new content overlaps existing objects. They are never nudged.

## Relative placement

Every add surface accepts this, except connector and divider adds, stack cards and layout-managed children:

```json
{ "placement": { "relative_to": "OBJECT_OR_TEMP_ID", "direction": "right", "gap": 100 } }
```

`relative_to` is a live board object's base58/full UUID, a same-call `temp_id`, or a closed finite `{x,y,width,height}` rectangle with nonnegative size. Temporary names win over ID parsing. Connectors with usable drawn bounds can be references, including a zero-size axis. Frames use their outer rect; referencing one does not parent into it.

`direction` is `right`, `below`, `left` or `above`. `align` places the transverse axis, using the new content's final measured size: `center` (the default) centres it on the reference, `start` lines up the left edges (below, above) or top edges (right, left), and `end` the right or bottom edges. To build a grid, place each row's first item `below` the first item of the row above with `align: "start"`, and the rest `right` of their left neighbour with `align: "start"`: centring a wider item on a narrower reference makes it stick out on both sides. `gap` defaults to 100; zero and negative finite gaps work unchanged. Explicit and relative placements do not avoid collisions. `placement` with either x or y present refuses, including null. Null placement/gap/align and unknown placement or rect keys refuse.

```json
{
  "board_id": "BOARD_ID",
  "operations": [
    { "op": "add", "type": "shape", "temp_id": "a", "text": "Start", "x": 100, "y": 0 },
    {
      "op": "add",
      "type": "table",
      "temp_id": "t",
      "columns": ["Result"],
      "rows": [["Ready"]],
      "placement": { "relative_to": "a", "direction": "right" }
    },
    {
      "op": "add",
      "type": "text",
      "text": "Review",
      "placement": { "relative_to": "t", "direction": "below", "gap": 0 }
    }
  ]
}
```

Persisted references use their **pre-call** rect, even if the same call moves them. Temporary references use their prepared, drawn and placed geometry. Missing references, duplicate temporary IDs, self-references and cycles refuse before requested writes. A later update, deletion, grouping, stack membership change or connector-end dependency change that could invalidate a temporary reference also refuses; split those edits into separate calls. Broad `find_replace` and `delete_by_text` stages also refuse when a same-call temporary placement reference is present; run them in a separate call.

Preparation follows dependencies, breaking ties by submitted index. This is not save order: tables still save first, then the regular edit phases. A failed preparation or draw makes no requested write. If a later save fails after a table saved, the reply names the saved prefix: do not resend the whole call.

## Automatic placement

With no position or placement, content is measured first, then placed clear of occupied board rectangles. An empty board centres at (0,0); otherwise the planner scans vertical gaps, then falls back below all content, with 48-pixel padding. Several adds are placed sequentially in preparation order, each against the board and the preceding adds. Wireframes instead prefer right of the board's content, centred on it, and are placed after rendering by their final frame size, not their template.

## Parents and wireframes

An explicit `parent_object_id` still needs x/y or placement. Parenting runs after placement; replies report the actual parent and container adoptions. A result wholly outside its explicit clipping frame refuses. Placement never changes z-order. Connector and divider adds, stack cards and layout-managed children do not accept placement, but may be references.

Wireframe children remain relative to the frame's usable content origin (frame x/y plus safe-area insets); these rules place the outer frame, not its internal layout.

## Gaps, templates and frame types

Relative placement keeps the gap exactly, including zero/negative values, and never nudges explicit or relative placement.

Frames and sections use shared base templates, not desktop saved preferences. Device widths are fixed, and too-small
sizes are raised to the minimum. New containers adopt covered objects and refuse covered locked objects. Ungroup
is group-only and ungroup-only per call; it reports survivors/parents/empty ancestors and refuses other deletions.

Remote frame-type updates keep the top-left, keep supported orientation and features, fix non-resizable axes
and keep resizable axes above target minima. They report every reset and refuse sections, type+geometry and
parent changes; they are not the desktop feature switches or an App conversion UI.
