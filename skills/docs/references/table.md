# Working with Tables

## Creating Tables

Add a table via `edit_board` with `type: "table"`:

### Markdown Format

```json
edit_board({
  "board_id": "<board_id>",
  "operations": [
    {"op": "add", "type": "table", "markdown": "| Feature | Status | Owner |\n|---------|--------|-------|\n| Auth | Done | Alice |\n| Search | WIP | Bob |\n| Export | TODO | Carol |"}
  ]
})
```

### Structured Format

```json
edit_board({
  "board_id": "<board_id>",
  "operations": [{
    "op": "add",
    "type": "table",
    "columns": ["Feature", "Status", "Owner"],
    "rows": [
      ["Auth", {"text": "Done", "color": "green", "icon_name": "star", "icon_placement": "right"}, "Alice"],
      ["Search", {"text": "WIP", "color": "yellow"}, "Bob"],
      ["Export", {"text": "TODO", "color": "red"}, "Carol"]
    ],
    "head_color": "blue",
    "head_style": "fill"
  }]
})
```

### Table Creation Options

| Field         | Values                                                                             | Default   |
| ------------- | ---------------------------------------------------------------------------------- | --------- |
| `columns`     | `["Name", "Status"]` or `[{"header": "Name", "width": 200}]`                       | -         |
| `rows`        | `[["cell", "cell"], ...]`, each cell a string or `{"text": "...", "color": "..."}` | -         |
| `head_color`  | Color keyword                                                                      | -         |
| `head_style`  | `fill` (default), `outline`, `hide`, `alt`                                         | `fill`    |
| `table_style` | `outline` (default), `fill`                                                        | `outline` |
| `styles`      | Cell styles by `"row,col"` key                                                     | -         |

### Styles Map

Apply cell-level styles by `"row,col"` position:

```json
"styles": {
  "1,1": "green",
  "2,1": {"color": "red", "deco": "fill", "bold": true, "align": "center"}
}
```

### Cell Text

Cell text is inline Markdown wherever cells are written: Markdown tables, `columns`/`rows`, cell edits and `add_rows`. `**bold**`, `_italic_`, `` `code` ``, `~strike~`, `[label](https://…)` and bare `https://` links are stored formatted. As in a GitHub table cell, other Markdown stays as typed: `# of users`, `> 5`, `- item` and `1. Step` keep their characters.

- Write `<br>` or a newline for a line break inside a cell. In a Markdown table, write `\|` for a `|`.
- A pair of `*`, `_` or `~` around text becomes formatting, so `2 * 3 * 4` loses its stars. Put such text in backticks to keep the stars (the cell shows it as code).
- A cell with a line longer than 500 characters, or with an image in it, is stored as typed.

`fetch` returns cells in the same Markdown.

## Editing Table Settings

Use `update` with `type: "table"` and at least one of `cells`, `head_style`, `head_color`, `table_style`, or `widths`. Omitted fields are preserved; `cells: []` alone writes no content.

```json
{
  "op": "update",
  "type": "table",
  "id": "<table_id>",
  "head_style": "alt",
  "head_color": "#7D82B8",
  "widths": [3200.4, 12]
}
```

- `head_style`: `fill`, `outline`, `hide`, or `alt`. Hiding/showing reinterprets the existing first stored row; it never adds/removes a row or rewrites bold, unlike the App's header toggle.
- `head_color`: built-in names/aliases, hex, or an existing board `custom-*` palette key. Fetch reports the key and its light-mode palette value, not the shaded or dark-mode fill.
- `table_style`: `fill` or `outline` (the default). Applies to body cells, including when the header is hidden; a cell's own decoration takes precedence.
- `widths`: one number per column, in order. Widths are rounded to whole pixels, from **45** to **10000** per column and at most **100000** for all columns together. **232** is the default width. Empty, wrong-length or non-finite lists are refused, as are widths that make the table too large to draw.
- Width and column edits are refused on tables with **zero stored rows**, even when the same update supplies cells. Header-only tables work. Header settings on an empty table are saved without redrawing it.
- Settings refuse null, false and empty values; set an explicit value to reset. A table `update` takes only the fields above: move or resize the table with an `update` without `type`.
- An update that changes the table's size redraws the groups and connectors that depend on it before saving. As in the App, the table stays in its frame, section or group, and the connectors attached to it follow their ends.

