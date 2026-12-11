# Editing Wireframes

## Overview

> **Important**: Always use `edit_wireframe` to modify existing wireframes. Never use `add_board_content` to "replace" a wireframe: it creates a duplicate and leaves the original empty or orphaned.

`edit_wireframe` modifies existing wireframe frames. Two modes:

- **Operations mode**: simple property edits (color, text, position). Fast, no re-layout.
- **Layout mode**: structural changes (add/remove/reorder elements) with full flexbox reflow.

Provide **either** `operations` or `layout`, not both.

## Operations Mode (Simple Edits)

```json
edit_wireframe({
  "board_id": "<board_id>",
  "target_id": "<frame_id>",
  "operations": [
    {"op": "update", "id": "<element_id>", "color": "blue", "text": "Updated Label"},
    {"op": "update", "id": "<element_id>", "deco": "outline"},
    {"op": "update", "id": "<progress_bar_id>", "value": 70},
    {"op": "delete", "id": "<element_id>"}
  ]
})
```

Update fields: `text`, `color`, `deco`, `label`, `items`, `icon_name`, `icon_placement`, `state`, `font_size`, `text_align`, `value`, `x`, `y`, `width`, `height`. Each element takes only some of them: `how_to('edit')` lists them by object, and a field an element doesn't take refuses the call with the ones it does. `label` alone changes the label shown, keeping the element's other content; new tab `items` keep the selected tab when it's still there.

A position update may give `x`, `y` or both; an axis left out keeps its current value.

Every `id` must be the frame or one of its elements; an id outside `target_id` refuses the call and nothing is changed. `title` renames the frame, as in layout mode.

## Layout Mode (Structural Changes)

Provide a full hiccup layout. Reference existing elements by `id`, add new ones, and let flexbox handle positioning:

```json
edit_wireframe({
  "board_id": "<board_id>",
  "target_id": "<frame_id>",
  "layout": [
    "div", {"layout/style": {"flex-direction": "column", "padding": 20, "gap": 16}},
    ["w-input", {"id": "<existing_element_id>"}],
    ["w-button", {"id": "<existing_element_id>", "update": {"color": "blue"}}],
    ["w-input", {"label": "New Field"}],
    [
      "div", {"layout/style": {"flex-direction": "row", "gap": 12}},
      ["w-input", {"id": "<existing_element_id>", "layout/style": {"flex": 1}}],
      ["w-button", {"text": "Submit"}]
    ]
  ]
})
```

### Hiccup Node Types

| Node                                            | Description                                                  |
| ----------------------------------------------- | ------------------------------------------------------------ |
| `["<kind>", {"id": "<id>"}]`                    | Keep existing element (ID preserved, repositioned by layout) |
| `["<kind>", {"id": "<id>", "update": {...}}]`   | Keep element with property overrides                         |
| `["<kind>", {<props>}]`                         | New element, or the frame's own element that reads the same  |
| `["div", {"copy_of": "<id>", "update": {...}}]` | New copy of an element or group from any frame on the board  |
| `["div", {"layout/style": {...}}, …children]`   | Nested flex container                                        |

For ID-reference nodes the `<kind>` slot is informational: the actual type comes from the existing board object. Use the element's known kind for clarity (it must still be a valid wireframe element type).

### Key Behaviors

- Existing elements referenced by ID **keep their IDs**: only new elements get new IDs.
- An element written without its `id` keeps the ID of an element directly in the frame, of the same kind, that no node references and that reads exactly as the new element would: the same text, label, items and every other prop. Copying a read back without IDs therefore changes nothing. Change one prop, or leave out one the element has, and it's a new element, which replaces the old one; the reply lists the elements kept this way, and the created and deleted IDs. Elements inside a group or a nested frame are never taken this way.
- **Unreferenced layout elements are deleted**: if an element's ID doesn't appear in the layout, it's removed. Members the layout cannot represent, such as tables, nested frames and other objects placed in the frame, are kept, and so is anything inside them or holding something kept. A group holding anything the layout keeps is kept whole, the elements in it included; a group whose elements the layout all leaves out is deleted with them. Keep such a group with `div{id}` on it. Connectors are not layout elements, so they are kept, and a layout that leaves out an element a connector in the frame is attached to is refused; delete that element in operations mode instead, which takes its connectors with it. The reply lists the elements actually removed and the omitted members it kept; a layout that leaves out only kept members removes nothing.
- An `id` on a `div` keeps the frame member it names, such as a nested frame. An `id` that names no member of this frame refuses the call.
- ID references keep every property they have. `update` sets what it gives; a prop written directly on the reference, as `fetch` shows it, changes the element only where it differs from the stored value, so copying a read back changes nothing. The layout reads their text, label, items, icons and font size to size them.
- Nothing is written until every change is checked: a prop a new element doesn't take, or an `update` field its element doesn't take, refuses the call before any element moves.
- Plain and desktop frames grow vertically only when the content doesn’t fit them, and never shrink; other stored frames keep their geometry. If growth would change a survivor’s parent, the call is refused; move outside objects first.
- New elements can be grouped with `"group": true` on their `div`, as on creation. A group holds new elements only.
- `copy_of` copies an element or a group from any frame on the board as new elements, with `update` changing what the copy needs; see "Reusing parts of other frames" in `how_to("wireframe")`.
- Tab items with icons or a selection (`{text, icon-name, selected}`) can be given only when a tab element is created. A reference to existing tabs takes plain strings, which rename the tabs.
- Layout props (`flex`, `width`, `height`, `flex-grow`, `flex-shrink`, `align-self`, `margin`) live under `"layout/style"` on the reference node, same as for new elements.

