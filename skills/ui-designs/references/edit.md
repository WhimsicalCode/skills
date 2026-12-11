# Editing Boards and Docs

## Overview

`edit_board` modifies a board, named by `board_id`, and `edit_doc` a doc, named by `doc_id`, as every tool that works in one board or doc names it.

**Board operations (`edit_board`):** add, update, delete, group, ungroup, component, instance, detach, reset, find_replace, delete_by_text
**Doc operations (`edit_doc`):** replace_text, update_block, insert_after_block, append_blocks, delete_block, replace_content, insert_embed, update_embed, set_block_style, insert_nest, move_block, and the doc table ops

Operations run in order: adds first (so temp_ids resolve for connectors), then updates, then deletes.

Always `fetch` the board first to see existing objects and their IDs.

## Text formatting (board items)

For board `text`, `shape`, and `sticky` items, the `text` field on both `add` and `update` ops is parsed as **markdown**: `**bold**`, `*italic*`, `` `code` ``, `- bullet`, `1. numbered`, `- [ ] todo`, `[label](https://url)`, `# heading`. Keep one item per entity and put the formatting inside that item's text. If you also pass a separate `url` field, the whole text becomes a single link label and any markdown inside it stays literal. See `how_to('board')` for the full list.

## Add Operations

### Shapes

```json
edit_board({
  "board_id": "<board_id>",
  "operations": [
    {"op": "add", "type": "shape", "text": "Service A", "color": "blue", "shape_type": "rect"},
    {"op": "add", "type": "shape", "text": "Decision?", "color": "orange", "shape_type": "diamond"}
  ]
})
```

Shape types: `rect` (default), `pill`, `ellipse`, `diamond`, `parallelogram`, `hexagon`, `triangle`, `cylinder`, `cloud`, `star`, `trapezoid`, `left-brace`, `right-brace`. Aliases: `circle`→`ellipse`, `rounded`→`rect`.

### Text

```json
{ "op": "add", "type": "text", "text": "Section Header" }
```

### Sticky Notes

```json
{ "op": "add", "type": "sticky", "text": "Remember to check edge cases", "color": "yellow" }
```

### Dividers

Add a divider with two board points (stored and fetched as `w-divider`):

```json
{ "op": "add", "type": "divider", "from": { "x": 0, "y": 0 }, "to": { "x": 240, "y": 120 }, "deco": "outline" }
```

Both ends are required on add. On update, set `from`, `to`, or both; an omitted end stays put.
Each point is exactly `{x,y}` with finite numbers. Direction and negative slopes are preserved;
horizontal and vertical dividers have a zero-size axis. Optional `color`, `deco` (`outline` or `dashes`)
and `parent_object_id` work on add. The derived rectangle is checked against the parent frame.
An add refuses `x`, `y`, `width`, `height` and `placement`; an endpoint update refuses box geometry
in the same op. Fetch prints both ends, including on App-drawn dividers. These are not connector
ends: no object ids, sides, cells or routes. Layout-placed dividers remain axis-aligned.

Unlike dragging in the App, remote MCP refuses coincident ends. End coordinates are exact, with
no App snapping and no automatic placement.

### Frames and sections

`{"op":"add","type":"frame","frame_type":"iphone-14","text":"Checkout","x":100,"y":0}`
adds a device frame. `frame_type` defaults to `plain`; unknown, empty and null types refuse.
`type:"section"` adds an unclipped plain frame with a light-gray outline, without `frame_type`.
Both take `text`, `color`, `width`, `height`, `parent_object_id`, and x/y or `placement` (board top-left).
Omitting `text` keeps the template title; `""` clears it; null refuses.

Base sizes (not saved preferences): plain 960×600, desktop 1080×960, iphone-14 432×892,
iphone-duo 504×716, iphone-x 424×860, iphone-8 424×888, ipad 880×1248, ipad-11 912×1272,
android 400×832, android-tablet 864×1284, apple-watch 240×432; section 1344×756.
Phones, iPads and Android phones start with the default status bar; Android Tablet starts titled
“Android Tablet”. `width` is accepted only on plain/desktop (sections are plain); device widths are fixed.
`height` is accepted on every type. Below-minimum sizes are raised to the minimum: devices to their base size,
desktop 72×40, plain/section 4×4. Wireframe generators retain their own explicit sizes and titles.
Frames and sections adopt covered objects without moving them, and replies name adopted IDs.
Covering a locked object refuses the add. Fetch prints `frameType` on frames and `section:true` on sections.

### Change a frame's device type

`{"op":"update","id":"<frame-id>","frame_type":"ipad-11"}` converts a non-section frame.
It keeps the top-left, ID, children, references and z-order. Sections refuse; so does any parent change,
or `frame_type` together with x/y/width/height. The same type is a no-op.

Orientation is kept if supported, otherwise portrait. Each resizable axis keeps its current size raised
to the target minimum; a fixed axis uses the target's size (device widths are fixed). Fold is removed
without rotating when leaving iPhone Duo. Status bar and keyboard are kept only where the target's feature
table supports them. Converting away from plain removes deco and clip-content; converting to plain sets
neither. Replies print the effective type, rect, orientation, fold, status bar, keyboard and every reset.
Feature setters are not available here.

### Connectors

Use `temp_id` on source/target objects, then reference in `from_id`/`to_id`:

```json
{"op": "add", "type": "shape", "text": "A", "temp_id": "a"},
{"op": "add", "type": "shape", "text": "B", "temp_id": "b"},
{"op": "add", "type": "conn", "from_id": "a", "to_id": "b", "connector_type": "elbow"}
```

Connector types: `elbow` (default), `straight`

Line hops: `hops` sets how a connector draws where it crosses other connectors. The connector on
top decides how a crossing looks: `arc` arcs over the line below, `gap` (the default on add, as in
the app) breaks the line below. A connector below a `gap` one breaks whatever its own value;
`none` only means this connector draws nothing over the lines below it. Thick (`deco: "fill"`) and
curved connectors keep the value but draw no hops. Flowchart create gives its edges `gap`, and
sequence messages take `hops` on update too.

Connector label styling: `text` is the label and `deco: "dashes"` gives a dashed line. Leave
`bg_deco` off by default: the connector's line always breaks where its label sits, so a label
without a background stays readable and never has the line running through it. Set
`bg_deco: "white"` only when the label also sits over something other than its own line, such as
a shape's edge, an image, another connector or a coloured area, where an opaque white plate keeps
it legible. On update, `bg_deco: null` removes the plate.

Connector ends: `from_endpoint` and `to_endpoint` set the end drawn at each side. Values: `arrow`,
`circle`, `diamond`, `fork`, `zero-one`, `one-one`, `zero-many`, `one-many`, `none`. `zero-one`,
`one-one`, `zero-many` and `one-many` are the ERD crow's feet. The names match flowchart create's
`from_endpoint`/`to_endpoint`.

