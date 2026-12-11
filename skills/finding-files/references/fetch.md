# Reading Content with Fetch

## Basic Usage

```json
fetch({"id": "<file_id>"})
```

Works with boards, docs, folders, and any file ID.

## Board Reading Strategy

Boards convey meaning through spatial layout, colors, and grouping. Follow this progression:

1. **Overview**: `fetch({"id": "<board_id>"})`, simple mode: groups and object counts
2. **Visual**: `fetch({"id": "<board_id>", "image": true})`, a rendered PNG snapshot
3. **Detailed**: `fetch({"id": "<board_id>", "detail": "detailed"})`, with positions, sizes, colors and palette

## Detail Levels (Boards Only)

| Level              | Fields                                                      | Use Case             |
| ------------------ | ----------------------------------------------------------- | -------------------- |
| `simple` (default) | type, id, parentId, text                                    | Quick overview       |
| `detailed`         | + x, y, width, height, color, styling in `[props]`, palette | Positioning, styling |

Another word for detailed, such as `"full"` or `"verbose"`, reads as `detailed`; any other value is ignored. The reply says which.

`x` and `y` are an object's top left corner in board coordinates, the ones `edit_board` and `viewport` take, also for an object with a `parentId`, such as a flowchart group's member: they are never relative to the parent.

The text column ends with what an object holds beyond its text, in brackets. Free text in them is JSON, so commas can't shift the columns:

| Annotation                                                                                                         | Shown on                                                                                                                                                    | Detail levels |
| ------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------- |
| `[from: {"x":0,"y":0}, to: {"x":240,"y":120}]`                                                                     | dividers (`w-divider`), as board points                                                                                                                     | both          |
| `[url: destination]`                                                                                               | links, unless the label already is the URL                                                                                                                  | both          |
| `[label: "Email"]`                                                                                                 | wireframe elements with a label above them, and stacks                                                                                                      | both          |
| `[options: ["A","B"]]`                                                                                             | checkbox and radio groups, tabs, open dropdowns                                                                                                             | both          |
| `[selected: "Latvia"]`                                                                                             | dropdowns: the value shown when closed                                                                                                                      | both          |
| `[value: 70]`                                                                                                      | wireframe sliders, progress bars and stars: how full, in percent, as `edit_board` and `edit_wireframe` take it                                              | both          |
| `[group: 3 members]`                                                                                               | shapes with objects inside, such as a flowchart's groups: how many, connectors aside                                                                        | both          |
| `[table: 12 rows, 2 cols, header: ["Name","Owner"], rows: [["Ship","Ann"],…], +2 more rows: fetch its id for all]` | tables, whose cells aren't their text: the header and up to the first 10 body rows and 20 columns, each cell up to 200 characters and each table up to 4000 | both          |
| `[props: {"deco":"outline","font_size":"l2"}]`                                                                     | any object with styling: `deco`, `font_size`, `text_align`, `icon_name`, `icon_placement`, `state`, `value`, as `edit_board` names them                     | `detailed`    |

A checkbox group reads as `w-checkbox` and a radio group as `w-radio-button`, the names `add_board_content` and `edit_wireframe` use. A labelled element's text is what's below its label, so `Email user@example.com` reads as `user@example.com [label: "Email"]`.

### Connector labels and ends

Connectors and scoped sequence messages print ordered label IDs/text and both actual end decorations: `A -- B [locked: false] from_endpoint=circle to_endpoint=diamond labels=[{"id":"L","text":"yes"}]`. `--` names no arrow direction. An end App doesn't draw prints as `unknown`. Detailed reads keep raw `anchor` and resolved `offset`. They omit `resolution` when resolved and `fallback` when false; `resolution:"unavailable"` and `fallback:true` remain explicit. Detailed `style` lists only nondefault connector type, hops, colours, line, stored/effective background and font size, and is absent when all are default. An old out-of-range absolute anchor may draw at midpoint; the raw distance is not its drawn offset. Without a drawn path, labels list in UUID order with no offset.

