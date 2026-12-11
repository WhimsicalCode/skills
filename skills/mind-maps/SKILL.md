---
name: mind-maps
compatibility: "Needs the Whimsical MCP server (https://mcp.whimsical.com/mcp) connected: its tools do the work."
description: "Create and edit mind maps in Whimsical. Use when the user wants to brainstorm, break a topic down into a hierarchy, outline ideas, or map out a plan as a tree."
---

# Creating Mind Maps

These are the Whimsical MCP server's tools. Where this guide says `how_to("<topic>")`, read the reference of that name below if this skill has one, or call the `how_to` tool.

## Quick Start

Create the board with `create_resource(resource_type:'board')`, then add the mind map to it:

```json
add_board_content({
  "type": "mindmap",
  "board_id": "<board_id>",
  "title": "Project Plan",
  "data": {
    "markdown": "Project Planning\n- Research\n  - User interviews\n  - Market analysis\n- Design\n  - Wireframes\n  - Prototypes\n- Development\n  - Frontend\n  - Backend"
  }
})
```

## Data Format

Preferred: `data.markdown` with indented bullet points. The first line is the root node:

```
Root Topic
- Child 1
  - Grandchild A
  - Grandchild B
- Child 2
  - Grandchild C
```

- Use `-` or `*` for bullets
- Indent with 2 spaces per level
- The top line becomes the root (a leading `Title:` is dropped from it)
- `title` becomes the root only when the markdown has several top-level items, or its top line is empty. With one top line, as in the Org Chart example below, `title` isn't used, and the reply says so
- Do NOT use markdown headings (`#`, `##`, `###`): they will appear as literal text in the nodes

JSON tree format is also accepted; a label's text never creates child nodes:

```json
"data": {"root": "Root Topic", "children": [{"text": "Child 1", "children": [{"text": "Grandchild"}]}, {"text": "Child 2"}]}
```

Mermaid `mindmap` syntax is read too, in `data.markdown` or as a flowchart's `data.mermaid`: a node a line, nested by indentation, its text formatted by `**bold**`, `*italic*` and `<br/>`. A mind map's nodes have no shapes of their own, so `[square]`, `((circle))` and Mermaid's other shapes give their text only; an `::icon(fa fa-book)` line gives the node before it an icon, where Whimsical has one by that name; a `:::class` line is skipped. It has the same limits as a JSON tree.

```json
"data": {"markdown": "mindmap\n  root((Launch))\n    Marketing\n    ::icon(fa fa-bullhorn)\n      Social media\n    Engineering"}
```

JSON trees allow at most 2,000 nodes, 50 levels below the root, and 102,400 characters per string, 2,048 per `url` and 100 per `icon_name` or `icon_deco`, as `edit_mindmap` does. A malformed node is refused before anything is written.

## Layout

Optional `data.layout` picks the orientation of the whole mind map:

- `"horizontal"` (default): branches spread left/right of the root
- `"vertical"`: top-down tree (org-chart style)

```json
add_board_content({
  "type": "mindmap",
  "title": "Org Chart",
  "data": {
    "markdown": "CEO\n- Engineering\n  - Frontend\n  - Backend\n- Sales",
    "layout": "vertical"
  }
})
```

To change the layout or line style of an existing mind map, use `edit_mindmap`'s `layout` or `lines` (see Editing below).

## Positioning

- Omit `x`/`y` for auto-positioning below existing content
- Use `placement` (top-level param, not inside `data`) to position relative to another diagram:
  ```json
  add_board_content({
    "type": "mindmap",
    "board_id": "<board_id>",
    "placement": {"relative_to": {"x": 0, "y": 0, "width": 800, "height": 400}, "direction": "right"},
    "data": {"markdown": "..."}
  })
  ```
- See `how_to("positioning")` for details

## Editing

**Text changes only**: `edit_board` with `find_replace` renames nodes by their exact text, every match; pass the root's ID as `scope` to rename in this mindmap only. The node is laid out again, as `edit_mindmap` does.

**Fetch with scope first (important)**: You MUST call `fetch` with `scope` set to the mindmap's root object ID before using `find_replace`. The board overview shows summaries like "Root (5 nodes)", and these are NOT the actual node text. Only scoped fetch returns the exact text content you need to match. It also shows the root's layout and line style after its text, as `[layout: horizontal, lines: curvy]`, and each root branch's side, as `[side: left]`.

