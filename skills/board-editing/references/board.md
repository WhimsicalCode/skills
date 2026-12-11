# Freeform Boards (Sketches, Whiteboards, Hand-Drawn Notes)

## When to use a freeform board

Use a freeform board whenever the user wants **absolute spatial control** instead of an auto-layout diagram:

- recreating a hand-drawn note or photographed whiteboard
- transcribing a sketch where left/right/top/bottom positions matter
- arbitrary text + shape + line layouts that don't map to a flowchart, mindmap, or wireframe
- molecule diagrams, circuits, math diagrams, lecture sketches

If the source is a flowchart, mindmap, sequence diagram, or wireframe, add it with `add_board_content` instead: those auto-layout.

## Creating the board and its items

Create the board with `create_resource`, then place items with `edit_board`'s add operations, up to 500 per call:

```json
create_resource({ "resource_type": "board", "title": "PART A: PREP" })
```

```json
edit_board({
  "board_id": "<board_id>",
  "operations": [
    { "op": "add", "type": "text", "text": "PART A: PREP",
      "x": 0, "y": 0, "font_size": "l2", "temp_id": "title" },

    { "op": "add", "type": "text", "text": "MATERIALS",
      "x": -200, "y": 80, "font_size": "l1" },

    { "op": "add", "type": "shape", "shape_type": "rect", "text": "IPA",
      "x": -200, "y": 160, "width": 120, "height": 60, "temp_id": "ipa" },
    { "op": "add", "type": "text", "text": "Volume: 100 mL",
      "x": -200, "y": 230 },
    { "op": "add", "type": "text", "text": "Density: 0.786 g/mL",
      "x": -200, "y": 260 },

    { "op": "add", "type": "shape", "shape_type": "rect", "text": "EG",
      "x": 200, "y": 160, "width": 120, "height": 60, "temp_id": "eg" },
    { "op": "add", "type": "text", "text": "Volume: 50 mL",
      "x": 200, "y": 230 },

    { "op": "add", "type": "conn", "from_id": "ipa", "to_id": "eg" },

    { "op": "group", "ids": ["ipa", "eg"] }
  ]
})
```

`temp_id` lets later operations in the same call reference earlier ones (e.g. for connectors and groups). Groups must reference at least 2 ids. Call `fetch` to read back full state.

### Field naming (important)

All field names use **snake_case**, not camelCase: `shape_type`, `from_id`, `to_id`, `temp_id`, `font_size`, `icon_name`, `icon_placement`, `text_align`. Sending `shapeType`/`fromId` etc. is refused, naming the field and the fields the item takes (see `how_to('edit')`, Fields by object).

### Don't invent connectors

Only add `conn` items for arrows or lines that are actually visible in the source. When recreating a hand-drawn note, free-floating labels are plain `text` items, not connectors.

## Editing a board after creation

The same `edit_board(board_id, operations)` call also updates, deletes, and groups existing items. See `how_to('edit')`.

## Coordinates

- `(0, 0)` is a fine starting point on a fresh board; use any signed integer for x/y.
- `x`/`y` are the **top-left** corner of the object: `fetch` reads back the same `rect.x`/`rect.y` you wrote.
- Approximate spacing: ~120 px row gap, ~200 px column gap reads cleanly. Use larger gaps for sections.
- Omit `width`/`height` to use defaults; set them when you need a specific aspect ratio.

## Text formatting

The `text` field on `text`, `shape`, and `sticky` items is parsed as **markdown**. Put rich formatting inside the item's text rather than splitting one entity across multiple items.

Supported markdown:

- `**bold**`, `*italic*`, `` `code` ``
- `- bullet` (or `* bullet`): one block per line; indent four spaces for nested bullets
- `1. numbered`: ordered list
- `- [ ] todo` / `- [x] done`: checklist items
- `[label](https://example.com)`: inline external link
- `# heading`, `## heading`, `### heading`: three heading levels
- ` ``` ` fenced code blocks (kept as code blocks for `type:text`; rendered as plain text for `shape` / `sticky`)
- Multiple lines, blank lines between paragraphs

Notes:

- One item per entity (one Linear issue, one card, one task). The fact that an issue has a title, body, and footer is not a reason to split it into three items: that's what the markdown is for.
- If you pass an `url` field, the entire `text` becomes the link's label and any markdown inside it stays literal. For inline links inside body text, drop `url` and use `[label](https://example.com)` syntax in `text` instead.
- For sticky notes specifically, also see `how_to('sticky-notes')`.

## Available primitives

- `text`: plain text label. Use `font_size` (`xs`, `s`, `m`, `l0`, `l1`, `l2`) for headings. Pass `url` to wrap the text in an inline hyperlink.
- `shape`: `rect` (default), `pill`, `ellipse`, `diamond`, `parallelogram`, `hexagon`, `triangle`, `cylinder`, `cloud`, `star`, `trapezoid`, `left-brace`, `right-brace`. Pass via `shape_type`. Pass `color` for a fill (defaults to `deco: fill` automatically); pass `deco: outline` for an unfilled shape.
- `sticky`: sticky note. Set `color` for the fill (stickies are always filled).
- `conn`: connector. In `edit_board`, give each end an existing/temp id (`from_id` / `to_id`) or a loose board position (`from_pos` / `to_pos`, each `{x,y}`). The `create` tool's `data.items` still requires `from_id` and `to_id`. `connector_type`: `elbow` (default) or `straight`. `hops`: `gap` (default) breaks the line below at crossings, `arc` arcs over it, `none` draws nothing over lines below. `deco: dashes` for a dashed line. Omit `bg_deco` by default: the line already breaks around its label. Use `bg_deco: white` only for a label over a shape's edge, an image or a coloured area. `from_endpoint`/`to_endpoint` draw the ends, such as arrowheads and ERD crow's feet (omit both for a plain line with no ends; see `how_to('edit')` for the list).
  `edit_board` can set `text` on a connector with at most one label; `""` removes the label. With several labels, use `labels` patches by ID: `[{"op":"update","id":"LABEL","text":"retry"},{"op":"add","text":"later","at":0.75}]`. Remove with `op:"remove"` and the ID, or blank replacement text. Never send `text` and `labels` together. Creation accepts only add actions; `labels:[]` is a no-op. Connector creation takes `font_size`; updates take `connector_type`, and both take connector-wide `text_color` (null resets). See `how_to("edit")` for label positions and the style combinations it refuses.
- `icon`: pass the icon name in `icon_name`. Without `icon_name`, `text` is the name; with both, `text` is the label. `create` refuses an icon with neither; `edit_board` draws a `star`. A name that matches no icon is refused, and an alias is stored as the icon it names. See `how_to('icons')`.
- `link`: link card. Pass a non-blank URL in `text`, or pass `url` with an optional `text` label. Explicit `url` takes precedence. On update, `text` changes only the label; use `url` to change the destination. (For inline linked text inside a `shape`/`sticky`/`text`, use the `url` field on that primitive instead.)
- `image`: an image file, such as a screenshot. Pass it in `edit_board` as a base64 data URI in `data` (`data:image/png;base64,…`), or its http(s) URL in `url`; `create` doesn't take images. See `how_to('edit')`.
- `task`: card with title, color, assignee, tags, and an optional Markdown `description`. Pass `title`, `assignee` (display name), and `tags` (label strings; a new label creates the tag). Set `parent` to a stack id to drop the card into a kanban column, or `null` to detach it. Creates a note card, which fetch lists as `note`; a sticky note is `sticky`. Note cards support title, color, assignee/null, tags/empty, geometry, stack placement, and in-place Markdown `description` updates. `description` replaces the whole body; omit it to preserve the body or pass `""` to clear it. The card ID and title stay intact. Fetch a note card by its own ID to read its body. Note cards can be edited alongside other board objects and deleted by ID. Grouping, text-based edits, and note references are not supported for note cards.
- `stack`: kanban-style column that auto-arranges its card children in a grid. Pass `label` for the column title. Existing titles take exclusive `label_markdown` for whole-title Markdown replacement (no bold/newlines); literal `label` preserves identity and unchanged formatting. `fetch(object_id)` reads the title as Markdown without block IDs. Add cards by emitting `task` ops with `parent: '<stack-id-or-temp-id>'`; the newest goes on top, unless the op gives `stack_index` (0 is the top), which also moves a card already in the stack. The column doesn't grow: it shows as many cards as its size fits and hides the rest, which the edit's reply and `fetch` name (`[+N hidden by overflow: …]`). Make it taller to show them.

Add tables with `edit_board(board_id, [{ "op": "add", "type": "table", ... }])` or `add_board_content(type:'table')`: see `how_to('table')`.

See `how_to('edit')` for the full add-op schema, including `temp_id` chaining for connectors and group ops.

## Verification loop

After creating, fetch the board as an image to check the layout against the source:

```json
fetch({ "id": "<board_id>", "image": true })
```

Iterate with more `edit_board` calls (move/resize/delete) until it matches.

## Tips for recreating hand-drawn input

- Preserve approximate spatial relationships, not pixel-perfect positions. A clean grid usually reads better than a literal copy.
- Headings → `text` with `font_size: "l1"` or `"l2"`.
- Boxed labels in the source → `shape` with `shape_type: "rect"`. Plain labels → `text`.
- Annotations next to a diagram → place them within ~80 px of the related object.
- Do **not** invent connectors that aren't in the source. Use plain `text` for free-floating labels.

## Reading diagram scopes and images

`fetch` takes a diagram's root ID in `scope`, or the ID of any member, connectors and sequence messages included. A root ID names its own diagram. A member ID in more than one diagram or container, such as one in a diagram inside a section, reads the diagram, and the reply names the others: pass another's root ID to read it. A `scope` that is in no diagram or container, such as a frame or a lone shape, reads that object and what's inside it, and the reply says so. `find_replace` and `delete_by_text` are stricter, as they write: their `scope` must name one diagram, and an ambiguous or non-diagram ID is refused with the candidate roots. A hidden mind-map node's ID names its map, but the read leaves hidden nodes out.

A scoped text read starts with the diagram the scope resolved to and the ID you gave. Flowchart rows in the overview and scoped flowchart headers print a direction, `TD`, `LR`, `BT` or `RL`, worked out from the arrows on the board rather than stored; `TD` when the arrows don't show one.

A sequence diagram's scope reads the whole diagram, without hidden messages or diagrams joined to it only by hidden messages. `cursor`, `select_kinds`, `grep_text`, `select_ids`, `expand_groups` and `limit` don't apply to it: each is ignored, and the reply says so. `detail` is accepted: detailed messages print their label facts and style as connectors do. `spatial: true` is ignored too, as on every read without spatial facts.

With `image: true`, give at most one of `scope`, `crop_ids` and `viewport`. A scope's image shows every visible member, connectors included. `crop_ids` must not be empty, and every ID must be a visible object on this board; repeated IDs count once. Cropping to a connector shows it and its labels, not the shapes it joins. Cropping to a container shows what's inside it. When the selected part can't be drawn or is too large, fetch returns an error instead of a picture of the whole board.

Dividers can be added with `type:"divider"` and distinct `from`/`to` board points, or updated by either end. Fetch keeps the stored type `w-divider` and prints both points. Unlike App dragging, remote MCP refuses coincident divider ends; it does not snap or automatically place them. See `how_to("edit")`.

### Rich content in one object

Use `fetch({"id":"<board>","object_id":"<object>"})` for full Markdown blocks and their IDs, then `edit_board` with `edit_content` operations, which can't be mixed with other operation kinds. Text, shapes, sticky notes, mind-map nodes, icons, tooltips, annotations, links, note cards, image/video captions and connector labels each allow their own structure. Connector edits require an existing `label_id`; blanking removes that label only, reported in `removed_label_ids`. Reads print locks; edits preserve object identity and normal geometry/parenting. See `how_to('edit')` for what each object allows, guards and limits.

Image/video attachments allow rich caption edits, even before their first caption save. File identity, metadata and frame setting stay unchanged. Other attachment file labels and legacy `image` captions are read-only here.