## Workflow

1. Read the frame: `fetch({"id": "<board_id>", "object_id": "<frame_id>"})`. After the frame's title it prints the frame as a layout, an element a line, each by its `id` with its props as `fetch` shows them and its place as `"position": "absolute"`, `left` and `top` from the frame's usable area (inside padding and status bar), plus `width`/`height` on the axes the element can be resized on and doesn't autosize. A member that holds others, such as a group, is `div{id}`, and the lines below the layout say what's inside each and which members no layout names (tables, connectors, stickies), which every layout keeps. An element that lies past the usable area, such as one under a status bar, is a `div{id}` without a place, which keeps it where it is; move it inside in operations mode to lay it out.
2. For simple property changes → use **operations mode** with those IDs.
3. For adding/removing/reordering elements → edit that layout and pass it back in **layout mode**. Passed back unchanged it changes nothing, so change only what you mean to: a prop, a removed line, a new element, or flex containers in place of the absolute positions of the elements you want to reflow. A new element needs `"position": "absolute"` with `left` and `top`, or a flex container of its own; without them it lands at the top left of the usable area, over what's there. Elements you leave untouched keep their IDs and places; don't rebuild the layout from scratch. When the layout is over the limits below, the read says which and leaves the layout out: read the elements' ids with `fetch({"id": "<board_id>", "scope": "<frame_id>"})`, then pass each unchanged element as `["div", {"id": "<id>"}]`, or use operations mode. When only the board is too big, it prints the layout for its ids; edit them in operations mode.

## Frame Type Assertion

Optionally assert the frame type already stored on the target:

```json
edit_wireframe({
  "board_id": "<board_id>",
  "target_id": "<frame_id>",
  "frame_type": "iphone-14",
  "layout": ["div", {...}, ...]
})
```

Valid frame types: plain, desktop, iphone-14, iphone-duo, iphone-x, iphone-8, ipad-11, ipad, android, android-tablet, apple-watch

## Measured Replacement and Stored Frames

Replacement uses the same measured flex/grid grammar, fitting, rounding, stretch defaults and labeled-field spacing as wireframe creation (`how_to('wireframe')`). It starts children at the stored frame's usable content origin, including its safe-area insets. It keeps the frame's current width, orientation and height; only plain and desktop frames may grow vertically to fit, never shrink. Sizes that don't fit are fitted as in creation, each change listed under `Warnings:` in the reply; see "Fitting" in `how_to('wireframe')`. What the saved layout draws that may look wrong is listed under `Looks:`; see "Looks" there.

Compared with the previous layout path, stretched desktop children now respect the 20 px usable inset on both sides: a 1,080 px frame gives 1,040 px children, not 1,048 px with 8 px overflowing the right inset. Landscape/resized frames use their stored size and insets rather than a narrower template; the compared 1,400×800 frame stays 1,400×800 instead of growing to 1,400×1,248.

`frame_type` in **both modes** is an optional assertion of the stored type, not an override: omit it to use the stored frame, or give the same type. Null, empty, false, unknown and mismatched types refuse and name the stored type. To convert the frame, `edit_board` it first with `{"op":"update","id":"<frame-id>","frame_type":"<type>"}`.

`title` omitted keeps it, `""` clears it, and null refuses. `text_align: null` resets alignment on types that support it. Every reference ID must be a live member; stale IDs refuse before replacement writes. `item`/`items` reference nodes are not supported here: use an element with `id`, or `div` with `id` to keep a member unchanged.

An empty `div` is a valid omission-only replacement. Tables, nested frames and other nonrepresentable members stay. A populated element reference cannot be reflowed: use `div{id}` to keep it and its descendants unchanged, or edit it in operations mode. Existing members never change parents as a side effect of replacement; unsafe growth or overlap refuses.

Replacement has the same measured-work limits as creation: 200 element leaves, 500 nodes, depth 16, 2,000 board items, 20,000 layout-JSON characters and 20,000 serialized board-content characters. Omitted members count toward the board limits, not the leaf limit. Intrinsic grid tracks and spans refuse.

Replies name created, updated, confirmed-deleted and kept omitted IDs, final bounds and parents. A list of more than 10 IDs is given as a count, with the `fetch` scoped to the frame that reads its current IDs, each with what it is. Existing updates save first, then omissions, then additions; allowed omissions free quota before additions; if a later batch fails, the reply names the saved prefix and never calls prepared deletions saved. Do not resend a partly saved request unchanged.