```json
fetch({ "id": "<board_id>", "scope": "<mindmap_root_id>" })
// → shows actual node text like "Research", "User interviews", etc.
// Then use the exact text in find_replace:
edit_board({ "board_id": "<board_id>", "operations": [{"op": "find_replace", "find": "Research", "replace": "Discovery"}] })
```

**Structural changes and restyling**: Use `edit_mindmap` for everything else: renaming/restyling nodes, adding/removing nodes, reparenting, and switching layout or line style. Edits are applied **in place**: node IDs are preserved, untouched styling is preserved, and comments/connectors attached to a node survive the edit. `edit_mindmap` never deletes and recreates the mindmap.

`edit_mindmap` takes `board_id`, `id` (any node ID in the mindmap: only used to identify which mindmap to edit) plus at least one of `update`, `delete`, `move`, `insert_after`, `append`, `layout`, `lines`:

```json
edit_mindmap({ "board_id": "<board_id>",
  "id": "<any_node_id_in_the_mindmap>",
  "update": [...], "delete": [...], "move": [...],
  "insert_after": [...], "append": [...], "layout": "horizontal", "lines": "curvy"
})
```

One worked example per kind:

**`update`**: rename and/or restyle a node in place (each entry needs `id` plus at least one of `text`/`color`/`deco`/`collapsed`/`side`):

```json
edit_mindmap({ "board_id": "<board_id>", "id": "<any_node_id>",
  "update": [
    {"id": "<node_id>", "text": "Discovery", "color": "blue"},
    {"id": "<other_node_id>", "deco": "dashes"},
    {"id": "<parent_node_id>", "collapsed": true},
    {"id": "<root_branch_id>", "side": "left"}
  ]
})
```

`color` sets the branch color and trickles to descendants that don't have their own override. Available colors: `purple`, `blue`, `green`, `orange`, `yellow`, `red`, `dark-purple`, `whimsy-blue`, `dark-green`, `brown`, `pale-red`, `silver`, `light-gray`, `default`. `deco` is `outline` (default) or `dashes`. `collapsed: true` requires the node to already have children; `collapsed: false` always succeeds. `side` puts a branch on one side of the root and only works on the root's direct children: `left`/`right` in a horizontal mind map, `top`/`bottom` in a vertical one. The whole branch moves with it. A side that doesn't fit the layout, or a side on any other node, is refused.

**`delete`**: remove nodes together with their whole subtree:

```json
edit_mindmap({ "board_id": "<board_id>", "id": "<any_node_id>",
  "delete": ["<node_id_1>", "<node_id_2>"]
})
```

**`move`**: reparent or reorder a node without recreating it. Provide exactly one of `parent_id` (node becomes the last child of `parent_id`) or `after_id` (node becomes the next sibling of `after_id`, adopting its parent and side):

```json
edit_mindmap({ "board_id": "<board_id>", "id": "<any_node_id>",
  "move": [
    {"id": "<node_id>", "parent_id": "<new_parent_id>"},
    {"id": "<other_node_id>", "after_id": "<sibling_id>"}
  ]
})
```

A node can't be moved into its own subtree, and `after_id` can't be the moved node itself: both are rejected before anything is applied.

**`insert_after`**: add a new sibling right after an existing node. `markdown` is a subtree fragment: the first line is the new node's text, `- ` bullets nest children:

```json
edit_mindmap({ "board_id": "<board_id>", "id": "<any_node_id>",
  "insert_after": [{"sibling_id": "<node_id>", "markdown": "New Branch\n- Leaf 1\n- Leaf 2"}]
})
```

