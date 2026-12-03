# Building wireframes with the Whimsical MCP

What this skill adds to the MCP's own guide. Read `how_to` with
`{"topic": "wireframe-design"}` first: its tested patterns (surface with content on
top, card with image and overlays, search bar, round icon button, list rows, bottom
tab bar, floating controls, modal sheet) are the ones to use. Every snippet below
passes `WF check`.

## Canvas

- Frame `iphone-14`: your root `div` fills a **392×792** content area. A layout
  that doesn't fit is refused before anything is saved. Budget heights before
  drafting.
- 1 frame px ≈ 1 iOS point, `scale = 392 / W` for a screenshot `W` px wide. `WF grid`
  draws the conversion as a labelled grid over the screenshot: read measurements off
  it rather than eyeballing.
- Layout is flexbox. `div`s are invisible containers and the only elements with
  children. Later siblings draw on top of earlier ones; a `"group": true` group is
  drawn where its first element is, so grouping doesn't change what's on top.

## Draft format

A draft is exactly the hiccup JSON the MCP accepts; `WF prepare` passes it through
unchanged. Put `"group": true` on the `div` of every component a person would drag
as one piece, floating controls included. A group needs at least 2 elements.

**Keep drafts compact.** Build them with a script from shared component functions
in `drafts/parts.py`, one element per line. `padding` and `margin` take a number for
all sides, or an object with only the sides you need (`{"bottom": -56}`). Leave out
`gap: 0`. Repair a draft with small targeted edits rather than rewriting it.

## Rules the checker enforces (and why)

| Rule | Why |
| --- | --- |
| Every `div` sets `flex-direction`. | Removes ambiguity; the default is column. |
| Only nested `div`s take `margin`. | The root has no parent to measure a margin against. |
| No children on any element but `div`. | Use the layering pattern (negative bottom margin). |
| Outline icons are `icon` with `deco: "outline"` and explicit width/height. | `w-icon` draws filled glyphs; `icon` defaults to 96 px. |
| `items` are plain strings, except tab items. | Tabs take `{text, icon-name, selected}`. |
| A `"group": true` div holds at least 2 elements. | The MCP refuses smaller groups. |
| `w-toggle` always has `state`. | Its default looks switched on. |
| A few icon names are refused (`phone`, `shield-check`, `share`, `star`). | They draw a different icon than the word suggests. |

It also warns about bordered image placeholders, outlined cards and pills, light-gray
`w-button`s, and text with an explicit height.

Text is measured by the renderer: leave out its height and let it wrap. Font sizes
in px: xs 13, s 15, m 18, l0 21, l1 27, l2 36. Average glyph width is about
0.55 × size, so `m` fits roughly 38 characters per 392px line.

Palette: `white`, `light-gray` (pale surface), `silver` (quiet text, inactive
icons), `default` (dark slate: body text, dark buttons), `blue`, `whimsy-blue`
(indigo), `dark-purple`, `purple` (pink), `green` (renders pale mint),
`dark-green`, `brown`, `pale-red`, `red`, `orange`, `yellow`.

## Patterns the guide doesn't cover

### Clipped carousel card

A row with `padding-left` 16 and `gap` 8 holding full cards plus one clipped card
whose width ends at the content edge (392 - 16 - 280 - 8 = 88 for 280px cards).
Build it from the same component function as the full cards, then cut every copy
line to what fits mid-word (`"Store na"`, `"★ 4.9 Exce"`, `"$16.0"`) and drop the
copy row's right padding. Product names keep their source weight.

### Two-tone lines ("Save $10 on orders over $35")

One `text` has one color. Make the accented part a `w-tag` (when the source shows a
pill) or a separate text.

```json
["div", {"layout/style": {"flex-direction": "row", "align-items": "center", "gap": 4}},
  ["w-tag", {"text": "Save $10", "color": "whimsy-blue", "deco": "fill", "size": "s"}],
  ["text", {"text": "on orders over $35", "font-size": "m", "color": "silver", "layout/style": {"flex": 1}}]]
```

### Category tabs with icons and a selected underline

Fixed-width columns so labels center; the selected tab gets a bold label, an accent
icon and a 3px accent bar drawn over the divider.

```json
["div", {"layout/style": {"flex-direction": "column"}, "group": true},
  ["div", {"layout/style": {"flex-direction": "row", "padding": {"top": 12, "bottom": 8, "left": 4}}},
    ["div", {"layout/style": {"flex-direction": "column", "align-items": "center", "gap": 4, "width": 64}},
      ["icon", {"icon-name": "house", "deco": "outline", "color": "green", "layout/style": {"width": 24, "height": 24}}],
      ["text", {"text": "**Home**", "font-size": "s", "text-align": "center", "layout/style": {"width": 64}}]],
    ["div", {"layout/style": {"flex-direction": "column", "align-items": "center", "gap": 4, "width": 96}},
      ["icon", {"icon-name": "cutlery", "deco": "outline", "layout/style": {"width": 24, "height": 24}}],
      ["text", {"text": "Restaurants", "font-size": "s", "text-align": "center", "layout/style": {"width": 96}}]]],
  ["w-divider", {}],
  ["w-shape", {"color": "green", "deco": "fill", "layout/style": {"width": 64, "height": 3, "margin": {"top": -3}}}]]
```

