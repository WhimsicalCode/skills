---
name: sequence-diagrams
compatibility: "Needs the Whimsical MCP server (https://mcp.whimsical.com/mcp) connected: its tools do the work."
description: "Create and edit sequence diagrams in Whimsical. Use when the user wants to show messages between actors, services or systems over time, such as an API call flow, an auth handshake or a protocol."
---

# Creating Sequence Diagrams

These are the Whimsical MCP server's tools. Where this guide says `how_to("<topic>")`, read the reference of that name below if this skill has one, or call the `how_to` tool.

## Create

Create the board with `create_resource(resource_type:'board')`, then add the diagram to it:

```json
add_board_content({
  "type": "sequence_diagram",
  "board_id": "<board_id>",
  "data": {
    "diagram": "Client ->> API: POST /login\nAPI ->> Auth: Validate credentials\nAuth -->> API: Token\nAPI -->> Client: 200 OK + JWT"
  }
})
```

The response includes a **Scope** ID (first participant): use it with `fetch(scope: ...)` for structured reads.

## Data Format

Preferred: `data.diagram` with arrow syntax. JSON structure is also accepted; `"arrow": "dashed"` draws a dashed message:

```json
"data": {"interactions": [{"from": "Client", "to": "Server", "message": "GET /users"}, {"from": "Server", "to": "DB", "message": "SELECT *"}]}
```

JSON message labels are kept as written: punctuation, whitespace, line breaks and `<br/>` stay text. `messages` or `steps` can stand for `interactions`; `source`/`sender` for `from`, `target`/`receiver` for `to`, `label`/`text` for `message`, and `style` for `arrow`. Names match ignoring case, and participants appear in order of first use. A string entry is read as diagram syntax, such as a `sequenceDiagram` header, a `%%` comment or a participant declaration. An entry that can't be read is refused, not skipped. Limits: 1,000 entries and 1,000 messages, 2,000 participants, and 102,400 characters per string.

## Syntax Reference

### Basic Messages

```
A ->> B: Request
B -->> A: Response
A ->> B:
```

Every message line needs the `:`, even without text.

### Arrow Styles

| Syntax   | Meaning                              |
| -------- | ------------------------------------ |
| `->>`    | Solid line with an arrowhead         |
| `-->>`   | Dashed line with an arrowhead        |
| `->`     | Solid line, no arrowhead             |
| `-->`    | Dashed line, no arrowhead            |
| `<<->>`  | Solid line, arrowheads at both ends  |
| `<<-->>` | Dashed line, arrowheads at both ends |

### Notes, Blocks and More

```
title Checkout
autonumber
box Aqua Shop
participant U as User
participant W as Web
end
Note right of W: Beside W
loop Every minute
  W ->> +API: Poll
  alt Ready
    API -->> -W: Result
  else Not yet
    API -->> W: Wait
  end
end
create participant P as Payments
U ->> P: Pay
destroy P
U -x P: Done
```

These draw as Mermaid draws them: notes as yellow boxes beside or over lifelines; `loop`/`alt`/`opt`/`par`/`critical`/`break` blocks as frames, their `else`/`and`/`option` sections divided by dashed lines; `rect rgb(...)` as a colored background; `box` around its participants; `activate`/`deactivate` and `+`/`-` as bars on lifelines; `destroy` as a lifeline that ends at a cross (`create` declares a participant, drawn from the top); `autonumber` as numbers before message labels; and `title` above the diagram. Except numbers, which are part of the labels, these are separate shapes: sequence diagram edits don't move them.

### Self-Messages

```
A ->> A: Process internally
```

### Participants

Participants are defined implicitly by first use, left to right. Use short names for clean diagrams:

```
Client ->> Server: Request
Server ->> DB: Query
DB -->> Server: Results
Server -->> Client: Response
```

Declare them first to set their order or type, or to use a name containing `: > < +`:

```
actor User
participant DB@{"type":"database"}
participant FE as Front-end
User ->> FE: Log in
FE ->> DB: Find user
```

Types: actor, boundary, control, database, collections, queue.

## Full Example: Authentication Flow

```json
add_board_content({
  "type": "sequence_diagram",
  "board_id": "<board_id>",
  "data": {
    "diagram": "Browser ->> Auth0: Login request\nAuth0 -->> Browser: Redirect to login page\nBrowser ->> Auth0: Username + Password\nAuth0 ->> Auth0: Validate credentials\nAuth0 -->> Browser: Authorization code\nBrowser ->> API: Code + client secret\nAPI ->> Auth0: Exchange code for token\nAuth0 -->> API: Access token + ID token\nAPI -->> Browser: Set session cookie"
  }
})
```

## Positioning