Omitted style fields mean `connector_type:"straight"`, `hops:"none"`, `color:"default"`, `text_color:"default"`, `deco:"outline"`, `bg_deco:null`, `effective_bg_deco:null`, `font_size:"m"`. Sequence messages instead default to `connector_type:"elbow"`, `color:"light-gray"` and `bg_deco:"white"` / `effective_bg_deco:"white"`. These are model defaults, not the board's saved creation presets. Stored and effective backgrounds are both printed whenever they differ (for example a stored white plate on a thick line).

Label output is bounded to 64 labels per connector, 4096 characters per label and 256 KiB UTF-8 per page, with explicit text/label truncation and label totals. Each connector gets its own line, even when two print the same ends and labels. Connectors internal to collapsed groups may stay hidden: use expanded or targeted fetch for their inventory.

Connector rows also print normalized attachment anchors (`fromRel`, `toRel`), table cell ids (`fromBlockId`, `toBlockId`, each `[row-id,column-id]`) where attached, and `route=auto|manual`. Use `edit_board` with `route:"auto"` to reset a manual route. Connectors with both ends loose are omitted from default fetch output; use `select_kinds:["connector"]` to include them.

### Object locks

Every board object returned says whether it's locked, in both detail levels and with metadata off. Board rows (objects, collapsed group roots, expanded members, mind-map nodes) have a `locked` column before `text`. Connectors and scoped sequence-diagram participants and messages print `[locked: true]` or `[locked: false]` before their label. Table headers, cards and direct object fetches carry it as described below. A group's lock describes its root only, not its members. Missing stored object locks read as false; file permission locks are separate.

Cards' JSON `text` contains only the Markdown description; `metadata.locked` is always a boolean, even with metadata off, for both direct and linked reads. Table headers include `locked: true/false` beside their dimensions, even with no body rows. Unlock objects in Whimsical before editing; fetch never changes locks. Image responses print no locks.

## Image Mode

```json
fetch({"id": "<board_id>", "image": true})
```

Returns a rendered PNG. Crop options:

```json
fetch({"id": "<board_id>", "image": true, "scope": "<group_id>"})
fetch({"id": "<board_id>", "image": true, "crop_ids": ["<id1>", "<id2>"]})
fetch({"id": "<board_id>", "image": true, "viewport": {"x": 0, "y": 0, "width": 1000, "height": 800}})
```

A `viewport` picture, like one of a link to a board position, draws exactly that rectangle of the board, rounded out to whole board units and cut at its edges, with the connectors that pass through it. It takes a whole number of pixels per board unit, or past 1600 units one pixel per whole number of units, with the rectangle grown right and down to fit, so the longest side is at most 1600 px. The reply says what it covers and at what scale, so pictures of same-size viewports share a scale and tile a large diagram; the image is transparent where nothing is drawn. `scope` and `crop_ids` pictures fit what they name instead.

To check something you just wrote, you don't need fetch: the tools that write a board (`add_board_content`, `edit_board`, `edit_flowchart`, `edit_mindmap`, `edit_sequence_diagram`, `edit_wireframe`, `layout_flowchart` and `arrange_objects`) take `image: true`, and their reply then shows a picture of what the call drew, 40 board units around it included, drawn as a `viewport` is but enlarged at most 2 px per board unit. A diagram edit's picture is of the whole diagram, and `layout_flowchart`'s without `parent_id` of the whole board. When the picture can't be drawn, the reply says why in a note; the write has saved either way.

## Filtering (Boards Only)

### By object/group kind

```json
fetch({"id": "<board_id>", "select_kinds": ["wireframe", "flowchart"]})
```

Object kinds: `shape`, `sticky`, `note` (note card), `text`, `icon`, `frame`, `link`, `task`, `table`, `attachment`, `image`, `w-annotation`, `sd-actor`

Group kinds: `flowchart`, `mindmap`, `wireframe`, `sequence-diagram`, `stack`, `section`