### Progress (delivery, steps)

`w-progress-bar` with `pos`, with endpoint markers as small siblings in a row.

```json
["div", {"layout/style": {"flex-direction": "row", "align-items": "center", "gap": 8}},
  ["w-avatar", {"color": "light-gray", "layout/style": {"width": 24, "height": 24}}],
  ["w-progress-bar", {"pos": 0.3, "color": "whimsy-blue", "layout/style": {"flex": 1}}]]
```

### Map with floating controls and a bottom sheet

`w-map` as the background leaf, an overlay column of the same height with
`justify-content: space-between` for top controls, a middle marker row and bottom
controls. The sheet follows as normal content, starting with a drag handle
(`w-shape` pill, light-gray, 40×5, `align-self: center`).

```json
["div", {"layout/style": {"flex-direction": "column"}},
  ["w-map", {"layout/style": {"height": 516, "margin": {"bottom": -516}}}],
  ["div", {"layout/style": {"flex-direction": "column", "justify-content": "space-between", "height": 516, "padding": {"top": 14, "right": 18, "bottom": 12, "left": 11}}},
    ["div", {"layout/style": {"flex-direction": "row", "justify-content": "space-between"}},
      ["w-button", {"text": "Menu", "icon-name": "menu-8", "deco": "outline", "color": "default", "size": "s", "layout/style": {"width": 92}}]],
    ["div", {"layout/style": {"flex-direction": "row", "padding": {"left": 158}}},
      ["icon", {"icon-name": "car-2", "deco": "outline", "layout/style": {"width": 28, "height": 28}}]],
    ["div", {"layout/style": {"flex-direction": "row"}},
      ["w-button", {"text": "Safety", "icon-name": "shield", "deco": "outline", "color": "default", "size": "s", "layout/style": {"width": 100}}]]]]
```

### Chips, selections and steppers

- Option chips (sizes, filters): `w-button` with an explicit `width` each, matching
  the source's treatment. Outlined: `deco: outline`, `color: silver`; selected:
  `color: default` with bold text (or `deco: fill`, `color: default` when the source
  fills it dark). Pale filled chips: `w-tag`, `deco: fill`, `color: light-gray`.
  Unavailable: `deco: fill`, `color: light-gray`, `~~XL~~`, `state: disabled`. Rows
  don't wrap unless you set `flex-wrap`.
- Quantity stepper: white outline pill surface 108×40 with `e-delete`, a centered
  count and `e-add`.
- Badge on an avatar: layer a 16px `w-shape` ellipse in a row with
  `justify-content: flex-end` over the avatar.
- An image that overlaps the next row (a car photo beside a title): give it negative
  top/bottom margins so its row keeps the title's height.
- A small illustration inside a banner (a tag, a box, a gift) reads better as the
  matching outline icon than as a tiny image placeholder.
- Section breaks between grouped iOS lists: a 10px `light-gray` fill across the full
  width (root padding 0).

## Icons

Find names by meaning with the MCP's icon lookup, several at once:
`how_to({"domain": {"type": "icon", "queries": ["share", "notification", "gear"]}})`.
A UI word lists its usual glyph first, and many results carry `looks_like`, what the
glyph draws. Pick a result whose `looks_like` matches the source icon.

Without a `looks_like`, check the name by eye once per app: `WF swatch <names...>` on
the icon check scratch board (SKILL.md, step 2). When a render reply says
`Auto-corrected icon name(s)`, the frame shows the **corrected** icon: treat that as
what you got. A name the MCP can't match clearly is refused with suggestions.

## Whimsical MCP behaviors to plan around

- `add_board_content` replies with `Frame: <id>`: that's the frame ID.
- `fetch {scope: <frame id>, detail: "detailed", limit: 200}` lists a frame's
  elements with positions, in reading order.
- `wireframe_edit` with `layout` replaces all of a frame's elements (and their
  groups) and keeps the frame ID. For one-property fixes, use operations mode
  (`operations: [{op: "update", id, ...}]`).
- A layout reports one validation error per call: run the checker first. `edit`
  reports every refused operation at once.
- `edit` → `add` `type: "link"` with `url`, `text`, `x`, `y` (top-left) makes a
  native link.
