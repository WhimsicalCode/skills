# Editing Compound Diagrams

## Overview

Compound diagrams (flowcharts, mindmaps, sequence diagrams) group many objects together. Editing them by individual object ID is fragile. Use the structured `edit_flowchart`, `edit_mindmap` or `edit_sequence_diagram` tools, or text-based find/replace and delete operations through `edit_board`.

## Flowchart structured editing

Use `edit_flowchart`. Select any shape in a flat connected flowchart by UUID or full base58 ID from fetch. Existing shapes, connectors, comments and labels keep their IDs; layout never reparents them.

The chart's shapes are all on the board's top level, or all inside one section, frame or group: new nodes and edges go where the chart is, and every shape stays there. A chart whose shapes are in different containers is refused; move them into one with `edit_board` first (an update of `x` and `y` that places a shape wholly inside a section or frame moves it in). A frame hides what's outside it and a section holds what's in it, so a chart in one that changes size or place, or whose connector labels grow, moves as little as it takes to stay inside, and the reply says by how much; so does a chart in a group inside a frame. A section holds connector labels too; a frame doesn't hide connectors, so their labels may reach past it. A section too small for the chart grows right and down to hold it, its top-left kept, as long as it stays inside the section or frame it's in, and the reply says so, naming what the grown section now covers that isn't in it. A frame too small for it refuses, as its size is the page or screen it stands for: make it larger with `edit_board`, or lay the chart out smaller with another `direction` or `wrap: true`. A chart in a component or instance is refused: edit it with `edit_board`. A locked section, frame or group takes no new nodes or edges; unlock it with `edit_board` first.

```json
edit_flowchart({"board_id":"<board_id>","id":"<shape_id>","insert":{"nodes":[{"id":"review","label":"Review","shape":"diamond"}],"edges":[{"from":"<shape_id>","to":"review","label":"Next"}]},"direction":"lr"})
```

- Envelope: `board_id`, `id`, optional `insert`, `delete`, `update`, `direction`, `main_path`, `wrap`, `allow_split`. Null and unknown fields are refused; omission preserves. Empty lists do nothing; a completely unchanged call is refused.
  Inserted nodes and edges use the field names `add_board_content` uses for a flowchart's (`how_to('flowchart')`): `id`, `label`, `shape`, `from`, `to`. Its `icon` and `bg_deco` aren't accepted here, nor `style`: send `deco:"dashes"` for `dotted-arrow`, `deco:"fill"` for `thick-arrow` and `to_endpoint:"none"` for `open`. Unlike create's, an edge here may also take an `id` and a `deco`.

