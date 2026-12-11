# Arrange Existing Objects

`arrange_objects({board_id, layout, resize?, target_id?, x?, y?})` arranges existing objects.
Omitted or false `resize` keeps move-only flex layout. With `resize:true`, real renderer
measurement enables flex/grid reflow and resizes supported standalone leaves. It never
creates or deletes objects, changes content or z-order, or reparents anything. The layout
itself is not saved. `resize` must be a boolean.

Use full persisted base58 or UUID IDs from fetch, never prefixes or temporary IDs.
The root and nested containers are `div`; leaves are `item` with `id`, or `items` with
an `ids` array of objects that move together as one box, keeping their offsets.
Flowcharts (with their groups, from any node or group), mind maps, sequence diagrams
(either kind), groups, containers with children and stacks move whole, hidden members
included. Refused: a stack card on its own (arrange its stack), a connector that isn't
part of a flowchart or diagram, an object in more than one diagram, and references that
overlap (the same object twice, an object and its container, or two members of one
diagram). Objects left out of the layout don't move.

```json
{
  "board_id": "<board_id>",
  "x": 100,
  "y": 200,
  "layout": [
    "div",
    { "layout/style": { "gap": 24 } },
    ["item", { "id": "<shape_id>" }],
    ["items", { "ids": ["<first_id>", "<second_id>"] }]
  ]
}
```

Default: **flex row**. Without `target_id`, the layout starts at the current top-left
corner of the referenced objects, or at `x`/`y` when both are given (zero and negative
are fine). Unlike `add_board_content`, `x`/`y` is the top-left corner of the objects'
bounds, outside labels included, not a center, and nothing is nudged away from other
content. With `target_id`, the layout fills that frame's or group's content area and
may reference only its direct children (for a flowchart or sequence diagram, every
shape in it must be a direct child; for a flowchart with groups, its groups must be,
not the shapes inside them). Don't pass `x`/`y` or a root width/height then;
padding applies inside the content area.

```json
{
  "board_id": "<board_id>",
  "target_id": "<frame_id>",
  "layout": [
    "div",
    { "layout/style": { "flex-direction": "column", "gap": 16, "padding": 12 } },
    ["item", { "id": "<direct_child_id>" }]
  ]
}
```

For move-only arrange: flex row/column/reverse, bounded wrap/wrap-reverse, gap/row-gap/column-gap,
padding (including side padding), non-stretch align-items/align-self,
align-content and justify-content, and `div` width/height are supported.
Use finite nonnegative pixel lengths (numbers or `px` strings), not percentages,
auto sizes or CSS expressions. Wrap requires a bounded main axis. Grid is not
supported in move-only mode. Block/absolute layout, margin/order, stretch, sizes on `item`s, min/max
and flex sizing are refused, as are tags that create objects, empty `div`s and clip
flags. Text and attribute updates on references are left out, and the reply says so:
arrange only moves objects.

With **resize:true**, tested standalone `text`, `shape`, `w-shape`, `w-button`,
`w-input` and `w-dropdown` leaves resize only on their model-supported axes. Text,
buttons and dropdowns resize in width only; input height is available only for a
multiline input. Explicit width/height are **exact core sizes**, rounded up, not
label-inclusive bounds. An impossible size (minimum, content or aspect constraint)
refuses with requested/required size and the original path, rather than silently
growing it. So does a stretch, grow, shrink or min/max size the leaf can't draw at, and an
aspect-locked shape whose text no longer fits. One explicit axis leaves the other natural. An unchanged allocation
preserves autosize and stored ideal size, even on the first call. Width-only reflow
never stores its expanded height as intent.

All other types, `items` clusters (even one ID), groups, containers (empty ones too),
tables, diagrams and stacks stay rigid. Explicit and min/max sizes on frozen/unsupported
axes refuse even when unchanged. Stack cards remain refused; target frames never grow.

Measured layouts also support min/max sizes, numeric flex/grow/shrink, layout `order`
(not z-order), margins including negative margins, relative/absolute `position` with
`left`/`top`/`right`/`bottom`, and stretch. Use pixel sizes, not percentages or CSS expressions. Numeric
`flex` means grow with zero basis and shrink 1. Grid templates take space-separated
`px` or `fr` tracks (intrinsic `auto`, `min-content` and `max-content` tracks refuse); grid-column/grid-row take
positive line numbers, `auto`, or `start / end`. Unsupported forms such as repeat,
minmax, spans and named lines refuse at their field/path. Leaf padding/gaps belong
on a `div`; parent-only styles on the root refuse. Measurement/render failure or
failure to settle within four solves refuses without saving.

