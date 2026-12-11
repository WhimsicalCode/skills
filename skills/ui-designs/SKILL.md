---
name: ui-designs
compatibility: "Needs the Whimsical MCP server (https://mcp.whimsical.com/mcp) connected: its tools do the work."
description: "Design high-fidelity UI in Whimsical as live HTML: an app screen, a web page, a mockup or a clickable prototype, on a board in a device frame or in a doc. Use for every UI design, mockup, screen or page design, prototype, or mobile, tablet or desktop UI that isn't low-fidelity; use wireframes only for a wireframe or a low-fidelity sketch."
---

# Designing UI as Live HTML

These are the Whimsical MCP server's tools. Where this guide says `how_to("<topic>")`, read the reference of that name below if this skill has one, or call the `how_to` tool.

## Design UI as live HTML

Fidelity decides what to make:

- **Low fidelity → wireframe.** A wireframe, a lo-fi layout, or a sketch of a screen or flow, where structure matters and visual design doesn't: make a wireframe (`how_to("wireframe")`).
- **High fidelity → live HTML, always.** Every other UI design, mockup, app screen, web page, dashboard or prototype: make it live HTML in Whimsical, an HTML view on a board or an HTML block in a doc. It looks like the finished product, with real colors, type and content, and responds to clicks and typing. Never make a high-fidelity design as a wireframe or with shapes.

When it isn't said, a design is high fidelity.

1. Write the design as one self-contained HTML document: CSS, JavaScript and images (as data URLs or inline SVG) inline, no links to other pages and no network requests, which the sandbox blocks. Switch between screens in JavaScript.
2. Write the first screen's full content in the markup, as it should look before any script runs: until someone plays it, a board shows a still image of the HTML and CSS without running scripts. Use JavaScript for what changes after a click or keystroke.
3. Lay it out to fill its frame, as a page fills its window: a full-height column with a scrolling middle, or a page that scrolls.
4. Put it where the user wants it:
   - On a board, add an HTML view with `edit_board`. For a phone app, use a device frame and keep content clear of its status bar, camera island and rounded corners (`how_to("edit")`, HTML views):

```json
edit_board({
  "board_id": "<board_id>",
  "operations": [{ "op": "add", "type": "html", "html": "<!doctype html>…", "frame_type": "iphone-14", "text": "Home", "x": 0, "y": 0 }]
})
```

- In a doc, insert an HTML block with `edit_doc`, giving the height it fills, such as 760 for a phone app and 600 for a desktop page (`how_to("doc")`, HTML blocks):

```json
edit_doc({
  "doc_id": "<doc_id>",
  "operations": [{ "op": "insert_html", "html": "<!doctype html>…", "height": 760, "width": 390 }]
})
```

5. For several screens of a flow, put each in its own view side by side, or switch between them in one prototype; ask which the user prefers when it isn't clear.
6. Give the user the link. A board's HTML view runs on a double-click or its Play button; a doc's block runs as it is.

## References

Read these when the task needs them:

- `references/edit.md`: Editing Boards and Docs
- `references/doc.md`: Creating and Editing Docs
