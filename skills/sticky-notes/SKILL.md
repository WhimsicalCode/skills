---
name: sticky-notes
compatibility: "Needs the Whimsical MCP server (https://mcp.whimsical.com/mcp) connected: its tools do the work."
description: "Add sticky notes to a Whimsical board. Use for brainstorming output, retrospectives, lists of ideas, pros and cons, or grouping ideas by color."
---

# Creating Sticky Notes

These are the Whimsical MCP server's tools. Where this guide says `how_to("<topic>")`, read the reference of that name below if this skill has one, or call the `how_to` tool.

## Create Sticky Notes

Adds sticky notes to a board, arranged in a 4-column grid. Create the board with `create_resource(resource_type:'board')` first:

```json
add_board_content({
  "type": "sticky_notes",
  "board_id": "<board_id>",
  "title": "Sprint Retro",
  "data": {
    "notes": [
      {"content": "## What went well\nGreat team collaboration", "color": "green"},
      {"content": "## What went well\nShipped on time", "color": "green"},
      {"content": "## To improve\nMore testing needed", "color": "orange"},
      {"content": "## To improve\nDocumentation gaps", "color": "orange"},
      {"content": "## Action items\nAdd integration tests", "color": "blue"},
      {"content": "## Action items\nUpdate API docs", "color": "blue"}
    ]
  }
})
```

## Note Schema

| Field     | Description                                         |
| --------- | --------------------------------------------------- |
| `content` | Markdown text (supports headers, bold, lists, etc.) |
| `color`   | Optional color (default: `yellow`)                  |

## Valid Colors

`yellow` (default), `blue`, `green`, `red`, `orange`, `purple`, `white`, `dark-purple`, `dark-green`, `brown`, `pale-red`

## Tips

- Use color to group related notes (e.g., green for positives, red for issues)
- Content supports full markdown: `**bold**`, `## headings`, `- lists`
- Notes auto-arrange in a 4-column grid
- Great for brainstorming, retrospectives, pros/cons lists, categorized ideas

## References

Read these when the task needs them:

- `references/colors.md`: Color Reference