```json
{
  "board_id": "<board_id>",
  "resize": true,
  "layout": [
    "div",
    { "layout/style": { "display": "grid", "width": 640, "grid-template-columns": "1fr 1fr", "gap": 16 } },
    ["item", { "id": "<text_id>", "layout/style": { "width": 280 } }],
    ["item", { "id": "<button_id>", "layout/style": { "width": 280 } }]
  ]
}
```

Measured-work admission additionally limits a resize request to 200 references,
500 layout nodes, 2,000 board items and 20,000 serialized content characters across
the board. Grid has at most 64 explicit tracks per axis, a conservative extent of
256 tracks per axis (largest explicit count or placement line, plus one for each
auto-placed child), and 65,536 conservative cells summed across all grids. Above
these bounds, use a smaller layout/board or move-only arrange. Local opt-in runs
of at-cap nested flex, 64×64 explicit grid and 256×256 implicit grid requests stayed
below five seconds; this is not a guarantee for arbitrary hardware or workload.
Move-only limits are unchanged. Intrinsic grid tracks (`auto`, `min-content`,
`max-content`) refuse; use pixel or fractional (`fr`) tracks.
Resized-but-unmoved leaves undergo the same parent and clipping checks as moved ones.

Positions are floored to whole pixels; a coordinate within 1e-6 px of an integer
snaps to it first. The same 1e-6 px tolerance applies when checking that objects fit
the target and every frame that clips them. Layout `div` sizes round up and aren't
saved, so floored objects may cross a `div`'s edge by under a pixel. In move-only mode stored sizes and
the offsets inside each moved piece don't change. Measured leaf sizes from content or an explicit size round up;
sizes flex or stretch allocates snap both edges to whole pixels, so equal fractional columns keep
their gaps. Layouts whose rounded occupied boxes would still lose a whole
pixel of spacing, close a gap or overlap refuse. A fractional rigid box can lose under a
pixel of the gap after it. Overflow beyond the tolerance is
refused, never clipped or shrunk. Moving an object into or out of a frame or group is
refused, and moving a container never pulls other objects into it; both are checked
before and after drawing. Clip checks include outside labels: moving a child or its
label past the edge of a frame that isn't moving with it is refused, even though
Whimsical would just hide the overhang. A child that moves together with its clipping
frames keeps any overhang it already has, unless redrawing changes its bounds. A move
whose objects can't be drawn, or that would resize a group, is refused before saving.

When one reference's move would do any of that (change its parent, size, content or
bounds, or cross a clipping frame or the target), that reference is left where it is
and the rest are arranged, keeping their places in the layout. The reply lists each
reference left, its IDs and why. Only when no reference can move is the call refused;
its hint says to leave that object out of the layout, move it with `edit_board`, or
use `layout_flowchart` for a flowchart's own shapes.

Limits: 256 KB of layout JSON, depth 16, 1,000 layout nodes, 500 references, and
2,000 moved objects once containers and diagrams are expanded. A refusal names the
layout path it's about and gives a hint. A success reports the arranged bounds, the
IDs each reference resolved to, and how many objects moved or were redrawn. Fetch the
board to see the result. Repeating a layout that is already applied changes nothing.
After a no-op or refusal no arrangement changes were saved; a reply listing references
left where they were saved the others. If the save outcome is
uncertain, fetch the board before editing again; never resend automatically.

It doesn't replace wireframes (`edit_wireframe`) or delete anything. Use `edit_board` for
explicit position/content/size changes, `layout_flowchart` for flowcharts, and
`how_to wireframe-edit` for wireframe creation/replacement. Remote undo/redo is
unavailable.

A fractional target edge can refuse when a leaf placed on it floors past it by more
than 1e-6 px; padding of at least 1 px keeps the floored leaves inside. Arrange never
shifts the target's bounds to make room. A manual group whose stored rectangle would
refit also refuses; render it in Whimsical first. A group target works only if its
rectangle doesn't change.