A stack shows as many cards as its size fits. The cards past that stay in it but have no position, so they print no row: the stack's row ends `[+N hidden by overflow: <ids>]`, and a read scoped to the stack names them under its `Scope:` line. Fetch one by its id to read it, or make the stack taller to show them.

### By text content

```json
fetch({"id": "<board_id>", "grep_text": ["login", "auth"]})
```

Case-insensitive text search across object labels.

### By specific IDs

```json
fetch({"id": "<board_id>", "select_ids": ["<id1>", "<id2>"]})
```

## Groups and Compound Diagrams

Compound groups (flowcharts, mindmaps, wireframes, sequence diagrams) are collapsed into summary rows by default. To drill in:

```json
fetch({"id": "<board_id>", "scope": "<group_root_id>"})
```

Or expand all groups flat:

```json
fetch({"id": "<board_id>", "expand_groups": true})
```

A `scope` that isn't in a diagram or group, such as a lone shape or a frame's child, reads that object and what's inside it, and the reply says so. One that's in several (a flowchart inside a section) reads the diagram and names the others. One that names nothing to read, such as a deleted object, another board's or a card hidden by a stack's overflow, is ignored: the whole board is read, and the reply says so.

A flowchart's groups (`add_board_content`'s `groups`, Mermaid subgraphs) are outlined shapes in it: its row reads `(16 shapes in 5 groups; direction: LR, inferred)`, a group's ID scopes the whole flowchart, and each group's members name it as their `parentId`. The direction is read from where the shapes stand and which way the arrows point; it isn't stored.

## Table Drill-In

When fetch shows a `table` object, read its cells with:

```json
fetch({"id": "<table_id>"})
```

Returns full cell contents as markdown with row/column counts. Any other object's ID reads that object and what's inside it on its board, as a link to it does, and a doc block's ID reads the doc from that block. No `board_id` is needed.

## Inputs That Don't Apply

A parameter that doesn't apply to what the ID names, such as `detail` on a doc or `limit` on a folder, is ignored, and the reply ends with a line saying so (`warnings` in structured replies); a default such as `false`, `""`, `[]` or `detail: "simple"` is ignored silently. Without `image: true`, `crop_ids` reads those objects as text, as `select_ids` does, and `viewport` reads the objects in that area. A `limit` over its maximum of 200 reads 200, with a warning line too; below 1 is refused.

## Other Options

| Parameter | Description                                                                                  |
| --------- | -------------------------------------------------------------------------------------------- |
| `limit`   | Max rows (default 50, max 200); a collapsed group is one row                                 |
| `cursor`  | Read the next board or doc page; the reply gives the exact call                              |
| `spatial` | Spatial facts in board text reads, on by default; `false` turns them off (see Spatial facts) |

## Large Boards

Rows come newest first: an object by when it was last edited, a group by its newest member. A `scope` read (a frame or group) lists its rows in reading order instead: top to bottom, then left to right. When a board has more rows than `limit`, the reply says `Showing 50 of 340 rows` and gives the call for the next page:

```json
fetch({"id": "<board_id>", "cursor": "<cursor from the reply>", "select_kinds": ["shape"]})
```

A connector between rows on different pages is listed once, on the page of its earlier end; its other end is the id of a row on another page. A page ends early, with fewer rows than `limit`, when its rows' connectors would pass `limit`, so following every page lists every connector, or when its rows and their connectors would pass about 100,000 characters. A row that alone is longer than that shows the start of its text (of its options, for an element that has them; of its root's text, for a group), marked `[text cut: first N of M characters shown; …]` (`text_cut` in structured replies): fetch the board with that `object_id` to read all of it. A cursor pages the read it came from: its `scope`, `select_kinds`, `grep_text` and `expand_groups` apply, and others given with it are ignored, with a line saying so. A cursor of a `scope` that's gone since reads the whole board from the start. An object edited while you page moves to the front and can be missed, and a group can repeat or change; read again from the start to catch changes. Image reads, `select_ids`, links to an object or area, and a sequence diagram's `scope` have no pages.