```json
{
  "op": "add",
  "type": "conn",
  "from_id": "users",
  "to_id": "orders",
  "from_endpoint": "one-one",
  "to_endpoint": "zero-many"
}
```

Both are optional. On add, omitting them gives a plain line with no ends, so pass
`"to_endpoint": "arrow"` for an arrowhead. On update, an end you don't name stays as it is, and
`"none"` removes one.

On update, `connector_type` (`"straight"` or `"elbow"`) changes the routing and keeps labels, ends and bends. `font_size` works on add, and `"m"` resets it on update. `text_color` is a palette key or hex for all of a connector's labels; null resets it, and a hex is added to the board palette. `bg_deco:"white"` on a thick (`deco:"fill"`) connector is refused, as is a `text_color` that wouldn't show on the white label background. A stored background that isn't drawn is kept on other edits, and detailed fetch shows both the stored and the drawn value. `deco:"outline"` makes the line thin and solid. A null end decoration (`from_endpoint` / `to_endpoint`) is ignored; `"none"` removes it.

### Connector ends and routing

On add, give exactly one of `from_id` / `from_pos` and one of `to_id` / `to_pos`.
On update, omit an end to keep it; an id attaches it and a position detaches or moves it.
Positions are closed finite board `{x,y}` maps; null never detaches.
Connectors with both ends loose are omitted from default fetch output; use `select_kinds:["connector"]` to include them.
`from_rel` / `to_rel` are closed `{rx,ry,a?}` anchors (rx/ry in [0,1], a `"x"` or `"y"`).
Left is `(0,.5,"x")`, right `(1,.5,"x")`, top `(.5,0,"y")`, bottom `(.5,1,"y")`.
Null resets an attached anchor to automatic centre attachment; rel on a loose end refuses.
`from_block_id` / `to_block_id` are `[row-id,column-id]` of a live cell of the attached table,
using ids printed by fetch, not row/column numbers. Null clears to the whole table.
Omission keeps the cell and anchor on an unchanged target; retargeting clears stale cell and anchor.
Locked end targets are allowed when unchanged; editing the locked object itself still refuses.
End changes recompute the connector's parent. Moving both loose ends by the same delta moves its
points and pinned guides once; unequal deltas reroute normally.

Fetch prints normalized `fromRel`, `toRel`, `fromBlockId`, `toBlockId` for attached ends and
`route=auto|manual`. Points or pinned guides (including legacy guides) mean manual.
Only updates accept `route:"auto"`: it drops points and guides and redraws.
Unlike the App, remote MCP cannot author bends: public `edges` / `points` and connector
`x` / `y` / `width` / `height` refuse. `edges` in the field table below is internal to layout_flowchart only.

### Connector labels by ID

`labels` lists label changes by label ID; it doesn't replace the set or address labels by position. Connector `add`/`update`, and `edit_sequence_diagram`'s `update` and `insert.messages` take it; new connectors and messages take only `add` actions, as do `create(type:"board")` items.

```json
{
  "op": "update",
  "id": "CONNECTOR",
  "labels": [
    { "op": "update", "id": "LABEL", "text": "retry", "at": 0.9 },
    { "op": "add", "text": "timeout", "at": 0.75 }
  ]
}
```

- `add`: `text` required and non-blank, optional `at`; `update`: `id` required, optional literal `text` and `at`; `remove`: only `id`. IDs accept base58 or full UUID. Array order never selects or moves an existing label. At most 100 actions; repeated/foreign IDs, unknown keys, null and false are refused. Across all `labels` actions in one call, text may total at most 262,144 UTF-8 bytes and 4,096 lines; split bigger changes into several calls.
- `at` is a fraction of the connector's length from `0` (its start) to `1` (its end); distances from an end aren't accepted. Omitted add position is midpoint; omitted update fields preserve them. A label already placed at a distance keeps it until `at` is given.
- `labels:[]` changes nothing. Don't send `text` (a message's `label`) with `labels`, even an empty string; `text` alone works only on a connector with at most one label. Blank text removes a label, as `remove` does; the reply lists changed and removed label IDs. If a later step fails, the reply lists the label changes that saved. If the save may or may not have happened, the reply lists the label IDs it attempted, which may not exist; if the edit stops before replying, it lists none. Fetch before adding labels again.
- Literal changes preserve retained formatting, refs, blocks, label IDs, anchors and creation markers; unchanged read-back preserves the exact content. Losses are reported per connector/label. To edit a label block by block, use `edit_content` with `label_id`. Label writes need saved labels-format upgrades; no auto-unlock.

### Icons

```json
{ "op": "add", "type": "icon", "icon_name": "aws-lambda" }
```

Put the icon name in `icon_name` (or in `text`, which is read as the name when `icon_name` is absent). See `how_to("icons")`.

### Links

```json
{ "op": "add", "type": "link", "text": "https://example.com" }
```

Or pass `url` with an optional plain-text label:

```json
{ "op": "add", "type": "link", "url": "https://example.com", "text": "Example" }
```

Explicit `url` takes precedence over the URL-in-`text` form. The destination must be a non-blank string.
On update, `text` changes only the label; use `url` to change the destination. Both can be supplied together.

### Images

Add an image file, such as a screenshot, with its bytes as a base64 data URI in `data`, or the http(s) URL of an image in `url`:

```json
{
  "op": "add",
  "type": "image",
  "data": "data:image/png;base64,iVBORw0KGgo…",
  "file_name": "checkout.png",
  "x": 0,
  "y": 0
}
```

```json
{ "op": "add", "type": "image", "url": "https://example.com/diagram.png", "x": 600, "y": 0 }
```

Give one of `data` and `url`. A `url` is fetched once and the image uploaded, so the board keeps it if the URL changes; it must be a public address, answer within 30 seconds, and serve at most 24 MB. Either way the image is uploaded as one dropped on the board in Whimsical: PNG, JPEG, GIF or WebP, at most 4000 px on its shorter side, within the workspace's file size and storage limits. Without `width` and `height` it is drawn at its size on screen, a Retina screenshot at half its pixels; with only one of them, the other keeps its proportions. `file_name` names the file (default `image.<ext>`). `frame: true` draws the white frame Whimsical's Frame option draws around an image or video, growing the object by 8 px on each side; an update with `frame: false` removes it and shrinks the object back to the image. A detailed fetch shows `frame: true` in a framed image's props. An edit adds at most 10 images, 64 MB together. To show a link card to a page instead, add a `link`.

### HTML views: UI designs, prototypes and interactive demos

An HTML view is an HTML file the app runs live on the board in a sandboxed frame (scripts, no network). It's how to make a high-fidelity design in Whimsical, always: a UI design, a mockup, an app or web page design, a screen or a prototype is an HTML view, which looks like the finished product and responds to clicks and typing (`how_to("ui-design")`). A wireframe (`how_to("wireframe")`) is only for low fidelity: a wireframe, a lo-fi layout or a sketch. When fidelity isn't said, a design is high fidelity. HTML views also suit a demo, a simulation or a small tool. Write the whole design as one self-contained document, with its CSS, JavaScript and images (as data URLs or inline SVG) inline, and switch between screens in JavaScript; links to other pages and network requests are blocked. A device `frame_type` such as `iphone-14` shows a mobile app in its phone; put each screen of a flow in its own view, side by side, when the user wants to see them together.

