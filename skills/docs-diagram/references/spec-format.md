# The diagram spec

Each diagram is a spec, `<name>.diagram.json`, next to its image, `<name>.png`. Both are
committed with the docs: the spec is how the diagram is updated later, without redrawing it from
the image. `<name>` is lowercase words joined by hyphens, saying what it shows:
`how-an-order-is-placed`, not `diagram-1`.

`docsdiagram.py build` checks the spec and fails with every problem it finds, each with what to
do.

## A flowchart

For steps, a process, a pipeline, or how the parts of a system connect.

```json
{
  "title": "Acme Shop: how an order is placed",
  "nodes": [
    {"id": "customer", "kind": "source",   "label": "Customer places\nan order"},
    {"id": "api",      "kind": "step",     "label": "Orders API"},
    {"id": "stock",    "kind": "decision", "label": "In stock?"},
    {"id": "db",       "kind": "store",    "label": "Orders database"},
    {"id": "worker",   "kind": "step",     "label": "Fulfilment worker"},
    {"id": "carrier",  "kind": "actor",    "label": "Carrier"},
    {"id": "sorry",    "kind": "result",   "label": "Back-order email"},
    {"id": "shipped",  "kind": "result",   "label": "Shipped"}
  ],
  "edges": [
    {"from": "customer", "to": "api"},
    {"from": "api", "to": "stock"},
    {"from": "stock", "to": "db", "label": "Yes"},
    {"from": "stock", "to": "sorry", "label": "No"},
    {"from": "db", "to": "worker"},
    {"from": "worker", "to": "carrier"},
    {"from": "carrier", "to": "shipped"}
  ]
}
```

- `title`: the board's title. Start with the project's name, so the board is easy to find.
- `nodes`: each with an `id` (letters, digits, `_` or `-`), a `kind` and a `label`. Labels are
  short and plain: under 80 characters, at most three lines (`\n` breaks a line), about four
  words a line. Keep the words the doc uses, and file and command names as they are.
- `edges`: `from` and `to` are node ids. A `label` says what goes along it or, out of a
  decision, which answer it is. `"optional": true` draws it dotted, for a path that only
  sometimes happens.
- `direction` (optional): `left-right` or `top-down`. Leave it out: `build` runs it left to
  right when the longest row has 6 nodes or fewer, and top down when it's longer, so the image
  stays readable at a doc's width.
- `colors` (optional): `{"primary": "dark-purple", "secondary": "blue"}` is the default. Set it
  only when the user asks for other colours, or the repository's other diagrams use them.
  Accepted: `blue`, `dark-purple`, `green`, `dark-green`, `orange`, `purple`, `red`, `silver`,
  `whimsy-blue`, `yellow`.
- `board`: written by `docsdiagram.py save`, never by hand: the board's `id`, `url` and the
  `folder_id` of the folder it's in.

### Kinds

Two colours, so the diagram reads at a glance: what comes from outside in the secondary colour
(blue), what the project does and makes in the primary one (dark purple).

| Kind | Drawn as | For |
| --- | --- | --- |
| `source` | blue parallelogram, outlined | what comes in: a request, a file, a user's input |
| `actor` | blue box, filled | who or what acts from outside: a person, an agent, another service |
| `step` | dark purple box, filled | what the project does: a script, a service, a function |
| `data` | dark purple box, outlined | what it reads or writes: a file, a message, a record |
| `store` | dark purple cylinder, outlined | where data lives: a database, a bucket, a queue |
| `decision` | dark purple diamond, outlined | a question; each edge out is labelled with its answer |
| `result` | dark purple pill, filled | where it ends: what comes out, or a way it fails |

## A sequence diagram

For who sends what to whom, in order: a request through services, a sign-in, a webhook.

```json
{
  "title": "Acme Shop: paying for an order",
  "type": "sequence",
  "diagram": "Shop -> Payments API: Charge the card\nPayments API -> Bank: Authorise\nBank --> Payments API: Approved\nPayments API --> Shop: Paid"
}
```

One message a line: `A -> B: message` for a call, `-->` for a reply, `->>` for one that doesn't
wait. Whimsical lays it out and colours it; `colors` and `direction` don't apply.

## A mind map

For a hierarchy that isn't files: the parts of a product, the topics of a guide.

```json
{
  "title": "Acme Shop: what the platform is made of",
  "type": "mindmap",
  "markdown": "# Acme Shop\n## Storefront\n### Catalogue\n### Checkout\n## Back office\n### Orders\n### Refunds"
}
```

The first heading is the centre, each deeper heading a level out.