## Docs and Folders

```json
fetch({"id": "<doc_id>"})      // Returns doc blocks with UUIDs
fetch({"id": "<folder_id>"})   // Returns folder contents listing
```

Docs return up to 200 blocks in document order in `format: "ednl"` (default) or `"markdown"`. `limit` can lower the page size. `select_kinds`, `grep_text` and `select_ids` also filter doc blocks. When more matching blocks follow, the reply ends with `More blocks follow. Next page: fetch {...}`:

```json
fetch({"id":"<doc_id>","format":"markdown","limit":200,"cursor":"<cursor from the reply>"})
```

A cursor pages the read it came from: its filters, format and linked block apply, and others given with it are ignored, with a line saying so. `cursor` with `select_ids` is refused. A link to a block starts there inclusively; a heading link stays within that section across pages. The cursor continues after the last returned block, exclusively. Pages aren't a snapshot: other insertions, deletions or moves affect what follows; only the unchanged prefix is guaranteed not to repeat or skip blocks. A deleted or no-longer-matching anchor refuses continuation and asks you to read from the start. Cursors from another doc or an older version, and unreadable cursors, are refused. See `how_to("doc")` for block formats and editing.

## Spatial facts (board text)

Board text reads include a `Spatial` section by default, in simple and detailed output. `spatial: false` turns it off and skips the work, and the next-page call keeps it off. Images (including crops), card descriptions, tables, a sequence diagram's `scope`, metadata-only object reads, docs and folders have no spatial facts: `spatial: true` there is ignored, and the reply says so. For facts about particular objects, fetch the board with `select_ids` or `expand_groups`. Null and other non-booleans are refused.

Facts cover everything the read targets (the board, a `scope`, a linked object or an area) **before `select_kinds`, `grep_text`, `select_ids` and paging**, so a fact can name an object that isn't on this page. A collapsed read compares group boxes (each root once, the section's box when it shares a root); an expanded read compares objects. Connectors only take part in the layout facts below. Facts are grouped on one line per subject: `ID [x,y,width,height]: near-right T [x,y,width,height] gap=340; overlaps U [x,y,width,height]`. The subject ID and bounds appear once; each target keeps its own ID and bounds. Bounds are rounded as object rows are; facts and gaps come from the exact boxes. Order is subject, relation, then target.

- `overlaps`: the boxes overlap by more than an edge, and neither is properly inside the other; it is listed under both objects. Equal boxes overlap. Direct structural parent/child protrusions are listed; transitive-only ancestor/descendant overlaps are not.
- `near-right`, `near-left`, `near-below`, `near-above`: the nearest neighbour on that side, 0–500 apart (`gap`) and overlapping across that side, with neither inside the other.
- `strays`: objects properly inside this box that aren't its structural members, directly or transitively through group membership or intra-board parent links (for example, text parented to a shape). Shared edges count as inside; equal boxes don't.
- `stray-of`: the smallest box this object is properly inside, when it isn't a member of it. When it is a member, nothing is listed, even if a larger box also holds it, so `stray-of` isn't the reverse of `strays`.

Layout facts name problems a picture of a large board is too small to show. Read them after drawing or editing, instead of judging labels from an image:

- `crossed-by`: a connector is drawn across this object's text (a frame's title too), such as a label hidden under an arrow. A connector crossing the objects it joins isn't listed.
- `label-overlaps`: this connector's label lies on an object or on another connector's label. The frame, section or group the connector is drawn inside isn't listed.
- `loose-end`: an end of this connector is attached to nothing but lies on (`gap=0`) or within 100 of this object, the nearest one, so it looks joined but won't follow the object when it moves.
- `layout-issues=N`: on a collapsed group's row, how many layout facts about its members (its root too), or connectors between them, aren't listed on this page, each counted on the innermost group that holds it; fetch with `expand_groups: true` to list them.