Until someone plays it, the board draws an HTML view as a still image of its markup and CSS, without running its scripts. Whatever JavaScript renders at load, such as a screen built with `innerHTML` or a list filled from an array, is missing from that image, leaving it blank or half drawn. So write the first screen's full content in the HTML itself, as the page should look before any script runs, and use JavaScript only for what changes after a click or keystroke: showing the next screen, toggling a state, updating a value. Other screens can wait in the markup with `hidden`, or be built by script when they're shown. Don't rely on a `canvas` the script draws for the first screen either: the image shows it empty.

Add one with type `html`, the whole document as a string in `html` (at most 2 MB UTF-8), optional `file_name` (default `page.html`; it always ends in `.html`) and the usual position fields; without `width` and `height` it is 480 × 320. It can't be edited in place: an update of the view with a new `html` (and optional `file_name`) replaces its file, keeping the object.

An HTML view shows its HTML in a frame's art, as a frame does: `frame_type` on the add or an update takes a frame's types, `plain` (the default) for none. A device frame sizes the view to its device, whose width is then fixed; an update with `frame_type` resets the device settings to the type's defaults and takes no position or size. An update takes the same device settings as a frame of that type: `orientation`, `fold`, `status_bar` and `keyboard`. `text` is its label, plain one-line text shown above it as a frame's title is; `""` clears it. Fetch lists HTML views with type `html`, their label as `text` and their frame as a frame's is (`frameType`, and the device settings in a detailed fetch).

In a device frame, the HTML fills the device's screen and the frame draws the device's system UI over it, as a real phone does: the status bar across the top (on by default, `status_bar: false` hides it), with the camera island or notch inside it on `iphone-14` and `iphone-x` (on the left edge in landscape, where content keeps clear of it instead), the keyboard along the bottom when `keyboard` is on, and the screen's rounded corners. Lay the HTML out like a mobile app that respects its safe areas: start text, headers and buttons below the status bar, which is 60 px tall on `iphone-14`, 44 px on `iphone-x`, 74 px on an open `iphone-duo` (156 px closed) and 20–24 px on the other devices; keep content out of the rounded corners; and on `iphone-14` and `iphone-x`, end a bottom tab bar or button about 34 px above the bottom, where iOS puts its home indicator. A background or image that fills the screen can run under all of these. With `keyboard` on, keep what's typed into above the keyboard.

```json
{
  "op": "add",
  "type": "html",
  "html": "<!doctype html><h1>Hello</h1>",
  "frame_type": "iphone-14",
  "text": "Home screen",
  "x": 0,
  "y": 0
}
```

### Note Cards

Cards carry a title plus optional color, assignee, tags, and description. They behave the same as cards created in the desktop UI: assignment fires the same notifications, tags use the same workspace tag pool.

```json
{
  "op": "add",
  "type": "task",
  "title": "Ship the new card handler",
  "color": "purple",
  "assignee": "Alex",
  "tags": ["urgent"],
  "description": "Handle the new card type end to end.\nAdd tests for the empty state."
}
```

- `title` (string): the card title. Use this rather than `text`.
- `color` (string): card color keyword or hex.
- `assignee` (string): display-name or email prefix of a workspace member. Unknown names return 400 with the candidates.
- `tags` (string\[\]): tag labels matched case-insensitively against the board's tags (whitespace tolerated). A label the board has no tag for creates that tag, as typing a new tag in the app does. At most 20 per card, and 50 different labels per call.
- `description` (string): markdown body. Each newline becomes a paragraph block.
- `parent` (string): id (or temp_id) of a stack to drop the card into. When set, `x`/`y`/`width`/`height` are ignored; the stack grid positions the card, on top of the stack's others. A full stack hides the cards past its size (see Stacks below).
- `stack_index` (integer): with `parent`, the card's position in the stack's order instead of the top: 0 is the top, a number past the last card the bottom.

To update a card, target its id and pass any subset of `title`, `color`, `assignee`, `tags`. `assignee: null` unassigns; `tags: []` clears all tags.

```json
{ "op": "update", "id": "<task_id>", "title": "Renamed", "assignee": null }
```

### Note card descriptions

`add` with `type: "task"` creates a note card.

Update their descriptions **in place**, without deleting/recreating the card:

```json
{ "op": "update", "id": "<note_card_id>", "description": "Take an evening walk.\n\n- [ ] Bring a jacket" }
```

- Replaces the **whole Markdown body**, not an append or a block-level patch. Replacement body blocks receive new IDs; the card ID, title block, comments and connector attachments stay intact.
- Omit `description` to keep the existing body. Pass `""` to clear it; `null` is not accepted.
- You can also supply `title` and the other note card fields in the same update.
- Limit: 64 KiB UTF-8 and 200 parsed body blocks. Fetch the card first; do not send a truncated fetched body back as a full replacement.
- Note cards can be edited alongside other board objects and deleted by ID. Grouping and text-based edits of note cards are refused. Note references and sticky notes do **not** support `update.description`.

### Stacks (Kanban Columns)

Stacks auto-arrange their child cards in a grid. Add a stack, then emit `task` ops referencing its id (or temp_id) as `parent`. Use `task` for cards; `sticky` creates sticky notes.

```json
[
  { "op": "add", "type": "stack", "temp_id": "todo", "label": "To do" },
  { "op": "add", "type": "task", "title": "Card A", "parent": "todo" },
  { "op": "add", "type": "task", "title": "Card B", "parent": "todo" }
]
```

Move a card between stacks via update, or set its position in its stack with `stack_index` (0 is the top, a number past the last card the bottom), with or without `parent`:

```json
{ "op": "update", "id": "<task_id>", "parent": "<other_stack_id>" }
{ "op": "update", "id": "<task_id>", "stack_index": 0 }
```

Pull a card back to the free canvas with `"parent": null`. A card the stack hid (below) lands beside the stack, at its card width, unless the update gives `x`/`y`/`width`/`height`. Stacks re-flow their cards whenever the set changes. Cards inside a stack cannot be free-positioned; omit `parent` (or pass `parent: null` on update) if you need explicit coordinates.

**Order and overflow.** A stack lists its cards newest first: a card added to it goes on top. Moving a card in or out keeps the order of the others; `stack_index` on a card's add or update puts it elsewhere in the order, as dragging it in the stack does. A stack doesn't grow: it shows as many cards as its width and height fit (one column of 4 at the default size), and the cards past that stay in it, hidden, at the bottom of its order. The reply names a stack an edit leaves hiding cards, with their ids and the height that would show them all; `fetch` lists them on the stack's row as `[+N hidden by overflow: …]`. To show them, update the stack's `height` (or `width`), move cards out, or move a hidden card up with `stack_index`, which hides the card it pushes past the bottom instead.

