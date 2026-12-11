---
name: wireframes
compatibility: "Needs the Whimsical MCP server (https://mcp.whimsical.com/mcp) connected: its tools do the work."
description: "Create and edit low-fidelity UI wireframes in Whimsical, one frame at a time, including from an app screenshot. Use only for a wireframe or a low-fidelity sketch of a screen or flow; any high-fidelity design, mockup or prototype is live HTML (ui-designs)."
---

# Creating Wireframes

These are the Whimsical MCP server's tools. Where this guide says `how_to("<topic>")`, read the reference of that name below if this skill has one, or call the `how_to` tool.

Wireframes are for low fidelity only: a wireframe, a lo-fi layout, or a sketch of a screen or flow. Any high-fidelity
UI design, mockup, screen or prototype is live HTML, always (`how_to("ui-design")`): an HTML view in a device frame,
which looks like the finished product and responds to clicks. When fidelity isn't said, a design is high fidelity. An
HTML view can also sit beside the wireframes it brings to life.

Read `how_to("wireframe-design")` before the first layout: the design rules, tested patterns (cards, search bars,
tab bars, sheets) and how to build from a screenshot and check the result.

## Workflow: one frame at a time

Build wireframes step by step, one tool call per step. Never create several frames at once or in parallel tool calls.

1. **Create the frame empty.** `add_board_content` with `frame_type` and `title` and no `layout`. The reply gives the frame id.
2. **Fill it** with `edit_wireframe` layout mode (`target_id` is the frame id) and `"image": true`. See `how_to("wireframe-edit")`.
3. **Check it** in the picture of the frame the reply shows, and fix what looks wrong with `edit_wireframe`, again with `"image": true`. `fetch({"id": "<board_id>", "image": true, "crop_ids": ["<frame_id>"]})` draws it too.
4. **Move on** to the next frame, placed beside the last with `placement: {"relative_to": "<frame_id>", "direction": "right"}`.
   Reuse what earlier frames already hold, such as a card, a list row or a tab bar, with `copy_of` instead of sending it again (below).

### Reusing parts of other frames: `copy_of`

In an `edit_wireframe` layout, a node with `"copy_of": "<id>"` copies an element, or a group of elements, from any frame
on the board, as the app's Duplicate does: the same content, formatting, colors and icons (tab icons included), as new
elements with new ids. The original is left as it is. Take the ids from the earlier reply or from
`fetch({"id": "<board_id>", "object_id": "<frame_id>"})`, where a group reads as `div{id}`.

```json
edit_wireframe({
  "board_id": "<board_id>",
  "target_id": "<new_frame_id>",
  "layout": [
    "div", {"layout/style": {"flex-direction": "column", "padding": 20, "gap": 12}},
    ["text", {"text": "**Habits**", "font-size": "l1"}],
    ["div", {"copy_of": "<row_group_id>"}],
    ["div", {"copy_of": "<row_group_id>", "update": {"<title_text_id>": {"text": "Read 20 pages"}, "<icon_id>": {"icon_name": "book"}}}],
    ["div", {"copy_of": "<tab_bar_id>"}]
  ]
})
```

- A group's copy is a new group, laid out as one piece: its elements keep their places in it, and it's as big as the
  original. It takes `layout/style` and `update` only; `update` maps the id of an element in the original group to the
  props to change on its copy, the fields an `edit_wireframe` `update` takes. A copy keeps the original's size, so an
  `update` that makes an element wider or taller than the group was, such as longer text, is refused as overflowing:
  give the copy a larger `width` or `height` in its `layout/style`.
- An element's copy takes the props a reference does (`["w-input", {"copy_of": "<id>", "text": "Grace"}]`, or
  `update`), and keeps the label it shows when only its text changes.