Layout facts cover visible objects only, with each object's own bounds. A connector attached to nothing prints in no row; the first page of a read without `select_ids`, `select_kinds` or `grep_text` lists its facts. Layout facts have their own 10,000-box and 250,000-step limits: past them the section says `Layout facts skipped (reason=…)` and keeps the other facts. Text cut off by its shape isn't checked: look at an image for that.

Equal gaps and areas go to the lower UUID.

A complete section with no omitted facts starts with only `Spatial: complete, N facts` (including 0), plus `, M without bounds` when objects were skipped for missing or invalid bounds. Skipped or truncated sections keep the full status, reason, counts, limits and computed/page-selected/printed/omitted totals. Limits are at most **10,000 boxes** and **250,000 steps** (every R-tree hit plus every structural edge followed) per read, and **1,000 facts** and **64 KiB of spatial text** per page. Objects without valid bounds are counted and skipped; zero-size boxes are kept. Past the box or step limit the section says `status=skipped` with a `reason` and the counts so far, and lists no facts. Past the fact or byte limit it lists whole facts (a subject line may end early) and counts facts, not lines, as `omitted`; an unlisted relation may exist. The byte limit covers the spatial section, not the whole reply. Turning spatial on or off doesn't change the next-page cursor.

Frame rows, including collapsed group summaries rooted in frames, print `frameType`; sections also print `section:true`.

Detailed frame rows, including collapsed frame summaries, also print `orientation`, `fold`, `statusBar`, `keyboard`, `deco` and `clipContent` where stored, including `clipContent:false`.

Doc embeds have the same explicit settings in EDNL and Markdown: provider and URL/ref, fit, effective height mode, height or aspect ratio, and board presentation. See how_to("doc") for sizing rules and unavailable targets.

Doc Markdown entries expose toggle-list blocks with `:toggle true`; custom callouts add `:callout_icon` and `:callout_color` beside `:callout :callout`. Use `set_block_style` on existing block IDs to set/remove those styles, not new Markdown syntax (see `how_to("doc")`). EDNL keeps the stored tag and callout attributes.

## One board object's rich content

```json
{ "id": "<board-id>", "object_id": "<object-id>", "format": "markdown", "limit": 200 }
```

`object_id` selects full content, before card/table shortcuts. When `id` names no board, such as the object itself, a doc or nothing readable, the read is on the board that holds the object, or else the one `board_id` names; the reply says it ignored `id`. When neither finds it, the refusal gives the call to make. Markdown is the default here; `format:"ednl"` inspects stored hiccup, not edit input. Output gives the profile, editable/read-only reason, `locked`, stable block IDs and note/wireframe roles (`title`, `value`, `label`, `body`, `option`), with `selected:true/false` on options. Use these IDs with nested `edit_content` (`how_to('edit')`). Unsupported stored blocks stay readable. A wireframe frame's first page then prints its elements as a `edit_wireframe` layout, each by its ID and where it is, which changes nothing when passed back unchanged (`how_to('wireframe-edit')`).

Pages contain whole blocks, at most **200 blocks and 256 KiB**. Nothing editable is silently clipped: a single oversized block refuses. Repeat board, object, optional connector `label_id` and format with the returned cursor. Cursors refuse a different read, board, object, label or format, old versions and deleted anchor blocks. Connectors read all labels in drawn order, with `label_id` beside every block; supply `label_id` to read just one label. Legacy labels stay readable but require their labels-format upgrade saved before edits. `label_id` on another type or a missing label refuses.

With `object_id`, `image`, `scope`, `select_kinds`, `select_ids`, `grep_text`, `detail`, `spatial`, `crop_ids`, `viewport` and `expand_groups` are ignored, and the reply says so unless the value is a default. `board_id` naming the board read is accepted; naming another is ignored. A link to another object, or a link's part after @, is ignored too.

Stack titles print Markdown without block IDs; use whole-title `update` `label_markdown` (or literal `label`), never `edit_content`.

Image/video attachment captions use the `media-caption` profile, including a stable blank paragraph before the first caption save. Other attachment categories are file labels, not captions, and legacy `image` objects stay read-only here.