- `insert.nodes`: unique `id` (a temp ID), optional literal `label` (default empty), `shape` (default `rect`), `color`, `deco`.
- `insert.edges`: required `from` and `to`, optional unique `id` (a temp ID, to find the new connector in the reply), `label` **or** `labels` (add actions only), `color`, `deco`, `from_endpoint`, `to_endpoint`. `from` and `to` name surviving original shapes or inserted nodes' IDs. Temp IDs match `[A-Za-z_][A-Za-z0-9_-]{0,63}` and must not look like persisted IDs.
- `update`: each entry has `id`, an existing object's. Shapes accept `label`, `shape`, `color`, `deco`; connectors accept `label` **or** `labels`, `color`, `deco`, `from_endpoint`, `to_endpoint`. No geometry, parent, raw data or rewiring fields. Rewire by delete + insert.
- `delete`: IDs in the selected component. Deleting a shape takes attached connectors along. Duplicate targets, updates overlapping the delete closure and references to deleted nodes are refused.
- Text is literal, not Markdown. Unchanged words keep formatting, links and block IDs; losses are reported. `label:""` clears shape text or removes the connector's sole label, reporting its ID. A scalar `label` on a multi-label connector is refused: use label actions by ID (`add {text,at?}`, `update {id,text?,at?}`, `remove {id}`). Positions are fractions 0–1. Across updates and inserted edges, connector text and labels actions share a 256 KiB UTF-8 / 4,096-line budget.
- Shape kinds and aliases are the flowchart creation kinds; `rect` resets. Decorations must be valid for the final kind. Colors accept named colors, existing custom keys or CSS hex, registering hex colors in the palette; a full palette refuses new swatches. Use explicit defaults (for example `color:"white"` on a shape, `color:"default"` on a connector, `deco:"outline"`) to reset.
- Endpoint values: `arrow`, `circle`, `diamond`, `fork`, `zero-one`, `one-one`, `zero-many`, `one-many`, `none`. Inserted edges have an arrow at the `to` end and none at the `from` end, as created flowcharts' edges do; `to_endpoint:"none"` draws a plain line. On existing connectors omission preserves; `none` clears.
- `main_path`: connectors to keep straight, by existing ID or an inserted edge's `id`: the shapes they join line up along them and the other edges bend off to the side. It is used for this call's layout only and isn't saved, so send it again with each edit that lays the chart out.
- `wrap: true`: lays the chart out again with a long flow wrapped into rows (columns when it runs down), about 1.6 times as wide as tall, to fit a page or slide (how_to('flowchart'), Size). Like `main_path`, it is used for this call's layout only.
- Structural edits, explicit `direction:"td|lr|bt|rl"`, `main_path` and `wrap` run one packed layout. Otherwise only edited objects and dependants redraw. Direction is inferred when omitted and is not persisted. Splits require `allow_split:true`; every component, inserted island and singleton is returned. An empty result is valid, but cannot take direction.
- One translation anchors the selected original survivor's top-left, else the lowest-canonical-UUID original survivor, else the old shape-bounds centre. No snapping (desktop's layout snaps to its grid); the only other move keeps a chart inside its section or frame, as above.
- **Budgets:** at most 500 input objects, 500 projected objects and 500 write items, including indirect changes, palette and file-pointer writes. Gross creates count against your object quota even when deleting in the same call. Locks are checked, including explicit connector reroutes; a locked connector may passively follow its edited endpoint.
- Nested flowcharts, shapes inside shapes, charts across containers or in a component or instance, loose/table-targeted ends, legacy malformed content and any result that would change parents are refused. Objects are drawn before solving, with at most ten sizing passes until changes are within 1 px. Text too long to stabilize is refused; if final drawing changes a solved size by more than 1 px or changes the anchor, nothing is saved.
- The reply gives temp→ID mappings, counts, direction, anchor, every component, effective color keys/hex, label removals and losses. A write may partially save: **fetch before retrying**, and never resend the whole operation after an uncertain save. A failed palette pointer is reported after the board saved.

## Find and Replace

Rename objects by matching their whole current text:

```json
edit_board({
  "board_id": "<board_id>",
  "operations": [
    {"op": "find_replace", "find": "Old Service Name", "replace": "New Service Name"},
    {"op": "find_replace", "find": "TODO", "replace": "Done"}
  ]
})
```

- Matches **every** visible object but connectors whose whole text **exactly** matches `find`: diagram members and standalone shapes alike
- Writes `replace` as it is: it isn't read as Markdown. A frame's title, a code block and a mindmap node (laid out again) are renamed the way the app renames them
- Keeps the label's formatting: words that stay keep their bold, italics, highlight, links and item or mention badges, and added words take the formatting around them. A badge stays while its title's words stay together
- Each line of `replace` goes to the line it replaces, so send as many lines as `find` has to keep a wireframe element's title and options, or a line break. Another number of lines writes plain text, and the reply says what that removed. A one-line label of a type that shows one line (a button, an icon's label) takes line breaks as spaces, as before
- `scope`: a diagram's root ID, the same ID `fetch`'s `scope` takes (flowchart, mindmap, sequence diagram, wireframe, stack, group or section), limits the matches to its objects. Use it to rename a common label like "Yes" in one diagram only
- The reply gives each op's count, e.g. `find_replace "Dup": 3 changed`, or says it had no matches
- Two `find_replace` ops that would rename the same object refuse the batch, nothing in it changed: give them scopes that keep them apart
- Every op matches the board as it was before the batch, so `A`→`B` with `B`→`A` swaps them

## Delete by Text

Remove objects by their whole text:

```json
edit_board({
  "board_id": "<board_id>",
  "operations": [
    {"op": "delete_by_text", "text": "Deprecated Feature"},
    {"op": "delete_by_text", "text": "Temp Node"}
  ]
})
```