- Copies are new elements, so they count against the limits and are listed as `Created`. A `copy_of` node takes no
  children and no `id`. It copies wireframe elements, text, icons and board shapes, and plain groups of them; a frame,
  table, sticky note, component, or an element holding others (a card's `w-shape` that people dropped elements onto) is
  refused: copy what it holds instead. To copy a whole screen, copy each of its top-level members.
- The original stays as it is, even when it's in the frame being edited and the layout leaves it out.
- `copy_of` works in `edit_wireframe`'s layout mode only: create the frame empty, then fill it.

```json
add_board_content({
  "type": "wireframe",
  "board_id": "<board_id>",
  "title": "Login Screen",
  "data": {"frame_type": "iphone-14"}
})
```

## Create (board_id required)

Wireframes must be added to an existing board. Create a board first if needed. A `layout` given on
creation fills the frame in the same call; prefer the workflow above, filling it with `edit_wireframe`.

```json
add_board_content({
  "type": "wireframe",
  "board_id": "<board_id>",
  "title": "Login Screen",
  "data": {
    "frame_type": "iphone-14",
    "layout": [
      "div", {"layout/style": {"flex-direction": "column", "padding": 20, "gap": 16}},
      ["text", {"text": "**Welcome Back**", "font-size": "l1"}],
      ["w-input", {"label": "Email", "text": "user@example.com", "filled": true}],
      ["w-input", {"label": "Password", "text": "Enter your password", "filled": false}],
      ["w-button", {"text": "Sign In", "color": "blue", "layout/style": {"align-self": "stretch"}}],
      ["w-divider"],
      ["text", {"text": "Don't have an account? Sign up"}]
    ]
  }
})
```

## Hiccup Layout Format

The `layout` value is a **hiccup array**: `[tag, attrs?, ...children]`.

- `tag` (slot 0) is a string. Use `"div"` for containers; any other tag must be a wireframe element kind (see below).
- `attrs` (slot 1) is an optional JSON object. CSS-ish layout properties go under `"layout/style"`. Element-rendering props (label, color, text, icon-name, items, …) go at the top of the attrs map.
- Remaining slots are nested hiccup arrays. **Only `"div"` containers may have children**: leaf elements are terminal.
- `"group": true` on a `div` groups the elements inside it, so people move them as one piece: a card, a list row, a nav bar. Groups nest. A group needs at least two elements, and in `edit_wireframe` it takes new elements only.

```json
[
  "div",
  { "layout/style": { "flex-direction": "column", "gap": 16 } },
  ["w-button", { "text": "Click me" }],
  [
    "div",
    { "layout/style": { "flex-direction": "row", "gap": 12 } },
    ["w-input", { "label": "Name", "layout/style": { "flex": 1 } }],
    ["w-button", { "text": "Save", "color": "blue" }]
  ]
]
```

### `layout/style` properties

Creation uses the shared `layout/style` grammar and measured flex/grid layout. The default
is a flex column with zero gap/padding. Text, shapes and stretchable wireframe elements
(such as inputs, dropdowns and textareas) fill the column width by default, and so does a
nested `div`, so a row inside a column can share the column's width with `flex`. A child's
explicit `width` or `align-self`, or the parent's non-stretch `align-items`, overrides this default.
Width-rigid elements (stars `w-stars`, vertical tabs `w-v-tabs` and plain links `link`)
keep their natural width; an explicit width or stretch is fitted back to it, with a warning. Buttons, icons
and image/video/avatar presets also keep their natural size unless explicitly sized or stretched.
In flex rows, these column-stretch elements keep their natural width and can shrink to fit.
Labeled form elements after the first child in flex columns get an extra 8 px top margin in addition to `gap`; explicit `margin` or `margin-top` overrides it (not applied in rows or grids).
Grid cells do not stretch their leaves by default: give a leaf a `width` to fill its cell, and set
`align-items: "stretch"` or a leaf's `align-self: "stretch"` to stretch its height. Flex shrink defaults to 1;
grow defaults to 0. There is no implicit block/inline sizing.

- Flex: `flex-direction`, `flex-wrap`, `align-items`, `align-content`, `justify-content`,
  `align-self`, `flex`, `flex-grow`, `flex-shrink`, `order` (layout order, not z-order).
- Geometry: `width`, `height`, `min-width`, `max-width`, `min-height`, `max-height`;
  `gap`, `row-gap`, `column-gap`; `padding`/`margin` and their four side keys.
  Use finite pixel numbers or `"Npx"`; percentages and CSS expressions refuse.
- Absolute leaves: `position: "absolute"` with `left`, `top`, `right` and `bottom`, offsets from the
  edges of the div's padding box, as in CSS. An absolute leaf takes no room in the layout and may cover
  its div's padding. Set both `left` and `right` (or `top` and `bottom`) without a size and it spans
  between them, so all four at 0 draw a surface the size of the div, whatever its content makes it.
- Grid: `display: "grid"`, `grid-template-columns`/`grid-template-rows` with `px` or `fr`
  tracks; `grid-column`/`grid-row` accept positive line numbers, `auto`, or `start / end`
  using those values. Spans refuse. Intrinsic tracks (`auto`, `min-content`, `max-content`)
  refuse. Limits: 64 explicit tracks per axis, lines and conservative implicit extent at
  most 256 per axis, 65,536 total grid cells across nesting.

`padding` and gaps belong on containers. `padding`/`margin` may be a number or a map of
`top`, `right`, `bottom` and `left`. Every style is implemented or refused with its input path, never silently ignored.

Explicit leaf dimensions are exact after ceil rounding, on the core (labels occupy extra
space). One axis leaves the other natural. Text wraps using the real renderer; it is not
truncated to template estimates. Plain/desktop frames expand vertically as needed, device
frames keep their outer size and safe area. Sizes a leaf takes from its content or an explicit
size ceil and positions floor. Widths and heights that flex or stretch allocates snap both edges
to whole pixels instead, so equal `flex: 1` columns keep their gaps (1,048 px over three columns
gives 349, 350 and 349). Constraints are not stored; later edits do not rerun layout.

### Fitting

A layout that doesn't fit as written is fitted rather than refused, and the reply lists the
changes under `Warnings:` (and in `warnings`), a line per element: its tag, the text, label or icon it
shows (a div's first one inside it), its layout path, each style asked for and saved, and why, such as
`w-image at [2]: width 400 px → 360 px, to fit inside the padding of the root div.` Use the
saved values in later layouts. Refusals name what's at their paths the same way.

Every path in a reply, in a refusal's header, its message, `Warnings:` and `Looks:`, is a JSON
array of the indexes and keys that reach it in the layout: `[2,3]` is `layout[2][3]`, and a
refusal's header goes on into the element's attributes, such as `[2,3,1,"layout/style","width"]`.

- A fixed width or height that overflows its container's padding shrinks to fit. Along a
  non-wrapping container's main axis, every fixed size there shrinks in proportion; across it,
  on a wrapping line, or for an absolute child, only the child that overflows. A root `div`
  sized past the frame's safe area shrinks to it.
- A `div` whose explicit width or height is smaller than what it holds, when nothing in it can
  shrink (text, or sizes already at their floor), grows to fit it by up to 16 px in all, less
  than a line of text. A leaf layered behind it as long as it, with a negative margin after it of
  minus that, just before it or first in it, grows with it. Neither shrinks again. A `div` short by
  more, or drawn at another size than it asks for (by a min or max, flex, or a fitted shrink), is
  refused: drop its fixed size, so it sizes to what it holds.
- When rounding to whole pixels would close or narrow a gap, the layout's fractional lengths
  are rounded, a positive one to at least 1 px. A gap that rounding still narrows by a pixel but
  keeps open, such as between equal `flex: 1` cards, is saved as it rounds.
- An explicit size an element doesn't draw at (an input's fixed height, a toggle's width)
  becomes the size it draws at, growing or shrinking, and it stops growing or shrinking along
  its parent's main axis (`flex-grow` unset, `flex-shrink: 0`). So does a size flex or stretch
  gives an element it can't draw at. An explicit size flex shrank keeps its size and stops
  shrinking, and its container's overflow is fitted as above.
- A min or max that would overrule a fitted width or height is unset.

Fitting never shrinks an overflowing size below 24 px, or below the size the element draws at,
and never changes an explicit size under 24 px to another. A layout that would need either, such as a
label too long for its row, is refused as before, and the refusal lists what fitting changed
first. An element's own size, as it draws, can be under 24 px. Fitting changes styles only: it
never drops elements, text or children.

A refusal names each element as warnings do, gives the room its container has against what its
children need, and says what to change, such as
`The div holding icon "star" at [2] has 46 px of height inside its padding, but its children need 72 px: … Make the div holding icon "star" at [2] at least 88 px tall (its height is 62 px), or what's in it 26 px smaller.`

### Looks

A saved layout can still draw something that looks wrong. The reply lists it under `Looks:` (and in `looks`), a
line per element, with how to fix it. The layout is saved as given:

- Text or another element over a `w-image`, `w-video` or `w-avatar` icon, the square at its centre a third of its
  smaller side: the icon shows through text drawn over it. Something covering the whole placeholder, such as a
  `w-overlay`, dims it on purpose, and a filled `w-shape` over the whole icon hides it; neither is listed.
- A `w-shape` whose content leaves more room below than above, by over 32 px: a surface taller than its content.
  One reaching the bottom of the root div's content, such as a page background or a bottom sheet, isn't listed.
- A new `w-input` or `w-textarea` with `text` and no `filled`: its text draws grey, as a placeholder. For an entered
  value, write it again without its `id` and with `"filled": true`; a saved input's `filled` can't be updated.
  Give `"filled": false` for a placeholder.

> Containers are layout-only. They render no border, background, or text.

## Frame Types

| Type             | Dimensions | Notes                      |
| ---------------- | ---------- | -------------------------- |
| `plain`          | 960x600    | Generic, expandable        |
| `desktop`        | 1080x960   | Browser window, expandable |
| `iphone-14`      | 432x892    | Modern iPhone              |
| `iphone-duo`     | 504x716    | iPhone Duo, closed         |
| `iphone-x`       | 424x860    | iPhone X/XS                |
| `iphone-8`       | 424x888    | iPhone 8 (home button)     |
| `ipad-11`        | 912x1272   | Modern iPad                |
| `ipad`           | 880x1248   | iPad (home button)         |
| `android`        | 400x832    | Android phone              |
| `android-tablet` | 864x1284   | Android tablet             |
| `apple-watch`    | 240x432    | Apple Watch                |

Frame chrome (status bars, bezels) is automatic. The hiccup root fills the safe content area.

## Element Types

**Form elements** (support `label`): `w-input`, `w-textarea`, `w-dropdown`, `w-checkbox`, `w-radio-button`, `w-slider`, `w-progress-bar`, `w-stars`

**Interactive**: `w-button`, `w-link`, `w-toggle`, `w-h-tabs`, `w-v-tabs`, `w-tag`, `w-tooltip`, `w-annotation`

**Visual**: `w-shape`, `w-divider`, `w-overlay`, `w-map` (also `w-pattern`), `w-lorem`, `w-block-font`, `w-icon`

> **w-block-font** and **w-lorem** are low-fidelity placeholder elements: `w-block-font` renders each word as a solid rectangle, and `w-lorem` renders auto-generated lorem ipsum text. Neither displays custom readable text. For headings, logos, or any readable text, use the **`text`** element with `font-size`.

**Board entities**: `shape`, `text`, `link`, `icon`

## Content Rules

- **text prop**: display text for buttons, inputs, tabs, etc. On `w-input` and `w-textarea` it is grey placeholder text unless `filled` is `true` (below).
- **label prop**: form field label (renders above the element). Use on `w-input`, `w-textarea`, `w-dropdown`, `w-checkbox`, `w-radio-button`, `w-slider`, `w-progress-bar`, `w-stars`.
- **items array**: multi-block content for tabs, checkboxes, radio options. Items are strings; tabs also take objects (below).
  ```json
  ["w-h-tabs", {"items": ["Home", "Settings", "Profile"]}]
  ["w-checkbox", {"items": ["Option A", "Option B"]}]
  ```
- **filled**: whether a field's `text` is an entered value, drawn dark, or a placeholder, drawn grey. Set `"filled": true` on a `w-input` or `w-textarea` whose `text` someone typed, such as a filled-in form; without it, the text is a placeholder. A `w-dropdown` is filled unless `"filled": false`. On creation, `w-input`, `w-textarea` and `w-dropdown` take boolean `true` or `false`; omission keeps the template default. Other values are refused. Existing-object filled updates are not supported. Fetch prints the effective value, including false.
- **w-dropdown**: use `text` for the selected value (closed state). Only use `items` for the expanded view.
- **w-icon**: always set `icon-name`. Default 32x32, drawn filled.
- **icon**: a board icon, default 96x96 and multicolor. For an outline icon in one color, set `deco: "outline"` and `color`; a multicolor icon refuses `color`.
- **text element**: use for headings (`font-size`: `xs`, `s`, `m`, `l0`, `l1`, `l2`). Set `text-align` for alignment: `left` (default), `center`, `right`.
- **w-button / w-link**: use `w-button` for filled/outline buttons and `w-link` for text-link style controls. `w-link` is backed by an underline button and has no background. Add icons with `icon-name` and `icon-placement`: `left` (default) or `right`.
  ```json
  ["w-link", { "text": "Learn More", "icon-name": "chevron-right", "icon-placement": "right" }]
  ```
- **w-tag**: supports `icon-name` and `icon-placement` (`left`/`right`).
- **w-h-tabs / w-v-tabs**: use `items` for tab labels. Set `size` (`s`, `m`). The first tab is selected unless an item says `"selected": true`. An item can be `{"text", "icon-name", "selected"}` to give its tab an icon; this works when the tabs are created, not on an `edit_wireframe` reference. For icon tabs (e.g. bottom navigation bars):
  ```json
  [
    "w-h-tabs",
    {
      "icon-placement": "top",
      "size": "s",
      "items": [
        { "text": "Home", "icon-name": "house" },
        { "text": "Search", "icon-name": "zoom-2", "selected": true },
        { "text": "Profile", "icon-name": "single-01" }
      ]
    }
  ]
  ```
- **value**: how full `w-progress-bar`, `w-slider` and `w-stars` are, a number from 0 to 100 (percent; stars fill to the nearest whole star, one per 20). Omit it for the template's default: 50, or 80 for stars. Work it out from the numbers shown: "420/600" is `value: 70`. `edit_wireframe` updates it with `value` too, and fetch shows it.
  ```json
  ["w-progress-bar", { "label": "Move 420/600", "color": "red", "value": 70 }]
  ```
- **w-shape**: default rectangle. Set `shape-type` for other shapes: `"ellipse"` (circles, dots), `"pill"` (rounded rectangle).
  ```json
  ["w-shape", { "shape-type": "ellipse", "color": "blue", "layout/style": { "width": 32, "height": 32 } }]
  ```
  A `w-shape` filled with a built-in palette color draws a pale tint of it. For a solid, saturated fill, such as
  the highlighted bar of a chart, an accent dot or a ring, use the board `shape` element with `deco: "fill"`; it takes
  `rect`, `pill` and `ellipse` too, and works inside wireframes like any element:
  ```json
  [
    "shape",
    { "shape-type": "ellipse", "color": "green", "deco": "fill", "layout/style": { "width": 56, "height": 56 } }
  ]
  ```
  There is no partial ring or arc element. `how_to("wireframe-design")` shows a ring stat and a bar chart.
- **Sizes**: set `size` (`xs`, `s`, `m`, `l0`, `xl`, `xxl`) or `font-size` (`xs`, `s`, `m`, `l0`, `l1`, `l2`, the sizes `xl` and `xxl` show) on wireframe elements, not both. `text` takes `font-size` up to `l8`.
- Each element takes only the props it draws: a prop an element doesn't take, such as `items` on a `w-button` or `icon-name` on a `link`, is refused with the props it takes, and nothing is added. `state` takes `normal`, `focused`, `error`, `selected`, `unselected`, `indeterminate`, `disabled`, `disabled-selected`; a checkbox or radio group keeps state per option, so object-level `state` is refused (null included). Set option states in Whimsical; per-option editing is not supported here yet.

## Presets

`w-image` = rect / `image-02` / 240×168; `w-video` = rect / `circle-right-09` / 552×312;
`w-avatar` = ellipse / `single-01` / 48×48. All default to silver fill, using the App's shared
templates. Accept `color`, `deco` (`fill`, `outline`, `dashes`) and `layout/style` geometry.
Omit a prop for its default; explicit null, empty and false values refuse. Text/body,
URL/source/upload, icon and shape overrides refuse. Fetch reads these back as ordinary
`w-shape` objects with shape, icon, color and deco: no preset marker is stored.

## Placement and results

For creation (`add_board_content`, `create`, `generate_wireframe`), `x,y` is the exact
**centre** of the final measured frame: give both or neither. A lone axis, null or false
refuses before writes. Explicit positions are no longer nudged away from other objects.

Alternatively use `placement: {relative_to: <live-object-id-or-outer-rect>, direction:
"right"|"below"|"left"|"above", gap: 100, align?: "start"|"center"|"end"}`. It is exclusive with x/y. Gap must be finite;
0 and negative values are valid. An ID anchor uses the object's rect in the pre-call snapshot,
without a label or title drawn outside it; relative placement centres the transverse axis by default (`align: "start"` lines up top
or left edges, `"end"` bottom or right edges) and is exact even when it overlaps. A reference is not a request to parent into that object.

With neither position form, automatic placement keeps the existing right-of-content
collision planner, or centre (0,0) on an empty board. Placement happens after measurement
and frame expansion. Normal add-parenting then decides the actual parent. The response
prints the saved outer `{x,y,width,height}`, frame/created IDs (past 10, a count and the `fetch` scoped to the frame that reads them; `structuredContent.objects` lists every one with its kind and text) and parent file/object.
On partial/unknown saves fetch before editing again; never resend automatically.

Creation limits: 200 elements, 500 layout nodes, depth 16, 2,000 board items, 20,000 layout
JSON characters and 20,000 serialized board-content characters. A refusal names each limit
hit and the count, such as "250 elements, limit 200": split a bigger screen into several
wireframes, each a frame of its own. Fixed sizes that don't fit their container are fitted (see
"Fitting"); those fitting can't shrink far enough are refused with the child's layout path, the
padding edge it crosses and by how many px. The new measured work
is bounded separately from the existing request path. The opt-in boundary workload was
checked locally below five seconds, not guaranteed for arbitrary hardware/concurrency.

## Common Icons for Wireframes

Use `w-icon` with `icon-name` for UI icons. 4500+ icons available. Aliases, misspelled names and a
catalog name's words in another order or number (`dumbbell` for `dumbbells`, `run-shoes` for `shoe-run`) when no other icon matches better are corrected to the catalog icon, and
the reply lists each correction; a name with no close match refuses before anything is saved. Common words
draw the glyph a UI uses: `plus`, `minus`, `close`, `x`, `search`, `check`, `heart`, `home`, `user`, `users`,
`chevron-*`, `hamburger` and `bell`. `check` is a plain tick; use `checkbox-btn-checked` for a ticked box. On an `edit_wireframe` reference, an
exact catalog name in the inline props is kept as written; put it in `update`, or on a new element, to get the
common glyph.

| Category      | Icon Names                                                                           |
| ------------- | ------------------------------------------------------------------------------------ |
| Navigation    | `home`, `menu`, `arrow-left`, `arrow-right`, `chevron-right`, `chevron-down`         |
| Actions       | `search`, `plus`, `close`, `check`, `edit`, `trash`, `refresh`, `download`, `upload` |
| Social        | `heart`, `comment`, `share`, `bookmark`, `star`, `bell-55`, `notification-70`        |
| Media         | `camera`, `camera-20`, `play`, `pause`, `volume-97`, `image`                         |
| Communication | `send`, `chat-33`, `mail`, `phone-2`, `microphone`                                   |
| People        | `user`, `users-wm`, `user-frame-33`                                                  |
| Data          | `settings`, `settings-gear-65`, `lock`, `eye-19`, `globe`, `link`, `cloud`           |

Icon names are kebab-case. See `how_to("icons")` for the full list including AWS/Azure/GCP cloud icons.

## Connectors Inside Wireframes

You can add connectors (lines) between wireframe elements using the `edit_board` tool. A connector joins its endpoints' deepest shared container. When both endpoints are in the same frame, the connector belongs to that frame and moves with it. Layout mode leaves connectors alone: it refuses a layout that leaves out an element a connector in the frame is attached to. Delete that element in operations mode instead, which takes its connectors with it. Use `edit_board` to change their lines or labels.

```json
edit_board({
  "board_id": "<board_id>",
  "operations": [
    {"op": "add", "type": "conn", "from_id": "<element_id>", "to_id": "<element_id>", "connector_type": "straight", "color": "blue"}
  ]
})
```

This is useful for chart lines, flow indicators, or connecting related elements within a wireframe.

## Editing

Use `edit_wireframe` to modify wireframes after creation. See `how_to("wireframe-edit")`.

### Addressed content

`fetch({"id":"<board>","object_id":"<object>"})` reads full blocks with IDs, roles and lock state. `edit_content` supports tooltip/annotation rich text and role-aware button, tag, input, dropdown, checkbox/radio group, tabs and slider content. Titles, single-line values and labels can be updated/cleared, not deleted or converted, and titles take no bold or code; options stay one line, keep at least one, and selected-option deletion refuses. Multiline inputs allow paragraph body edits and soft returns. Tabs and radio groups share the App's span/selection normalization. These rules are stricter than the App's editor; see `how_to('edit')` for what each element allows and the limits.

## References

Read these when the task needs them:

- `references/wireframe-design.md`: Designing Good Wireframes
- `references/wireframe-edit.md`: Editing Wireframes
- `references/icons.md`: Icon Reference