MCP limits (the App has none of these): a table can have at most 50 columns, 1000 stored rows (header included), 10000 cells (stored rows × columns), 2097152 characters of text, and columns 10000 pixels wide each and 100000 in all. A larger existing table can still be read and edited, but an edit can't grow a measure already over its limit: 49→50 columns is allowed and 50→51 is refused; a 60-column table can shrink or stay at 60. One request adds at most 500 rows and sends at most 5000 cells and 1048576 characters, at most 102400 per cell.

Edits to existing tables (table `update`, `add_rows`, `remove_rows`, `add_columns`, `remove_columns`) run in the order sent, after new tables and other board edits. A failure stops the remaining table operations and the `find_replace` and `delete_by_text` edits that run after them; edits that ran before them stay saved. Replies name the failed **0-based operation index**, the results confirmed before it and the table operations not attempted. Writes are not atomic: after a partial or uncertain save, fetch and send only what is missing; don't repeat the whole call.

Each operation's reply gives the table's new size, the rows it wrote (their 0-based stored positions and IDs, and their Markdown under the header row), the style facts of their cells, and the header, body and column settings. It doesn't repeat the rows it left alone: fetch the table to read all of it.

## Editing Table Cells

Update individual cells via `edit_board` update op with `type: "table"`:

```json
edit_board({
  "board_id": "<board_id>",
  "operations": [
    {"op": "update", "id": "<table_id>", "type": "table", "cells": [
      {"row": 0, "col": 1, "text": "Updated Header"},
      {"row": 1, "col": 1, "text": "Complete", "color": "green", "deco": "fill"},
      {"row": 2, "col": 2, "text": "Dave", "bold": true}
    ]}
  ]
})
```

### Cell Edit Schema

| Field   | Description                                                                                                                                                               |
| ------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `row`   | Row index (0-based; 0 = first stored row, the header when shown)                                                                                                          |
| `col`   | Column index (0-based)                                                                                                                                                    |
| `text`  | New cell text. Omit to keep the existing text; `""` clears; null is refused                                                                                               |
| `color` | Cell color: a built-in name (white, blue, red, green, yellow, orange, purple, gray, pink, indigo, mint, crimson), a `#RRGGBB` hex, or a `custom-*` palette key from fetch |
| `deco`  | `fill` (solid) or `outline` (tinted)                                                                                                                                      |
| `bold`  | Bold the whole cell's text (true/false); `bold:null` is refused                                                                                                           |
| `align` | `left`, `center`, `right`, or null to reset left                                                                                                                          |

A patch without `text` changes only the styles it names. `color:null` and `deco:null` restore the inherited value; `align:null` resets left. Empty style values are refused, and false is accepted only for `bold`. `bold:false` also removes bold applied to part of the text, keeping links and other formatting; repeating a format changes nothing. New tables get the same formatting, with headers bold by default.

`icon_name` takes an icon catalog name or alias; it is saved and read back as the catalog name. Unknown or empty names, and icons that can't be drawn, are refused before anything is saved. `icon_name:null` removes the icon **and resets placement left**; removing an icon while setting `icon_placement` to `left` or `right` is refused. `icon_placement` takes `left`, `right` or null (reset left), and works on its own. Edits that don't name an icon field leave the cell's icon and placement as they are. New tables accept the same fields in structured cells and the `styles` map; a field given in a `rows` cell overrides the same field in `styles`. Icon edits never change cell text.

Fetch and edit replies print `icon-name` (null when there is none) and `icon-placement` among a cell's effective styles.

Patches to the same cell apply in order; a later patch keeps the fields it omits. `text` replaces the whole cell from Markdown (see Cell Text).

### Adding Rows