Stack updates support `label`, `color` and geometry.

### Tables (Board Tables)

Board tables are standalone objects on the canvas. They support styling (colors, decorations) but have different edit capabilities than doc tables.

```json
{
  "op": "add",
  "type": "table",
  "markdown": "| Name | Status |\n|------|--------|\n| Alice | Active |\n| Bob | Pending |"
}
```

Or structured format:

```json
{
  "op": "add",
  "type": "table",
  "columns": ["Name", "Status"],
  "rows": [
    ["Alice", "Active"],
    ["Bob", { "text": "Pending", "color": "yellow" }]
  ],
  "head_color": "blue"
}
```

Table options: `head_style` (`fill`, `outline`, `hide`, `alt`), `table_style` (`outline`, `fill`), `styles` (cell-level by `"row,col"` key).

**Board table editing**: Use `update` with `type: "table"` to edit cells (text, color, deco, bold, align, icons) or table settings (`head_style`, `head_color`, `table_style`, `widths`).

**Board vs Doc tables**: `add_rows`, `remove_rows`, `add_columns` and `remove_columns` work on board and doc tables; `update_cells` is doc-only. See `how_to('table')`.

**Positioning**: Every add except connectors, dividers and stack cards accepts `placement` relative to an object ID, a same-call `temp_id`, or a closed board rectangle. Add x/y are the top-left corner, tables included. Give both x and y or neither on adds; an update may give one, keeping the other. Explicit and relative placement are exact, even when overlapping. A `width` or `height` below an object's minimum size is raised to it, as resizing in Whimsical does (a stack's is 240 × 228 at its default size); an image or video given both keeps its proportions. See `how_to("positioning")` for references, automatic order and refusal rules.

```json
{
  "op": "add",
  "type": "table",
  "columns": ["A", "B"],
  "rows": [["1", "2"]],
  "placement": { "relative_to": { "x": 0, "y": 0, "width": 800, "height": 400 }, "direction": "right" }
}
```

**Restructure a board table** in place with `add_rows`, `remove_rows`, `add_columns` and `remove_columns`; see `how_to('table')`.

## Update Operations

```json
{ "op": "update", "id": "<object_id>", "text": "New text", "color": "green" }
```

