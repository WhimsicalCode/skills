---
name: plans-and-write-ups
compatibility: "Needs the Whimsical MCP server (https://mcp.whimsical.com/mcp) connected: its tools do the work."
description: "Write an implementation plan, spec, design doc, architecture write-up, exploration findings, comparison of options or decision record as a Whimsical doc, with its diagrams on boards nested in the doc. Use when you produce a plan or write-up the user will review, keep or share, even when they don't name Whimsical, but not for a personal plan such as a trip."
---

# Writing Plans and Write-ups

These are the Whimsical MCP server's tools. Where this guide says `how_to("<topic>")`, read the reference of that name below if this skill has one, or call the `how_to` tool.

## A plan or write-up is one doc

A plan, spec, design, comparison of options, set of findings or decision record goes in one Whimsical doc, which the user can share, comment on and edit. Write it there even when the user doesn't name Whimsical. When they name another place, such as a file path, use that instead. Keep a personal plan, such as a trip, in the conversation. When the server's instructions say the user is a guest or has no workspace, nothing can be created there, so answer in the conversation.

A plan, spec, design or write-up of how something works draws that thing on a board nested in the doc: its architecture, the request or data flow, its states, or the rollout steps. Decide what the diagram shows before you write, and write the doc around it.

1. Create the doc, titled by its subject:

```json
create_resource({ "resource_type": "doc", "title": "SAML single sign-on: implementation plan" })
```

2. Write the doc in one `edit_doc` call: the text that leads up to the diagram, the nested board, then the rest. Open with the recommendation or decision in one or two sentences, then the reasons, then the steps or options, then the open questions. Compare options in a table. The reply gives the new board's ID.

```json
edit_doc({
  "doc_id": "<doc_id>",
  "operations": [
    { "op": "append_blocks", "markdown": "We should ...\n\n## How sign-in works\n\n..." },
    { "op": "insert_nest", "nest_type": "board", "title": "Sign-in flow" },
    { "op": "append_blocks", "markdown": "## Steps\n\n..." }
  ]
})
```

3. Draw the diagram on the nested board:

```json
add_board_content({
  "board_id": "<nested board id>",
  "type": "sequence_diagram",
  "image": true,
  "data": { "diagram": "Browser ->> App: GET /login\nApp ->> IdP: AuthnRequest\nIdP -->> App: SAML response" }
})
```

Look at the picture in the reply and fix what is wrong. `how_to("flowchart")` has the flowchart format; mind maps take `data.markdown`.

A doc with more than one diagram nests each board in step 2's call, between the `append_blocks` of the text around it: `insert_nest` without `after_id` goes at the end of the doc, after the text sent before it.

4. Give the user the doc's link and two or three sentences on what it holds and what you need from them. The full text stays in the doc.

See `how_to("doc")` for tables, mentions, callouts and editing blocks later.

## References

Read these when the task needs them:

- `references/doc.md`: Creating and Editing Docs
- `references/flowchart.md`: Creating Flowcharts
