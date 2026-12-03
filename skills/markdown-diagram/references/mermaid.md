# Writing the diagram's Mermaid

Each diagram is a Mermaid file, `<name>.mmd`, next to its image, `<name>.png`. Both are
committed with the docs. The `.mmd` file is the diagram's source: anyone can read it, review it
in a diff and change it, with or without Whimsical, and it's what you draw again when the
diagram changes. `<name>` is lowercase words joined by hyphens, saying what it shows:
`how-an-order-is-placed`, not `diagram-1`.

Write standard Mermaid. Whimsical draws it as an editable diagram, so keep to what both draw.

## A flowchart

For steps, a process, a pipeline, or how the parts of a system connect.

```mermaid
flowchart TD
  customer[/"Customer places<br>an order"/]:::source
  api["Orders API"]:::step
  stock{"In stock?"}:::decision
  backorder(["Back-order email"]):::result
  db[("Orders DB")]:::store
  worker["Fulfilment worker"]:::step
  carrier["Carrier"]:::actor
  shipped(["Shipped"]):::result
  customer --> api --> stock
  stock -->|Yes| db
  stock -->|No| backorder
  db --> worker
  worker --> carrier --> shipped
```

- **Direction**: `flowchart LR` (left to right) when the longest row has 6 boxes or fewer,
  `flowchart TD` (top down) when it's longer, so the image stays readable at a doc's width.
- **Boxes**: one per line, `id["Label"]`, with the label in quotes. `<br>` breaks a line. Keep
  labels short and plain, about four words a line, at most three lines. Write a quote inside a
  label as `#quot;`. Keep the words the doc uses, and file and command names as they are.
- **Arrows**: `a --> b`; `a -->|Label| b` for what goes along it or, out of a decision, which
  answer it is; `a -.-> b` dotted, for a path that only sometimes happens. Draw only links that
  exist.
- **Groups**: `subgraph id ["Title"]` ... `end` around boxes that belong together, sparingly.
- **Kinds**: end each box with `:::<kind>`, from the table below. `mddiagram.py build` adds
  the `classDef` lines that colour them, so don't write those yourself.

### Kinds

Two colours, so the diagram reads at a glance: what comes from outside in blue, what the project
does and makes in dark purple. Each kind has its shape; write the box in that shape.

| Kind | Shape | Drawn as | For |
| --- | --- | --- | --- |
| `source` | `id[/"..."/]` | blue parallelogram, outlined | what comes in: a request, a file, a user's input |
| `actor` | `id["..."]` | blue box, filled | who or what acts from outside: a person, an agent, another service |
| `step` | `id["..."]` | dark purple box, filled | what the project does: a script, a service, a function |
| `data` | `id["..."]` | dark purple box, outlined | what it reads or writes: a file, a message, a record |
| `store` | `id[("...")]` | dark purple cylinder, outlined | where data lives: a database, a bucket, a queue |
| `decision` | `id{"..."}` | dark purple diamond, outlined | a question; each arrow out is labelled with its answer |
| `result` | `id(["..."])` | dark purple pill, filled | where it ends: what comes out, or a way it fails |

If the user asks for other colours, or the repository's other diagrams use them, define the
classes yourself with `classDef`; `build` leaves classes you define alone. Whimsical snaps each
colour to the nearest one it has.

## Other diagrams

The Whimsical MCP also draws these from Mermaid, as a flowchart's `data.mermaid`. Use them when
the diagram is one of these, with the colours left to Whimsical:

- a state machine: `stateDiagram-v2`;
- data and its relations: `erDiagram`, `classDiagram`;
- a hierarchy that isn't files: `mindmap`;
- periods and what happened in them: `timeline`;
- a system's parts, by level: `C4Context`, `C4Container`.

Messages back and forth in order (`sequenceDiagram`) aren't among them: draw those as a
flowchart, or leave the Mermaid in the doc for GitHub to draw.

## What build and save add

`build` appends a block between `%% markdown-diagram colours` and
`%% end of markdown-diagram colours` with a `classDef` for each kind the diagram uses, and replaces it when the kinds change. `save`
appends two comments, the board's link and its folder:

```text
%% Whimsical board: https://whimsical.com/<board id>
%% Whimsical folder: <folder id>
```

Mermaid ignores comments, in Whimsical and on GitHub. Leave these lines as they are.