Which fields an update takes depends on the object; see [Fields by object](#fields-by-object).

Moving a group, frame or section with `x`/`y` moves everything inside it by the same amount. Moving or resizing a group member refits the group. A group's `width`/`height` can't be set: its size follows its members.

### Table Cell Editing

Update cells in an existing table (absorbed from table_edit):

```json
{
  "op": "update",
  "id": "<table_id>",
  "type": "table",
  "cells": [
    { "row": 0, "col": 1, "text": "New Header" },
    { "row": 1, "col": 1, "text": "Done", "color": "green", "deco": "fill" }
  ]
}
```

Row 0 is the first stored row (the header, when shown). Cell style options: `color`, `deco` (fill/outline), `bold`, `align` (left/center/right), `icon_name`, `icon_placement`; null resets all but `bold`.

## Delete Operations

```json
{ "op": "delete", "id": "<object_id>" }
```

A delete takes along what deleting in Whimsical does:

- **Children:** a group's members and a mind map node's subtree are deleted; a frame's or section's children are kept and move out of it. The reply lists the objects a delete kept this way; delete them too to clear the area, or send `"with_children": true` to delete everything inside the object with it, as Cut does in Whimsical, a stack's cards included. A group left with no members is deleted. Deleting a mind map node lays the rest of the mind map out again.
- **Connectors** attached to a deleted object are deleted; wireframe **annotations** are kept, pointing at nothing. Send `"keep_connectors": true` to keep the connectors, as Delete keeping connectors does in Whimsical: an object with exactly two connectors joins them into one running between its neighbours, labels and end styles kept, and any other number are let go of and stay where they are drawn. Deleting a run of connected shapes this way joins the line around all of them. A connector attached at neither end afterwards, and a sequence diagram message, is deleted as usual.
- **Comments** on a deleted object stay on the board where they were shown.
- **Stacks:** a deleted stack's cards are kept, out of the stack and laid out where it was, the ones its overflow hid in the rows below, unless the delete sends `"with_children": true`.
- A table takes its rows; a task card made in the last 30 seconds takes its task.

If anything a delete would remove or change is locked, the whole batch is refused. `delete_by_text` deletes the same way.

## Find/Replace

Rename or delete every object whose whole text matches, on the whole board or, with `scope` set to a diagram's root ID as in `fetch`, in that diagram only. The replacement is written as it is, not read as Markdown. The reply counts each op's matches:

```json
edit_board({
  "board_id": "<board_id>",
  "operations": [
    {"op": "find_replace", "find": "Old Label", "replace": "New Label"},
    {"op": "delete_by_text", "text": "Remove This Node"}
  ]
})
```

See `how_to("edit-diagram")` for details.

## temp_id System

Assign `temp_id` to add ops to reference them in later operations:

```json
[
  { "op": "add", "type": "shape", "text": "Start", "temp_id": "s1", "color": "green" },
  { "op": "add", "type": "shape", "text": "End", "temp_id": "s2", "color": "red" },
  { "op": "add", "type": "conn", "from_id": "s1", "to_id": "s2" }
]
```

The response includes ID mappings: `s1=<real_id>, s2=<real_id>`.

## Group

Group objects together (like Cmd+G). Pass the IDs of objects to group:

```json
[
  { "op": "add", "type": "text", "text": "Title", "temp_id": "title", "font_size": "l2", "x": 0, "y": -50 },
  { "op": "add", "type": "table", "temp_id": "tbl", "columns": ["A", "B"], "rows": [["1", "2"]] },
  { "op": "group", "ids": ["title", "tbl"] }
]
```

Works with temp_ids from the same batch, so you can create objects and group them in one call.

## Ungroup

`{"op":"ungroup","id":"<group-id>"}` dissolves a live group, keeping its children and their geometry/IDs.
Use ungroup-only calls: all named groups dissolve together, independent of order; unnamed nested groups survive.
Children move to the nearest surviving parent. Replies list survivors, new parents and any empty-ancestor cleanup.
Any other deletion, including a connector attached to a dissolved group, refuses before writes. Locks apply to every
changed or deleted object. Use `delete` instead only when you intend its cascade.

## Components

A main component is a group-like object whose objects every instance of it copies. Editing the main (adding, updating or deleting
objects inside it) updates every instance after the edit; editing an object inside an instance overrides that field for that
instance only (text, color, deco, font size, icon, state, size), and later edits of the main keep the override.
`fetch` shows them as `component` and `instance` rows; an instance's row names its main as `[component: <id>]`.

```json
[
  { "op": "add", "type": "shape", "text": "Button", "temp_id": "btn", "x": 0, "y": 0, "width": 160, "height": 48 },
  { "op": "component", "ids": ["btn"], "text": "Primary button", "temp_id": "main" },
  { "op": "instance", "id": "main", "x": 0, "y": 120, "temp_id": "copy" }
]
```

- `component`: `ids` (at least 1, sharing a parent or with none, not inside an instance) become the main, named by `text`.
  Sequence diagrams can't be part of one yet.
- `instance`: places a copy of main `id` at `x`/`y` (default: to the main's right). A main has at most 500 instances.
- `update` with `text` renames a main; `x`/`y` move a main or an instance with its objects. Neither is resized: their size follows their objects.
- `reset`: clears the overrides of an instance, or of an object inside one, so it matches the main again.
- `detach`: turns an instance into a plain group whose objects no longer follow the main.
- `delete` of a main leaves its instances as they are; `delete` of an instance removes its objects with it.

Components may not be available in every workspace; an edit that uses them there is refused.

## Font Size

Set `font_size` on add or update ops: `xs`, `s`, `m` (default), `l0`, `l1`, `l2`; `text` also takes `l3`–`l8`. Wireframe elements stop at `l2`, and tables, stacks and cards at `l0`. A stack's `font_size` sizes its cards and re-snaps its height to their rows, as in Whimsical; a card in a stack takes none, as the stack sizes it.

## Colors

Built-in: `blue`, `red`, `green`, `orange`, `purple`, `yellow`, `silver`. See `how_to("colors")` for aliases.

You can also pass CSS hex like `#7D82B8`: snapped to the nearest palette color, with the resolved key returned in the response's `color_changes`. See `how_to('colors')` for details.

---

## Doc Editing

First `fetch` the doc to see its text and block IDs. Every doc operation writes markdown, except that `replace_text`'s `old` is plain text as the doc reads.

### Change Words in Place

For a typo, a renamed term or a reworded sentence, use `replace_text`. It changes only the text it matches, so the comments, links, mentions and formatting around it stay:

```json
edit_doc({
  "doc_id": "<doc_id>",
  "operations": [{"op": "replace_text", "old": "exprot", "new": "export"}]
})
```

`old` is the text as `fetch` shows it: links and mentions by their titles, no markdown. It must appear once; set `all: true` to replace every occurrence, or `block_id` to search one block (a table's ID searches its cells). `new` is inline markdown, written as is in a code block. See `how_to('doc')` for the details.

### Update a Block

```json
edit_doc({
  "doc_id": "<doc_id>",
  "operations": [
    {"op": "update_block", "id": "<block_uuid>", "markdown": "Updated **text** here"}
  ]
})
```

`update_block` merges the markdown onto the block rather than rebuilding it: words you keep keep their comments, links and mentions. Pass `expect` with the block's text as you read it, and the update is refused if the block changed since:

```json
{ "op": "update_block", "id": "<block_uuid>", "markdown": "Ship **Q4**", "expect": "Ship Q3" }
```

`update_block` refuses table blocks: edit table content with `update_cells`, `add_rows`, `remove_rows`, `add_columns`, or `remove_columns` instead (see Doc Tables below).

### Insert After a Block

```json
{ "op": "insert_after_block", "id": "<block_uuid>", "markdown": "## New Section\n\nParagraph below." }
```

Multi-line markdown creates multiple blocks.

### Append to End

```json
{ "op": "append_blocks", "markdown": "## Conclusion\n\nFinal thoughts." }
```

### Delete a Block

```json
{ "op": "delete_block", "id": "<block_uuid>" }
```

### Replace All Content

Replaces the entire doc body (title is preserved):

```json
{ "op": "replace_content", "markdown": "# New content\n\nStarting fresh." }
```

### Doc Tables

Tables in docs are read as CSV and can be created via markdown pipe tables. `fetch` renders table blocks as CSV automatically.

**Create a table** (via markdown in any block operation):

```json
{
  "op": "append_blocks",
  "markdown": "| Name | Status | Owner |\n|------|--------|-------|\n| Auth | Done | Alice |\n| Search | WIP | Bob |"
}
```

**Edit cells** by row/col index (0-based, row 0 = header):

```json
{
  "op": "update_cells",
  "id": "<table_block_id>",
  "cells": [
    { "row": 1, "col": 1, "value": "Complete" },
    { "row": 2, "col": 1, "value": "In Progress" }
  ]
}
```

**Add rows** via CSV, a row per line: quote a cell that contains a comma, and double a quote inside it. A row with more cells than the table has columns is refused; see `how_to("table")`:

```json
{ "op": "add_rows", "id": "<table_block_id>", "csv": "Export,TODO,Carol\nDeploy,TODO,Dave" }
```

Optional `after` param specifies insertion point (default: append at end).

**Remove rows** by index:

```json
{ "op": "remove_rows", "id": "<table_block_id>", "indices": [2, 3] }
```

**Add columns** with header names:

```json
{ "op": "add_columns", "id": "<table_block_id>", "headers": ["Priority", "Due Date"] }
```

Optional `after` param specifies insertion point (default: append at end). Optional `widths`, one per header, sets the new columns' widths; without it they fit their text.

**Set column widths**, one per column in order, `null` keeping one:

```json
{ "op": "set_widths", "id": "<table_block_id>", "widths": [90, null, 320] }
```

**Remove columns** by index:

```json
{ "op": "remove_columns", "id": "<table_block_id>", "indices": [2] }
```

## Fields by object

Every field of an `add` or `update` either takes effect or is refused. A field the object doesn't take refuses the whole batch with a 400 that names the field, the object and the fields it takes, and nothing is written; a misspelled field, or one sent as `null`, is refused the same way. An `update` is checked against the object its id names, a `temp_id` from an `add` in the same call included.

| Object                                                              | Add fields                                                                                                                                                                                                                        | Update fields                                                                                                                                                                                                                                       |
| ------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| shape (`shape`)                                                     | `text`, `url`, `color`, `deco`, `no_fill`, `shape_type`, `font_size`, `text_align`, `vertical_align`, `icon_name`, `icon_deco`, `rotation`, `parent_object_id`, `x`, `y`, `width`, `height`, `placement`                          | `text`, `url`, `color`, `deco`, `no_fill`, `shape_type`, `font_size`, `text_align`, `vertical_align`, `icon_name`, `icon_deco`, `rotation`, `x`, `y`, `width`, `height`                                                                             |
| text (`text`)                                                       | `text`, `url`, `color`, `bg_deco`, `font_size`, `text_align`, `parent_object_id`, `x`, `y`, `width`, `height`, `placement`                                                                                                        | `text`, `url`, `color`, `bg_deco`, `font_size`, `text_align`, `x`, `y`, `width`, `height`                                                                                                                                                           |
| sticky note, added as `sticky` (`simple-note`)                      | `text`, `url`, `color`, `font_size`, `autosize_text`, `show_author`, `text_align`, `parent_object_id`, `x`, `y`, `width`, `height`, `placement`                                                                                   | `text`, `url`, `color`, `font_size`, `autosize_text`, `show_author`, `text_align`, `x`, `y`, `width`, `height`                                                                                                                                      |
| icon (`icon`)                                                       | `text`, `color`, `deco`, `icon_name`, `lock_source_size`, `font_size`, `text_align`, `rotation`, `parent_object_id`, `x`, `y`, `width`, `height`, `placement`                                                                     | `text`, `color`, `deco`, `icon_name`, `lock_source_size`, `font_size`, `text_align`, `rotation`, `x`, `y`, `width`, `height`                                                                                                                        |
| link (`link`)                                                       | `text`, `url`, `snapshot`, `color`, `font_size`, `text_align`, `parent_object_id`, `x`, `y`, `width`, `height`, `placement`                                                                                                       | `url`, `text`, `snapshot`, `color`, `font_size`, `text_align`, `x`, `y`, `width`, `height`                                                                                                                                                          |
| connector, added as `conn` (`connector`)                            | `from_id`, `to_id`, `from_pos`, `to_pos`, `from_rel`, `to_rel`, `from_block_id`, `to_block_id`, `labels`, `text`, `color`, `deco`, `bg_deco`, `connector_type`, `hops`, `from_endpoint`, `to_endpoint`, `font_size`, `text_color` | `from_id`, `to_id`, `from_pos`, `to_pos`, `from_rel`, `to_rel`, `from_block_id`, `to_block_id`, `route`, `labels`, `text`, `color`, `deco`, `bg_deco`, `connector_type`, `hops`, `from_endpoint`, `to_endpoint`, `font_size`, `text_color`, `edges` |
| code block (`code`)                                                 | -                                                                                                                                                                                                                                 | `text`, `font_size`, `syntax`, `line_numbers`, `x`, `y`, `width`, `height`                                                                                                                                                                          |
| frame or section (`frame`)                                          | `frame_type`, `text`, `color`, `parent_object_id`, `placement`, `x`, `y`, `width`, `height`                                                                                                                                       | `frame_type`, `text`, `color`, `deco`, `clip_content`, `orientation`, `fold`, `status_bar`, `keyboard`, `x`, `y`, `width`, `height`                                                                                                                 |
| group (`group`)                                                     | -                                                                                                                                                                                                                                 | `x`, `y`, `width`, `height`                                                                                                                                                                                                                         |
| main component (`component`)                                        | -                                                                                                                                                                                                                                 | `text` (its name), `x`, `y`, `width`, `height`                                                                                                                                                                                                      |
| component instance (`instance`)                                     | -                                                                                                                                                                                                                                 | `x`, `y`, `width`, `height`                                                                                                                                                                                                                         |
| stack (`stack`)                                                     | `label`, `color`, `font_size`, `x`, `y`, `width`, `height`, `placement`                                                                                                                                                           | `label`, `label_markdown`, `color`, `font_size`, `x`, `y`, `width`, `height`                                                                                                                                                                        |
| note card, added as `task` (`note`)                                 | `title`, `text`, `description`, `color`, `font_size`, `assignee`, `tags`, `parent`, `stack_index`, `x`, `y`, `width`, `height`, `placement`                                                                                       | `title`, `text`, `description`, `color`, `font_size`, `assignee`, `tags`, `parent`, `stack_index`, `x`, `y`, `width`, `height`                                                                                                                      |
| image, file or HTML view, added as `image` or `html` (`attachment`) | `data`, `url`, `html`, `file_name`, `frame`, `frame_type`, `text`, `rotation`, `parent_object_id`, `x`, `y`, `width`, `height`, `placement`                                                                                       | `data`, `html`, `file_name`, `frame_type`, `orientation`, `fold`, `status_bar`, `keyboard`, `text`, `color`, `frame`, `rotation`, `flip`, `crop`, `x`, `y`, `width`, `height`                                                                       |
| table (`fresh-table`)                                               | `markdown`, `columns`, `rows`, `styles`, `head_color`, `head_style`, `table_style`, `placement`, `parent_object_id`, `x`, `y`                                                                                                     | `font_size`, `x`, `y`, `width`, `height`                                                                                                                                                                                                            |
| mind map node (`mindmap`)                                           | -                                                                                                                                                                                                                                 | `text`, `url`, `color`, `deco`, `icon_name`, `icon_deco`, `icon_placement`, `data`, `file_name`                                                                                                                                                     |
| sequence-diagram participant (`sd-actor`)                           | -                                                                                                                                                                                                                                 | `text`, `color`                                                                                                                                                                                                                                     |
| sequence-diagram message (`sd-message`)                             | -                                                                                                                                                                                                                                 | `labels`, `text`, `color`, `hops`, `deco`, `bg_deco`, `font_size`, `text_color`, `from_endpoint`, `to_endpoint`                                                                                                                                     |
| wireframe button or link (`w-button`)                               | -                                                                                                                                                                                                                                 | `text`, `color`, `deco`, `font_size`, `text_align`, `state`, `icon_name`, `icon_placement`, `x`, `y`, `width`, `height`                                                                                                                             |
| wireframe tag (`w-tag`)                                             | -                                                                                                                                                                                                                                 | `text`, `color`, `deco`, `font_size`, `text_align`, `icon_name`, `icon_placement`, `x`, `y`, `width`, `height`                                                                                                                                      |
| wireframe input or textarea (`w-input`)                             | -                                                                                                                                                                                                                                 | `text`, `label`, `color`, `font_size`, `state`, `icon_name`, `icon_placement`, `x`, `y`, `width`, `height`                                                                                                                                          |
| wireframe dropdown (`w-dropdown`)                                   | -                                                                                                                                                                                                                                 | `text`, `label`, `items`, `color`, `font_size`, `state`, `x`, `y`, `width`, `height`                                                                                                                                                                |
| wireframe checkbox or radio group (`w-group`)                       | -                                                                                                                                                                                                                                 | `label`, `items`, `color`, `font_size`, `x`, `y`, `width`, `height`                                                                                                                                                                                 |
| wireframe tabs (`w-tabs`)                                           | -                                                                                                                                                                                                                                 | `items`, `color`, `font_size`, `icon_placement`, `x`, `y`, `width`, `height`                                                                                                                                                                        |
| wireframe toggle (`w-toggle`)                                       | -                                                                                                                                                                                                                                 | `color`, `state`, `font_size`, `x`, `y`                                                                                                                                                                                                             |
| wireframe tooltip (`w-tooltip`)                                     | -                                                                                                                                                                                                                                 | `text`, `color`, `font_size`, `x`, `y`, `width`, `height`                                                                                                                                                                                           |
| wireframe annotation (`w-annotation`)                               | -                                                                                                                                                                                                                                 | `text`, `color`, `deco`, `font_size`, `x`, `y`, `width`, `height`                                                                                                                                                                                   |
| wireframe slider, progress bar or stars (`w-slider`)                | -                                                                                                                                                                                                                                 | `label`, `color`, `font_size`, `value`, `x`, `y`, `width`, `height`                                                                                                                                                                                 |
| wireframe shape (`w-shape`)                                         | -                                                                                                                                                                                                                                 | `color`, `deco`, `no_fill`, `icon_name`, `x`, `y`, `width`, `height`                                                                                                                                                                                |
| wireframe lorem or block text (`w-lorem`)                           | -                                                                                                                                                                                                                                 | `color`, `font_size`, `text_align`, `x`, `y`, `width`, `height`                                                                                                                                                                                     |
| wireframe divider, added as `divider` (`w-divider`)                 | `from`, `to`, `color`, `deco`, `parent_object_id`                                                                                                                                                                                 | `from`, `to`, `color`, `deco`, `x`, `y`, `width`, `height`                                                                                                                                                                                          |

A few rules a list can't say:

- `url` on a shape, text or sticky note links its `text`, so it needs `text` in the same op. A link's `url` is its destination and stands alone.
- `deco` takes what the object's style picker offers: shapes `fill`, `outline`, `dashes` (braces no `fill`); connectors `outline`, `dashes`, `fill` (thin, dashed, thick); icons `multicolor`, `fill`, `outline`; plain frames and sections `fill`, `outline` (a white frame outlined turns light gray, a light gray one filled turns white, as in Whimsical); mind map nodes `outline`, `dashes`; sequence-diagram messages `outline`, `dashes`, `fill`; wireframe buttons `fill`, `outline`, `underline`, tags and annotations `fill`, `outline`, shapes `fill`, `outline`, `dashes`, dividers `outline`, `dashes`.
- A mind map node's `text`, `color` and `deco` change as `edit_mindmap` changes them: the map is laid out again and a color passes down the branch. Move a node with `edit_mindmap`.
- A mind map node update takes an image, shown above its text as Add image in Whimsical, with one of `data`, `image_url` or `attachment_id`, and optionally `file_name`: a new image replaces the old one, uncropped, and the map is laid out again.
- A sequence diagram's participants and messages are laid out as a whole: rename and recolor them here, or use `edit_sequence_diagram`.
- A table's cells and settings change through an update with `type: "table"` (see `how_to('table')`).
- `parent_object_id` on an add needs `x` and `y` (divider adds use their derived endpoint rect instead) placing the object in that frame, section or group: an object wholly outside a frame is refused, as the frame would hide it.
- `icon_placement` takes `left` and `right`; `top` too on wireframe tabs and mind map nodes. Wireframe tabs show an icon per tab, which `icon_name` can't set.
- Every object but mind map nodes and cards takes `locked` in an update of its own: `true` locks it and `false` unlocks it, as Lock in Whimsical does, a group's members with it. Fetch prints each object's `locked`. A locked object refuses every other change, so unlock it first.
- Text objects take `bg_deco` as connectors do: `white` puts a white plate behind the text, as Background in Whimsical, and `null` on an update removes it. The box grows by the plate's padding (12 px a side, 8 px top and bottom) so the text stays where it is.
- A frame update takes the frame toolbar's settings. Plain frames and sections take `clip_content` (`false` lets content show past the edge). Phone and tablet frames take `orientation` (`portrait`, `landscape`), `status_bar` and `keyboard` (`true` shows them), and iPhone Duo frames `fold` (`closed`, `open`, `partially-folded`); turning or folding a device resets it to the turned device's size. A setting the frame type doesn't show is refused. A detailed fetch prints each frame's settings.
- A shape takes `vertical_align` (`top`, `center`, `bottom`; `null` clears it), and `icon_deco` (`fill`, `outline`, `multicolor`) for the icon `icon_name` gives it. An update's `shape_type` changes its kind, keeping its text and size; the kind must offer its deco (braces have no fill).
- A code block update takes `syntax`, the language it's highlighted as (`auto`, `plain`, `bash`, `basic`, `c`, `clojure`, `cpp`, `csharp`, `css`, `dart`, `dockerfile`, `elixir`, `go`, `graphql`, `groovy`, `hcl`, `html`, `java`, `javascript`, `json`, `kotlin`, `less`, `lua`, `makefile`, `markdown`, `mermaid`, `objectivec`, `perl`, `php`, `powershell`, `python`, `r`, `regex`, `ruby`, `rust`, `sass`, `scala`, `scss`, `shell`, `solidity`, `sql`, `svg`, `swift`, `toml`, `typescript`, `vbnet`, `xml`, `yaml`, `zig`), and `line_numbers` (`true` shows them). A detailed fetch shows both.
- A web link takes `snapshot`, the page shown as Snapshot in Whimsical shows it: `thumbnail`, `desktop_head`, `desktop_full`, `mobile_head` or `mobile_full`. The page is captured once the link is saved, which can take a while; a capture that fails leaves the link saved without it, and the reply says so. `snapshot: null` removes it, and the link is a plain link again. A detailed fetch shows a link's `snapshot`.
- An icon takes `lock_source_size`: `true` always draws its compact version, whatever its size, as "Always draw compact version" in Whimsical; `false` picks the version that fits its size again.
- A sticky note takes `show_author` (`false` hides who wrote it) and `autosize_text` (`true` fits its text's size to the note, as new notes do; `false` keeps the size it has now). `font_size` turns `autosize_text` off, so don't send both.
- A wireframe slider, progress bar or stars takes `value`, how full it is in percent (0 to 100); stars fill to the nearest whole star, one per 20. Fetch shows it as `[value: 70]`.
- Shapes (not braces) and wireframe shapes take `no_fill`: `true` draws only the outline, as Transparent in Whimsical, and turns a `fill` deco into `outline`; `false` fills it again. A detailed fetch shows `no_fill: true` in its props.
- An image update replaces its file, as Replace image in Whimsical, with one of `data`, `image_url` (an image add's `url`) or `attachment_id`, and optionally `file_name`: the new image is fitted where the old one showed, keeping its frame, turn and flip, and its crop is dropped.
- An image update takes `flip: true`, which mirrors it left to right as Flip horizontal in Whimsical (send it again to undo), and `crop`, `{x, y, width, height}` in the pixels of the whole image as it shows, turned and flipped: the image keeps its scale, so its box shrinks to the part, as Crop in Whimsical. `crop: null` shows the whole image again. A detailed fetch shows a cropped image's `crop`.
- Shapes, icons and images take `rotation`: 0, 90, 180 or 270 degrees clockwise, as Rotate in Whimsical turns them a quarter at a time. An update turns the object about its centre, its width and height swapped, and attached connectors follow; on an add, `x` and `y` are the turned object's top-left. Fetch shows a turned object's `rotation` in its props.
- Every object but mind map nodes and cards in a stack takes `layer` on update, as Arrange in Whimsical: `front` and `back` draw it above or below everything else in its frame, group or section (the board, at the top level), `forward` and `backward` move it past the next object there. Children always draw above their container. One edit changes the layer of at most 100 objects.

Checkbox and radio groups keep state per option: object-level `state` updates (including null) are refused. Per-option editing is not supported here yet.

A mind map node's `url` is its own link, separate from links in its text: omit it to keep it, `null` clears it, and a string sets it (`example.com` becomes `http://example.com`); blank values are refused. See `how_to("mindmap")`.

## Structural flowchart edits

`edit_flowchart` inserts, deletes and updates a flat flowchart in place, on the top level or inside one section, frame or group (where new nodes go too; a section grows to hold the chart, a frame too small for it refuses), retaining IDs, with optional direction and explicit `allow_split:true` for splits. Shape text/kind/color/deco and connector text/labels/color/deco/ends can be edited; null, geometry, parent and raw-data fields are refused. Connector text and labels actions across updates and inserted edges share the 256 KiB UTF-8 / 4,096-line limit. Input, projected and write items (indirect, palette and pointer writes included) are each capped at 500. No nested charts, shapes inside shapes, charts across containers or in a component or instance, loose/table ends, reparenting or update rewiring. Layout preserves an exact original survivor top-left, else the old bounds centre, without snapping, then moves the chart only to keep it inside its section or frame. Fetch before retrying any failed/uncertain operation. Full contract and examples: `how_to('edit-diagram')`.

## Addressed board content

Read `fetch({"id":"<board>","object_id":"<object>"})` first. This mode defaults to Markdown and gives stable block IDs, the profile and `locked`.

```json
{
  "board_id": "<board>",
  "operations": [
    {
      "op": "edit_content",
      "id": "<object>",
      "operations": [
        {
          "op": "update_block",
          "id": "<block>",
          "markdown": "Review the **updated** plan",
          "expect": "Review the plan"
        },
        { "op": "insert_after_block", "id": "<block>", "markdown": "- Confirm scope\n- Check links" },
        { "op": "append_blocks", "markdown": "Next step" },
        { "op": "delete_block", "id": "<obsolete-block>" }
      ]
    }
  ]
}
```

Nested operations run in submitted order on projected content. The whole call is checked before content writes. Several objects may share a call, but `edit_content` cannot be mixed with other outer operation kinds. Limits per call: **500 nested operations and 102400 Markdown and `expect` characters**, across all objects.

`expect` omitted means no guard; `expect:""` guards an empty block. It accepts plain text or the exact fetched Markdown. `exact` omitted/false follows doc merge rules: unchanged words retain their links, mentions, highlights and comments. `exact:true` lets Markdown decide everything the dialect can write. Null refuses. `update_block` with `markdown:""` clears; empty insert/append refuses. Deleting the last block leaves a blank paragraph, never deletes the object.

Stack titles: `fetch(object_id)` prints the whole title Markdown without block IDs. Use `update` with `label_markdown` (exclusive with `label`); italic, strike, code, highlight and mentions/item refs are supported, but bold, headings and newlines refuse. Empty clears, keeping the internal title ID. Literal `label` merges onto the existing title, keeping identity and unchanged formatting/mentions and reporting losses.

What each object type allows:

| Objects                          | Allowed structure                                                                                                                                                                               |
| -------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| text, shape, simple-note         | Paragraphs, headings, lists, checklists, code blocks and soft returns                                                                                                                           |
| mindmap, icon, w-tooltip         | Paragraphs, headings, lists and checklists; no code blocks or soft returns                                                                                                                      |
| attachment (image/video)         | Paragraphs, headings, lists and checklists; no soft returns/code; add to blank, edit or clear the caption; file identity and frame setting stay                                                 |
| w-annotation                     | Paragraphs, headings, lists, checklists and soft returns; author/attachment metadata stays                                                                                                      |
| link                             | Paragraphs only; URL and preview stay                                                                                                                                                           |
| note card                        | Full expanded-editor body, not just its compact title; title can be updated or cleared, never deleted or converted; no title newlines, bold or code                                             |
| w-button, w-tag                  | One paragraph label: update/clear only, one logical line                                                                                                                                        |
| w-input (single-line)            | Optional title and one value paragraph: update/clear only, no newlines                                                                                                                          |
| w-input (multiline)              | Optional title: update/clear only; paragraph body: update/insert/append/delete, including soft returns; no headings/lists/code                                                                  |
| w-dropdown                       | Optional title and first paragraph value: update/clear only; options after value: update/insert/append/delete, one line each; cannot insert before value or delete the last option              |
| w-group (checkbox/radio), w-tabs | Paragraph options: update/insert/append/delete, one line each; keep at least one option; selected (including disabled-selected group) options cannot be deleted. Group title: update/clear only |
| w-slider                         | Existing title only: update/clear, one logical line                                                                                                                                             |

Connector labels allow paragraphs, headings, lists and checklists, with the inline formatting the App allows in connector labels but no soft returns or code blocks. Target an existing label ID from fetch, even when the connector has only one label:

```json
{
  "board_id": "<board-id>",
  "operations": [
    {
      "op": "edit_content",
      "id": "<connector-id>",
      "label_id": "<label-id>",
      "operations": [{ "op": "update_block", "id": "<block-id>", "markdown": "**Yes**" }]
    }
  ]
}
```

Labels are created/moved with scalar `labels` patches, not `edit_content`. The label ID, anchor and creation marker stay unchanged. A blank label is removed and reported in `removed_label_ids`, never the connector. Removal is terminal: any later nested or outer content operation on that label refuses the whole call, so it cannot be resurrected. A different label may still be edited. Legacy connectors need their labels-format upgrade saved first. Reads without `label_id` show all labels in drawn order; `label_id` on another object type refuses.

Inline formatting uses each object's App capabilities and the doc Markdown dialect (`how_to('doc')`). Unsupported stored blocks remain readable and untouched. Other attachment categories (file labels) and legacy `image` objects remain read-only here. Caption edits never rename/replace the file or change its frame setting; normal caption geometry/parenting still applies. Other unsupported types remain read-only. Tag support alone never enables editing. Older or recovered content stays read-only until repaired in Whimsical.

Wireframe reads print `title`, `value`, `label`, `body` or `option` roles, with `selected:true/false` for options. Roles come from stored content, never caller-supplied attributes. Clearing a title/value/label keeps its ID, tag and order. Inserts after a multiline input/group title start the body/options; inserts after a dropdown value start its options. Tabs and radio groups use the App's shared span/selection normalization; normalized sibling changes appear in the reply. To delete a selected option, first change selection in Whimsical; option attributes are not writable here.

Object comment threads stay. Inline anchors follow retained text; destructive edits with unproven anchor outcomes refuse. Direct locks, locked note stacks and locked indirectly changed objects refuse before writes. Content resizing uses the normal board drawing and parenting path; the reply names changed/added/removed block IDs by nested operation index, final Markdown, re-parented objects and drawing failures. If a save is partial or uncertain, do not replay a saved/possibly saved insert; fetch and reconcile first.