- Deletes **every** object whose whole text **exactly** matches, within `scope` when given, as `find_replace` matches
- Deletes the way a delete by ID does: attached connectors and a mindmap node's subtree go with it
- An object a `delete_by_text` matches is deleted, not renamed by a `find_replace` in the same batch

## When to Use

| Scenario                                 | Approach                                                                                     |
| ---------------------------------------- | -------------------------------------------------------------------------------------------- |
| Rename nodes in a flowchart              | `find_replace`                                                                               |
| Remove branches from a mindmap           | `edit_mindmap`'s `delete` (removes the node with its whole subtree)                          |
| Change colors/positions of known objects | Regular `update` op with object ID: for mindmap nodes, use `edit_mindmap`'s `update` instead |
| Add new objects to a board               | Regular `add` op                                                                             |

## Example: Refactor Architecture Diagram

```json
edit_board({
  "board_id": "<board_id>",
  "operations": [
    {"op": "find_replace", "find": "Monolith", "replace": "API Gateway"},
    {"op": "delete_by_text", "text": "Legacy DB"},
    {"op": "find_replace", "find": "REST API", "replace": "GraphQL API"}
  ]
})
```

## Mindmap Structured Editing

Use `edit_mindmap` to edit a mindmap's nodes **in place**: no delete-and-recreate. IDs, untouched styling, and attached comments/connectors survive the edit. Provide `board_id`, `id` (any node in the mindmap) plus at least one of `update`/`delete`/`move`/`insert_after`/`append`/`layout`/`lines`:

```json
edit_mindmap({
  "board_id": "<board_id>",
  "id": "<any_mindmap_node_id>",
  "delete": ["<old_node_id>"],
  "move": [{"id": "<node_id>", "parent_id": "<new_parent_id>"}],
  "append": [{"parent_id": "<root_id>", "markdown": "New Branch A\n  - Leaf 1\n  - Leaf 2"}],
  "update": [{"id": "<renamed_node_id>", "text": "Renamed Branch B"}]
})
```

Ops run in a fixed order regardless of array order in the call: `delete` → `move` → `insert_after` → `append` → `update` → `layout` → `lines`. The root node cannot be deleted, moved, or targeted by `insert_after`; use `append` on the root instead. Node-level restyling (`color`/`deco`) and a branch's `side` go through `edit_mindmap`'s `update` entries too, since the generic `update` op doesn't trickle inherited mindmap styling to descendants.

**Workflow**: Fetch with `scope` first to get node IDs, then pass them into the relevant `edit_mindmap` arrays. See `how_to("mindmap")` for a worked example of every op kind.

## Sequence Diagram Structured Editing

For sequence diagrams, use `edit_sequence_diagram` for precise ID-based edits. See `how_to("sequence-diagram")` for details.

```json
edit_sequence_diagram({
  "board_id": "<board_id>",
  "id": "<any_participant_id>",
  "update": [{"id": "<pid>", "label": "New Name"}],
  "delete": ["<message_id>"],
  "insert": {"messages": [{"from_id": "<a>", "to_id": "<b>", "label": "New msg"}]}
})
```

## Tips

- **Fetch with scope first**: Before using `find_replace` on compound diagrams (flowcharts, mindmaps), call `fetch` with `scope` set to the diagram's root object ID. The board overview shows summaries (e.g. "Root (5 nodes)") that won't match: scoped fetch shows the actual node text.
- Use `fetch` with `scope` on a sequence diagram to get structured IDs for `edit_sequence_diagram`
- Find/replace is **exact text match** only: no regex, no partial matching, no case-insensitive matching. An op that matches nothing changes nothing, and the reply says it had no matches.
- **Mindmap structural edits**: `find_replace` can rename nodes, but cannot add, remove, or reparent them. Use `edit_mindmap` (`update`/`delete`/`move`/`insert_after`/`append`/`layout`/`lines`) for anything structural: it edits in place, no delete-and-recreate.
- **Mindmap deletes**: `delete_by_text` on a mindmap node removes its whole subtree, as `edit_mindmap`'s `delete` does; use `edit_mindmap` when you have the node's ID.
- `edit_mindmap`, `edit_sequence_diagram` and `edit_flowchart` take one diagram's changes each; make board changes (add/update/delete, find_replace) in a separate `edit_board` call
