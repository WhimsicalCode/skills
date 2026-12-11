---
name: docs
compatibility: "Needs the Whimsical MCP server (https://mcp.whimsical.com/mcp) connected: its tools do the work."
description: "Create, read and edit Whimsical docs: markdown content, blocks, tables, embeds, mentions and nested boards and pages. Use when you write a document, notes, a spec or a plan the user will keep or share, or when the user asks to read or change a doc."
---

# Creating and Editing Docs

These are the Whimsical MCP server's tools. Where this guide says `how_to("<topic>")`, read the reference of that name below if this skill has one, or call the `how_to` tool.

## Creating a Doc

Create the doc with `create_resource`, then write its content with `edit_doc` and one `append_blocks` operation:

```json
create_resource({ "resource_type": "doc", "title": "Project Plan" })
```

```json
edit_doc({
  "doc_id": "<doc_id>",
  "operations": [
    {"op": "append_blocks", "markdown": "# Goals\n\n- Ship Q3\n- Reduce churn\n\n## Timeline\n\nDetails go here..."}
  ]
})
```

`markdown` supports headings, lists, links, code blocks, and tables, and the tags below for what markdown can't write: mentions, links to Whimsical items, highlights, line breaks and callouts. `append_blocks` needs no block IDs and no fetch first: it adds to the end of the doc, so send it again to add more. Pass `add_page_to_id` instead of `parent_id` to `create_resource` to add the doc as a new page next to an existing file.

## Reading a Doc

```json
fetch({"id": "<doc_id>"})
```

Returns block-level content with block UUIDs you can target with `edit_doc` operations. Reads return up to 200 blocks (set `limit` for a smaller page), in document order. When more matching blocks follow, the reply ends with the exact next-page call:

```json
fetch({"id":"<doc_id>","format":"markdown","limit":200,"cursor":"<cursor from the reply>"})
```

A cursor pages the read it came from: its `select_kinds`, `grep_text`, `format` and link apply, and others given with it are ignored, with a line saying so. A block link starts inclusively at that block; a heading link stays inside its section on every page. The cursor continues after the last returned block. `select_ids` names the blocks directly and cannot be combined with `cursor`.

Pages read the doc as it is now, not a snapshot. An unchanged prefix is not repeated or skipped; inserted, deleted or moved blocks elsewhere can change later pages. If the block the page ended on is gone or no longer matches, fetch refuses the cursor: read from the start. Wrong-doc, old-version and unreadable cursors are refused too.

Pass `format: "markdown"` to read each block's text as markdown with the tags below, prefix included (`## `, `- `, `1. `, `> [!NOTE] `):

```
[:p {:id "<block_uuid>"} "Ask <mention id=\"<user>\">Ada Lovelace</mention> about <comment id=\"<thread>\">the plan</comment> in <ref id=\"<item>\">Roadmap</ref>"]
```

The prefix isn't text in the block: `## ` says it's a heading, `> [!WARNING] ` that it's a warning callout, and the text after it is what the block holds. Write that string back with `update_block` and nothing changes; change part of it and only that part changes. (A block whose tags and formatting nest more than 64 deep, such as that many overlapping comments, reads but is refused when written.) Tables still read as CSV with their cell anchors, and nested files as `[:nest ...]`: neither is written back this way. An empty block reads as `""`.

## Doc Markdown Tags