`add_rows` adds a row per line of its `csv`, on board and doc tables alike:

```json
{ "op": "add_rows", "id": "<table_id>", "csv": "\"Smith, Jane\",Eng,\"says \"\"hi\"\"\"\nDeploy,Ops,Dave" }
```

- Put a cell that contains a comma in double quotes, and double a quote inside it (`"says ""hi"""`).
- Outside quotes, spaces around a cell are dropped; a quoted cell is kept as written.
- A row with fewer cells than the table has columns leaves the rest empty. A row with more is refused, and no row of that `add_rows` is added. Doc tables can take more columns first with `add_columns`.
- A line break inside a quoted cell isn't supported: a quote left open on its line is refused.

### Columns and Prepend

Board and doc tables accept `add_columns` with `headers` and optional `after`, and `remove_columns` with `indices`:

```json
{"op":"add_columns","id":"<table_id>","headers":["Priority","Owner"],"after":0}
{"op":"remove_columns","id":"<table_id>","indices":[1,3,1]}
```

- On boards, `before:0` prepends rows only when the header is hidden; with a visible header it is refused, as in the App. Hide the header first with `head_style:"hide"`, or use `after` to insert after a stored row. Columns can be prepended whether or not the header shows.
- `before` can't be combined with `after`, and only `before:0` is accepted. Doc tables don't accept `before`; leave both out to append, or give `after` an existing zero-based position.
- Every position in one operation refers to the table as it was before that operation. Prepending rows to a hidden-header table doesn't change existing content or formatting.
- New columns get fresh IDs and no body cells (they read as empty). Labels other than `""` need a visible header row. Labels never create a row.
- `widths` gives the new columns' widths, one per header, rounded and held to the limits of `widths` on a board table's `update`. Without it, a board table's new columns are **232** wide and a doc table's fit their text, from **80** to **320**.
- Removing columns ignores repeated positions, keeps at least one column, and reports the IDs and number of columns removed. Other columns keep their IDs, widths and content.
- Unlike the App, removing a column is refused when an open or resolved comment, or either end of a connector, is attached to one of its cells; the reply names them. Attachments are never detached.
- As in the App, a removed column's cell text stays stored; it no longer counts toward the text limit. MCP can't read or restore it: recovery is unavailable.

### Doc Table Widths

A doc table written in markdown gets a width for each column from its text, from **80** to **320**. Fetch shows them on the table's `;; widths:` line, in column order. `set_widths` changes them, one entry per column in order, `null` keeping a column's width:

```json
{ "op": "set_widths", "id": "<table_block_id>", "widths": [90, null, 320] }
```

Widths are rounded and held to the limits of `widths` on a board table's `update`. A doc's text is 700 wide, 1050 in a wide doc. Board tables set widths with `update` instead.

## Reading Tables

Use `fetch` with the table's ID:

```json
fetch({"id": "<table_id>"})
```

Returns Markdown, dimensions, every column's ID and width in order, header settings, body decoration and the order of stored rows, including on empty or oversized tables. Cell anchors identify the visible header and body rows. Stored-row positions include row 0 whether the header is visible or hidden.

Fetch prints the default cell styles for header and body rows, then only the cells with explicit overrides or styles that differ from those defaults. A cell's bold counts as its own only when it differs from its row's default: a header with `bold:false` or a body cell with `bold:true` prints; cells typed in the App normally don't. Hiding or showing the header can change which cells print. `whole-cell-marks` is the formatting a cell applies to new typing; `text-bold` reports whether the saved text is bold (`all`, `mixed` or `none`). Colours show their light-mode palette values, not shaded or dark-mode fills.

## Tips

- Use `fetch` to see existing table contents and dimensions before editing
- Row 0 addresses the first stored row, whether the header is visible or hidden
- Cells are 0-indexed for both row and column
- Tables can be connected to other objects via connectors using `temp_id`
- Cell edits can grow rows (within the limits above); `add_rows`, `remove_rows`, `add_columns` and `remove_columns` also edit existing tables.