- Omit `x`/`y` for auto-positioning below existing content
- Use `placement` (top-level param, not inside `data`) for relative positioning:
  ```json
  add_board_content({
    "type": "sequence_diagram",
    "board_id": "<board_id>",
    "placement": {"relative_to": {"x": 0, "y": 0, "width": 500, "height": 300}, "direction": "below"},
    "data": {"diagram": "..."}
  })
  ```

## Reading (Structured)

Use `fetch` with `scope` set to a sequence diagram's group root ID to get structured participant/message data:

```
participant,2xK9Fm,[locked: false] Alice
participant,7hN3Pq,database,[locked: true] Bob
Messages:
9jL5Rw: 2xK9Fm -- 7hN3Pq [locked: false] from_endpoint=circle to_endpoint=diamond labels=[{"id":"L","text":"Login request"}]
```

A plain box has no type between its ID and label; `edit_sequence_diagram` with `type: "participant"` turns a participant back into one.

This is read notation, not diagram syntax. `--` doesn't show direction: `from_endpoint` and `to_endpoint` give the sender's and receiver's ends, and `labels` lists each label's ID and text in drawn order. Detailed reads add label anchors and offsets, and the message's type, colours, line, background and font size. `[locked: …]` comes before any text, so a label can't pass for it. See `how_to("fetch")` for output limits.

## Editing (Structured)

Use `edit_sequence_diagram` to modify sequence diagrams by ID:

```json
edit_sequence_diagram({
  "board_id": "<board_id>",
  "id": "<any_participant_id>",
  "update": [
    {"id": "<participant_id>", "label": "New Name", "type": "database"},
    {"id": "<message_id>", "label": "Updated message", "deco": "dashes"}
  ],
  "delete": ["<participant_or_message_id>"],
  "insert": {
    "participants": [{"name": "Cache", "type": "database", "after_id": "<participant_id>"}],
    "messages": [
      {"from_id": "<from_pid>", "to_id": "Cache", "label": "Lookup", "after_id": "<message_id>"},
      {"from_id": "Cache", "to_id": "<from_pid>", "label": "Hit", "deco": "dashes", "head": "arrow"}
    ]
  }
})
```

### edit_sequence_diagram Fields

- **update**: Participants take `label` and `type` (participant/actor/database/boundary/control/collections/queue). Set `type` to `"participant"` to return a participant to a plain box, clearing its icon and icon decoration; omit `type` to keep them. Resetting an already plain box changes nothing. Messages take scalar `label` only with at most one label, or `labels` patches by ID, plus the styles below. Empty replacement deletes and reports the label ID; never send scalar `label` and `labels` together. See `how_to("edit")` for label actions and positions.
- **delete**: Remove participants (cascades to connected messages) or messages by ID
- **insert.participants**: `{name, type?, after_id?}`. `after_id` is the participant it goes after, left to right; without it, it goes at the end. Each new participant needs a message in the same call.
- **insert.messages**: `{from_id, to_id, label?, labels?, deco?, head?, tail?, bg_deco?, font_size?, text_color?, after_id?}`. Label actions on inserts are add-only. `head` is `arrow` unless given. `after_id` is the message it goes after, top to bottom; without it, it goes at the end. Each end is a participant ID or a name: a name matches a participant's label ignoring case, is refused with the candidate IDs when several match, and otherwise makes a new participant at the end.

### Message styles

Updates and inserted messages take `head` and `tail`: `arrow`, `circle`, `diamond`, `fork`, `zero-one`, `one-one`, `zero-many`, `one-many` or `none`. **`head` is the receiver's (to) end and `tail` the sender's (from)**, whichever way the message points, including self messages. On update, an omitted or null end is kept and `"none"` removes it. A plain `update` op on a message takes `from_endpoint`/`to_endpoint` instead; participants take neither.

`deco` is `outline` (thin solid), `dashes` or `fill` (thick). `bg_deco:"white"` paints a label plate, null clears. `font_size` uses the connector size vocabulary (`m` resets). `text_color` is a palette key or hex for the whole message; null resets it. Omitted styles are kept on update and default on insert. `false`, unknown values, `bg_deco:"white"` on a thick line and a `text_color` that wouldn't show on the white label background are refused. Diagram creation doesn't take these styles; set them with `edit_sequence_diagram` afterwards.

### What an Edit Keeps

Every participant and message keeps its ID through `edit_sequence_diagram`, and inserted ones are the only new IDs. Deletes and inserts lay the diagram out again where it is, keeping each message's labels, line, arrowheads and colours and each participant's type and colour. A message with several labels is moved as it is; deleting it to write it again loses its labels.

A diagram is its participants joined by messages. A call that would leave a participant with no message to the rest is refused and nothing is saved: delete that participant too, or insert a message to it in the same call.

### Text-Based Editing

Use `find_replace` or `delete_by_text` for simple text changes. See `how_to("edit-diagram")`.

## References

Read these when the task needs them:

- `references/edit-diagram.md`: Editing Compound Diagrams