Everything that writes doc text (`update_block`, `insert_after_block`, `append_blocks`, `replace_content`, `replace_text`'s `new`, table cells) takes these besides markdown:

| Write                                         | Gets                                                                                                                    |
| --------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| `@[Ada Lovelace]`                             | A mention of the one person who can see the doc with that full name                                                     |
| `<mention id="<user>">Ada Lovelace</mention>` | A mention of that person, the id as `fetch` shows it                                                                    |
| `<ref id="<item>">Roadmap</ref>`              | A link badge to that Whimsical item, its id or base58 id                                                                |
| `<mark>text</mark>`                           | Highlighted text                                                                                                        |
| `<br>`                                        | A line break inside the block                                                                                           |
| `> [!NOTE] text`                              | A callout: `NOTE`, `TIP`, `IMPORTANT`, `WARNING` or `CAUTION` set its colour and icon; `CALLOUT` keeps the style it has |
| `5. item` on a list's first item              | The list starts at 5                                                                                                    |
| `<comment id="<thread>">text</comment>`       | Nothing: marks where an existing thread already is, as `fetch` shows it                                                 |

- A mention by name must match one person exactly; several or none is refused, listing who was found. A mention by id must be someone who can see the doc, found under the name you wrote. Mentions don't notify anyone.
- A `<ref>` must name an item you can read in this workspace, or the edit is refused. A plain URL is still best effort: it becomes a badge when it can, a link otherwise.
- Links and mentions the block or table cell you rewrite already holds are kept as they are, without a lookup, when you write their tag back. The same tag anywhere else is looked up like a new one.
- `> [!WARNING] Freeze starts Friday.` on one line is one callout block. `> [!TYPE]` alone on a line makes each quoted line after it a callout block. A new callout is level 1; an existing one keeps its level. `fetch`'s markdown format marks a callout with `:callout` beside its id, `[:p {:id "…" :callout :warning} "> [!WARNING] Freeze starts Friday."]`.
- A comment tag never adds, moves or removes a comment: comments follow their text, as below. Use `edit_comment` for comments. A comment tag on new text, or naming a thread that isn't on that block or cell, is refused.
- Any other `<...>` is text. A backslash makes the next character literal: `\*`, `\_`, `\<`, `\[`, `\#` and the like; `fetch` writes text that way where it would otherwise read as markdown or a tag.
- Tags aren't read inside code.

## Editing a Doc

Doc operations go to `edit_doc` and board operations to `edit_board`; both take the table row and column operations. Doc operations:

| Op                               | Purpose                                          |
| -------------------------------- | ------------------------------------------------ |
| `replace_text`                   | Change words in place, anywhere in the doc       |
| `update_block`                   | Rewrite a single block's markdown                |
| `insert_after_block`             | Insert one or more blocks after a given block    |
| `append_blocks`                  | Add markdown at the end, or fill an empty doc    |
| `delete_block`                   | Remove a block                                   |
| `replace_content`                | Rewrite the whole body (title preserved)         |
| `insert_embed` / `update_embed`  | Insert or update safe URL/reference embeds       |
| `set_block_style`                | Style an existing toggle or custom callout       |
| `insert_nest`                    | Create a file inside the doc                     |
| `move_block`                     | Reposition any block, keeping its ID             |
| `update_cells`                   | Update cells inside a doc table block            |
| `set_widths`                     | Set a doc table's column widths                  |
| `add_columns` / `remove_columns` | Doc table column ops (works on board tables too) |
| `add_rows` / `remove_rows`       | Doc table row ops (works on board tables too)    |
| `insert_html` / `update_html`    | Add, replace or resize a live HTML block (demos) |

### Examples

```json
edit_doc({
  "doc_id": "<doc_id>",
  "operations": [
    {"op": "update_block", "id": "<block_uuid>", "markdown": "## Updated heading"},
    {"op": "append_blocks", "markdown": "## New section\n\nMore text."}
  ]
})
```

Rewrite the whole body:

```json
edit_doc({
  "doc_id": "<doc_id>",
  "operations": [{"op": "replace_content", "markdown": "# Fresh start\n\nAll new content."}]
})
```

`replace_content` matches the new markdown against the blocks the doc has. A block whose text you keep, or mostly keep, keeps its ID and its comments, and its text is merged as `update_block` merges it. A divider you keep is left as it is, an image keeps its ID when only its caption changes, and a table keeps its ID: one whose cells read the same is left as it is, and one you change keeps its style and has its rows rewritten in place: columns are matched by their header, a row you keep, or mostly keep, keeps its ID, and a cell you leave as it reads keeps its formatting and comments. To change only a cell's formatting, use `update_cells`. Blocks you leave out are deleted, and new ones go where you wrote them. Nested files stay where they are. Replacing a doc with its own content changes nothing.

Pass `dry_run: true` to see first what it would keep, change and delete, and which comment threads it would leave with no text to hang on, without saving anything. Send it as the edit's only operation:

```json
{ "op": "replace_content", "markdown": "...", "dry_run": true }
```

Update a doc table cell:

```json
edit_doc({
  "doc_id": "<doc_id>",
  "operations": [{
    "op": "update_cells",
    "id": "<table_block_uuid>",
    "cells": [{"row": 1, "col": 0, "value": "New value"}]
  }]
})
```

Row 0 is the header.

## Changing Text in Place

For a typo, a renamed term or a reworded sentence, use `replace_text`. It changes only the text it matches, so comments, links, mentions and formatting around it stay:

```json
edit_doc({
  "doc_id": "<doc_id>",
  "operations": [{"op": "replace_text", "old": "exprot", "new": "export"}]
})
```

- `old` is matched against the text as the doc reads: a link or mention by its title, a line break inside a block as `\n`, no markdown and no tags. It must appear once in the doc; set `all: true` to replace every occurrence, or `block_id` to search one block. A table block's ID searches its cells. In a cell, `old` must lie within one paragraph: `fetch` puts each of a cell's paragraphs on a line of its own, and a match across them is refused.
- If `old` isn't found exactly, it is tried again with curly quotes, dashes and non-breaking spaces made plain. Not found, the error quotes the closest text.
- `new` is inline markdown (`**bold**`, `[text](https://example.com)`, a Whimsical URL becomes a link badge) with the tags above, except in a code block, where it's written as is. `\n` is a line break inside the block; a blank line is refused. An empty `new` deletes the text.
- New text keeps formatting that covered **all** of `old`, so a word inside bold stays bold. A comment on any of `old` covers `new`.
- A match can't start or end inside a link's title: include the whole title or none of it.

`update_block` rewrites a whole block, but merges the markdown onto it rather than rebuilding it. Words you keep keep their comments; a link or mention you write back by its title (or its URL) stays a link; a callout, an ordered list's starting number, a checklist item's task and a toggle stay. Formatting markdown can write (bold, italic, strikethrough, code, links) is yours to set or remove; highlight stays on the text it was on.

The tags decide more, one block at a time: a block whose markdown has a `<mention>`, `@[...]` or `<ref>` keeps only the mentions and item links it writes as tags, and one with a `<mark>` keeps only the highlights it writes. Pass `exact: true` to make the markdown decide everything it can write: then mentions, item links and badges not written as tags or URLs, highlights outside `<mark>`, line breaks not written as `<br>`, a callout without its marker, and a list start written as `1.` go.

Pass `expect` with the block's text as you read it, plain or as `format: "markdown"` shows it, and the update is refused if someone changed it since:

```json
{ "op": "update_block", "id": "<block_uuid>", "markdown": "Ship **Q4**", "expect": "Ship Q3" }
```

`update_cells` merges each cell the same way. Each line of the value is a paragraph of the cell, merged onto the paragraph in its place when the value has as many lines as the cell has paragraphs.

The reply names what an edit took away: comment threads left without text (they no longer show in the doc), threads moved onto a whole block because most of their text was rewritten, and links and mentions removed. Put back what you didn't mean to remove.

## Nested Files

A nest is a file that lives **inside** the doc: a board, doc, folder or multipage (a file with pages) rendered in the doc's body. It is not a link to a file stored elsewhere: the nested file's parent is the doc.

`insert_nest` creates one. `nest_type` is `page` (a doc), `board` or `folder`. A nested multipage can't be created this way: it is only reported by `fetch` as `:nest-type :multipage`:

```json
edit_doc({
  "doc_id": "<doc_id>",
  "operations": [
    {"op": "insert_nest", "nest_type": "board", "title": "Architecture"},
    {"op": "insert_nest", "nest_type": "page", "title": "Appendix", "after_id": "<block_uuid>"}
  ]
})
```

With `after_id` the nest lands directly after that block; without it, at the end of the doc. The response reports each new nest's id: nothing in the request names it.

`move_block` repositions any block, nests included, without minting a new ID, so comments anchored on it survive:

```json
edit_doc({
  "doc_id": "<doc_id>",
  "operations": [{"op": "move_block", "id": "<block_uuid>", "after_id": "<other_block_uuid>"}]
})
```

Omit `after_id` to move the block to the top of the body.

### One id, two things

A nest's block ID **is** the nested file's item ID. The same handle works for the doc ops (`move_block`, `delete_block`) and for `fetch`ing the nested file to read or edit its own contents. Either rendering of it is accepted, uuid or base58.

`fetch` on the doc reports a nest like this:

```
[:nest {:id "<block_uuid>" :item-id "<base58>" :nest-type :board :title "Architecture" :mode :embed}]
```

`mode` is how the nest renders: `embed` renders the file inline, `nest` shows a collapsed card. It defaults to `embed` for a board and `nest` for a doc, folder or multipage.

### Two sharp edges

- `delete_block` on a nest **moves the nested file to trash**. It is recoverable from there, but this is a file deletion, not just a block removal.
- `replace_content` **keeps nests where they are**: new text written after the block before a nest goes before the nest. Move a nest with `move_block`.

## Limitations

- `update_block` and `insert_after_block` need the block's UUID: call `fetch` first to get them.
- `update_block` markdown is one block: write a line break inside it as `<br>`. A space written where one was keeps it too.
- `update_block` refuses table blocks: edit table content with `update_cells`, `add_rows`, `remove_rows`, `add_columns`, or `remove_columns` instead.
- `update_block` refuses nest blocks: edit a nested file through its own ID, and reposition the nest with `move_block`.
- Doc operations go to `edit_doc`; board operations go to `edit_board`.
- `replace_content` does not change the title: rename the doc with `update_resource`.

## Embeds

`insert_embed` embeds a supported provider URL or an accessible existing Whimsical board, task or note card. It creates no nested file and grants no access. Give exactly one nonempty `url` or `ref` (item ID); omit `after_id` to append, or name an existing block to insert after it. `update_embed` targets an existing embed block with `id` and at least one of `url`, `ref`, `fit`, `height`, `presentation`; changing its target keeps its block ID, position and comments. URL/ref cannot be null or supplied together. Iframe HTML and caller-supplied `src` are never accepted; URLs must be http(s), at most 2048 characters. One edit's embed operations can touch at most 50 distinct Whimsical items, counting both new refs and the items embeds already show; split larger changes across calls.

```json
{
  "doc_id": "<doc_id>",
  "operations": [
    { "op": "insert_embed", "url": "https://www.youtube.com/watch?v=vtF4GZzmpPk", "fit": "text" },
    { "op": "insert_embed", "ref": "<board_id>", "fit": "page", "presentation": false },
    { "op": "update_embed", "id": "<embed_block_uuid>", "height": null, "fit": null }
  ]
}
```

Providers: YouTube, Vimeo, Loom, Figma, Airtable, Canva and Hex, plus Whimsical URLs (resolved like `ref`). `fit` is `text` or `page`; null resets to text. `presentation` is a boolean for Whimsical **boards only**; null resets to false.

Height follows the resolved target, never a dormant stored height:

- YouTube/Loom/Vimeo: `height_mode: fixed`, `aspect_ratio: 16:9`. Any supplied height, even null, refuses.
- Figma/Airtable/Canva/Hex: `height_mode: adjustable`, effective `height` and `height_default`. Height must be finite and at least **76**; null resets to **525** (smaller values refuse, never clamp).
- Task/note: `height_mode: content`; any supplied height refuses.
- Board: `height_mode: responsive` with its stored `aspect_ratio`, or `height_mode: board` with effective `height` when there is no ratio. **All board height writes refuse**: the App's resize needs a rendered width to save the matching ratio.

Changing target category drops ignored height/ratio settings and reports a dropped height. Going back never revives it. Both fetch formats print `[:embed {:id "…" :embed "youtube" :url "…" :fit "text" :height_mode "fixed" :aspect_ratio "16:9"}]`, or `:ref "<short-id>"` with presentation for Whimsical targets. `delete_block` deletes only the embed, never its referenced item.

An inaccessible, deleted or trashed target reads with its stored `ref` and `height_mode: unavailable`, with no claimed effective height; you can change fit or replace the target, but height/presentation writes require a readable target.

## HTML blocks: UI designs, prototypes and interactive demos

An HTML block is an HTML file the app runs live in a sandboxed frame (scripts, no network). Use one for a high-fidelity UI design, a mockup or a clickable prototype in a doc (`how_to("ui-design")`), and for a demo, a calculator or a small tool. Write it as one self-contained document, with its CSS, JavaScript and images (as data URLs or inline SVG) inline, and switch between screens in JavaScript; links to other pages and network requests are blocked. `insert_html` takes `html`, the whole document as a string (at most 2 MB UTF-8), `height`, optional `width`, optional `file_name` (default `page.html`; it always ends in `.html`) and optional `after_id` (default: append).

The block is `height` px tall (40–4000), always: the HTML fills it as a page fills its window, and scrolls inside it when it's taller. It doesn't grow to fit the HTML, so choose the height for what the prototype is: about 760 for a phone app, so a whole screen shows, and around 600 for a desktop page or a tool. `width` in px (160–4000) makes the block that wide, as 390 for a phone app; without one, or with `null`, the block fits the doc's text width. Lay the HTML out for that size: a screen that fills its window (`height: 100%`, a full-height flex column) fills the block, and a page that's longer scrolls in it.

`update_html` takes the block's `id` and any of a new `html` (with optional `file_name`), `height` and `width`: a new `html` replaces the block's file, keeping its ID and position. HTML blocks can't be edited in place, only replaced. Fetch shows each as `[:html {:id "…" :file-name "page.html" :file-size 1234 :height 760}]`, with `:width` when it has one.

## Toggle lists and custom callouts

`set_block_style` styles an **existing** block, without changing its content, ID, comments, indent or the blocks indented beneath it. Supply `id` and at least one of `toggle`, `callout`:

```json
{
  "doc_id": "<doc_id>",
  "operations": [
    { "op": "set_block_style", "id": "<existing_block_uuid>", "toggle": true },
    { "op": "set_block_style", "id": "<other_block_uuid>", "callout": { "icon": "bulb", "color": "purple" } },
    { "op": "set_block_style", "id": "<another_block_uuid>", "callout": null }
  ]
}
```

- `toggle: true` converts a paragraph or bullet to a toggle-list item; `false` converts a toggle to a bullet. Existing toggles with true, paragraphs/bullets with false, and styles already applied are unchanged: no write. Other block types refuse either toggle value. The indented blocks remain its contents, as in the App.
- `callout` requires both `icon` (catalog name or alias, as in `edit_board`; see `how_to("icons")`) and `color` (a palette name or alias callouts can draw: not white, smoke or slate, nor hex/custom swatches). New callouts get level 1; existing levels stay. A new style restyles the whole callout the block is in, as in the App. Null removes the callout and its style from that block only; clearing an absent callout is unchanged. Blocks that do not support callouts refuse rather than silently discarding the style.
- The target must exist **when the call starts**, and still exist when the operation runs. To style a new block: insert it, `fetch` to get its ID, then make a separate `set_block_style` call. Doc replies report counts, not inserted block IDs; there are no temporary block IDs or same-call targeting.

Markdown fetch entries mark toggles with `:toggle true` and custom callouts with `:callout :callout`, `:callout_icon` and `:callout_color`. EDNL shows the existing tag/attributes. These attributes describe the style; they are not Markdown syntax. Passing the fetched Markdown back to `update_block` keeps toggle/custom callout style. Preset `> [!NOTE]`, `[!TIP]`, `[!IMPORTANT]`, `[!WARNING]` and `[!CAUTION]` markers still work unchanged.

## References

Read these when the task needs them:

- `references/table.md`: Working with Tables