**`append`**: add new children under a node (this is also how you add root-level children, since the root can't be targeted by `insert_after`):

```json
edit_mindmap({ "board_id": "<board_id>", "id": "<any_node_id>",
  "append": [{"parent_id": "<mindmap_root_id>", "markdown": "New Child\n- Grandchild A\n- Grandchild B"}]
})
```

**`layout`**: switch the whole mindmap between horizontal and vertical:

```json
edit_mindmap({ "board_id": "<board_id>", "id": "<any_node_id>", "layout": "vertical" })
```

**`lines`**: switch the whole mindmap's line style between curvy and angular:

```json
edit_mindmap({ "board_id": "<board_id>", "id": "<any_node_id>", "lines": "angular" })
```

### Execution order

All arrays in a single `edit_mindmap` call run in a fixed order (`delete` → `move` → `insert_after` → `append` → `update` → `layout` → `lines`), followed by a final relayout pass. This means, for example, an `update` entry can restyle a node that an earlier `move` entry in the same call just relocated (move targets are caller-supplied IDs, unlike `insert_after`/`append`'s server-generated created IDs; see "Response and follow-ups" below). A `side` is checked against the layout the mind map has after the call, so a `layout` switch and a `side` can go in one call.

### Root protections

The mindmap's root node cannot be **deleted**, **moved**, or targeted by **`insert_after`**'s `sibling_id`: there's no "sibling" of the root. The root also can't be used as `move`'s `after_id` (a node can't become the root's next sibling either). Use `append` with the root as `parent_id` to add root-level children instead.

### Response and follow-ups

The response reports counts (e.g. "3 created, 1 updated (1 moved), 2 deleted") and, for `insert_after`/`append`, the created node IDs in preorder per entry: use those IDs directly in a follow-up `edit_mindmap` without fetching again.

### Concurrent edits

If the mindmap was changed by someone else between your `fetch` and your `edit_mindmap` call, the call fails saying the mindmap changed concurrently. Re-fetch with scope and send it again, made from what the fetch shows.

**Limitations**:

- `find_replace` requires **exact** text match: no partial, regex, or case-insensitive matching. It renames every node with that text, on the whole board unless `scope` is the mindmap's root or node ID (a node ID that also belongs to another diagram or container is refused as ambiguous); the reply says when an op had no matches.
- `delete_by_text` on a mindmap node removes its whole subtree, as `edit_mindmap`'s `delete` does.

### Mind-map icons

In Markdown, on creation and in `edit_mindmap` `insert_after`/`append`, a node line may end with `icon-name:star icon-deco:outline`. Only tokens at the end of the line, outside inline code, set the icon; `icon\-name:star` and backticked tokens stay text. Repeated or empty values, unknown icons and a decoration without an icon are refused. A line holding only these tokens makes an icon-only node; a root line like that on creation takes the board's title as its text, or a placeholder without one.

A JSON tree takes `icon_name` and `icon_deco` on the root and any child. Suffixes in JSON labels stay text: a label ending in `icon-name:star` doesn't set an icon. On creation and in `edit_mindmap`, icon names must be exact names or aliases (see `how_to('icons')`); an alias is stored as the icon it names.

`edit_mindmap`'s `update` and generic `update` both take `icon_name` and `icon_deco`. Omit a field to keep it. `icon_name: null` removes the icon and its decoration but keeps its placement; `icon_deco: null` resets the decoration to `fill`. Decorations are `fill`, `outline` and `multicolor`. A blank or false name, an unknown decoration, or `icon_name: null` together with a non-null `icon_deco` is refused. Generic `update` also corrects misspelled names and takes `icon_placement` (`left`, `right`, `top`); `edit_mindmap` does neither and refuses fields it doesn't know.

An icon edit keeps the label's formatting, links and comments, resizes the node and lays the map out again. `fetch` prints each node's `icon_name` (`"star"` or `null`) and `icon_deco` (`"fill"` when unset) as JSON; detailed props can be copied back into `update`.

An icon or link change that resizes nodes keeps the map in its frame or section, and doesn't move it into one it grows over, as in Whimsical.

### Whole-node links

A JSON tree takes `url` on the root and any child. Without `url`, a node whose label is just a URL or a link takes it as its link; `url: null` turns this off. Markdown has no `url` suffix.

`edit_mindmap`'s `update:[{id,url}]` and generic `update` set a node's link the same way: omit `url` to keep it, `null` clears it, and a string sets it (`example.com` becomes `http://example.com`). Blank and non-string values are refused; clearing a node with no link changes nothing. Links inside the label are separate and aren't touched. Adding or removing a link resizes the node, as an icon does. `fetch` prints `url: "<value>"` or `url: null`, as JSON.

## References

Read these when the task needs them:

- `references/edit-diagram.md`: Editing Compound Diagrams
