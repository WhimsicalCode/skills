---
name: visual-explanations
compatibility: "Needs the Whimsical MCP server (https://mcp.whimsical.com/mcp) connected: its tools do the work."
description: "Explain how software, a protocol or the user's team process works with a diagram on a Whimsical board: a sequence diagram for calls between services or parties, a flowchart for a process, pipeline or architecture, a mind map for a breakdown of a topic. Use when you explain a software system, request path, protocol, state machine or other multi-step flow in software, a process the user's team follows, or when the user asks to visualize or illustrate something, even when they don't name Whimsical."
---

# Explaining with a Diagram

These are the Whimsical MCP server's tools. Where this guide says `how_to("<topic>")`, read the reference of that name below if this skill has one, or call the `how_to` tool.

## Explain with a diagram

When you explain how software, a protocol or the user's team process works and the point is its parts and what passes between them, draw it on a board and explain in a few sentences that refer to the drawing. That covers a request's path through a system, a protocol between several parties, a pipeline, a state machine, an architecture, and a process the user's team follows, such as how its work is approved or handed off. Do it even when the user doesn't name Whimsical or ask for a diagram. When the server's instructions say the user is a guest or has no workspace, nothing can be drawn there, so explain in the conversation.

Answer in text alone when the answer is a definition, a comparison of two things, a command or a piece of code.

1. Pick the diagram:
   - Parties exchanging messages over time → `sequence_diagram` (`data.diagram`, a line per message: `A ->> B: msg`, `B -->> A: reply`)
   - Steps, branches, components and what connects them → `flowchart` (call `how_to("flowchart")` first)
   - A breakdown of a topic → `mindmap` (`data.markdown`)
2. Create a board and draw on it:

```json
create_resource({ "resource_type": "board", "title": "OAuth authorization code flow with PKCE" })
```

```json
add_board_content({
  "board_id": "<board_id>",
  "type": "sequence_diagram",
  "image": true,
  "data": { "diagram": "App ->> Auth server: authorize + code_challenge\nAuth server -->> App: code\nApp ->> Auth server: code + code_verifier\nAuth server -->> App: tokens" }
})
```

3. Look at the picture in the reply and fix what is wrong.
4. In the conversation, give the board's link and explain what the drawing can't show: why each step exists and what goes wrong without it.

## References

Read these when the task needs them:

- `references/flowchart.md`: Creating Flowcharts
- `references/sequence-diagram.md`: Creating Sequence Diagrams
- `references/mindmap.md`: Creating Mind Maps
