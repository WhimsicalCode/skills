# sequence.json

`sequence.json` is your reading of one flow: who takes part, and what they say to each other, in
order. The diagram is drawn from it, so whatever the source (code, a test, a doc, a conversation),
the rest of the run is the same. `seqdiagram.py check` checks it and fails with every problem it
finds, each with what to do.

```json
{
  "title": "Place an order",
  "source": {"kind": "code", "file": "src/routes/orders.ts", "entry": "POST /orders",
             "lines": [10, 49], "commit": "4f2a9c1"},
  "participants": [
    {"id": "web", "label": "Web app"},
    {"id": "api", "label": "Orders API", "group": "Acme backend"},
    {"id": "db", "label": "Postgres", "type": "database", "group": "Acme backend"},
    {"id": "pay", "label": "Globex Pay"}
  ],
  "steps": [
    {"from": "web", "to": "api", "label": "POST /orders", "ref": {"lines": 10},
     "reply": "201 Created, with the order's id",
     "calls": [
       {"from": "api", "to": "db", "label": "Find the open cart", "reply": "The cart", "ref": {"lines": 16}},
       {"break": "Cart empty", "steps": [
         {"from": "api", "to": "web", "label": "400 Your cart is empty", "return": true, "ref": {"lines": 18}}
       ]},
       {"loop": "Up to 3 attempts", "steps": [
         {"from": "api", "to": "pay", "label": "POST /v1/charges", "reply": "Paid, declined or failed",
          "ref": {"file": "src/payments.ts", "lines": [8, 12]}}
       ]},
       {"note": "Waits 0.5 s more after each failed attempt", "over": ["pay"]}
     ]}
  ],
  "skipped": [
    {"what": "Logging and metrics", "why": "noise"}
  ]
}
```

## Fields

- **title**: what the flow is, in a few words ("Place an order", "Refund a customer"). The board
  is `<title> sequence diagram`.
- **source**: where the flow comes from. All of it is optional, but give what you know:
  - `kind`: `code`, `test`, `doc`, `mermaid`, `conversation` or `text`.
  - `file`: its path, relative to the folder you were started in. It's the file `ref`s point
    into unless they name another.
  - `entry`: where the flow starts: a route (`POST /orders`), a function, a test's name, a
    section of a doc.
  - `lines`: the first and last line of the entry point, `[first, last]`.
  - `commit` (the short hash from `git rev-parse --short HEAD`, in a git repository) and `url`
    (a link to the source, if the user gave one).
- **participants**: everyone in the flow, left to right in the order they first act. Put whoever
  starts it first.
  - `id`: a short name, letters, digits and `_` (`api`, `order_db`). Steps use it.
  - `label`: its name on the diagram: "Orders API", "Postgres", "Support". At most 40
    characters. Two participants can't have the same label.
  - `type`: how it's drawn, one of the types below. Leave it out for a plain box.
  - `group`: a name for the box drawn around it and its neighbours ("Acme backend", "Billing
    team"). Participants in a group are next to each other in the list.
- **steps**: what happens, in order. Each step is a message, a note or a block, below.
- **skipped**: what you left out on purpose, each `{"what": ..., "why": ...}`: logging, metrics,
  retries of no interest, a side flow you'd chart on its own. The report lists them.

## Messages

A message is one participant telling or asking another something:

- `from` and `to`: participant ids. The same id twice is something a participant does itself
  ("Price the order").
- `label`: what it says, in plain words or as the API call it is: "Find the open cart",
  "POST /orders", "order-confirmation event". At most 80 characters, and 2 lines (`\n`).
- `reply`: what comes back, when the sender waits for an answer: "The cart", "201 Created",
  "Not found". It's drawn as a dashed arrow back, right after the message and everything in its
  `calls`.
- `calls`: what the receiver does before it replies: the steps it takes, in order, as a list of
  steps. That's how a call through several participants keeps its shape: the web app calls the
  API, the API calls the database and the payment provider, then the API replies. Steps in
  `calls` start from the receiver. A message with a `reply` and no `calls` gets a bar on the
  receiver's lifeline while it answers.
- `return`: `true` for an answer that isn't a `reply`: an early return from inside a block
  ("401 Sign in first"), or a response that comes long after. Drawn dashed. A message with
  `return` has no `reply` or `calls`.
- `ref`: where the message comes from, so it can be checked:
  - `file`: the file, when it isn't `source.file`;
  - `lines`: the line, or `[first, last]`;
  - `section`: the doc's heading it comes from, for a doc.

## Notes

`{"note": "Retries 3 times", "over": ["pay"]}`: a yellow note over one participant, or over two
next to each other (`["web", "api"]`). With one, `"side": "left"` or `"right"` puts it beside the
lifeline instead. At most 120 characters. Use notes sparingly: for what the arrows can't say.

## Blocks

Blocks hold steps that happen only sometimes, or several times, or at once. Each is drawn as a
frame around its steps, its kind and label in the corner.

| Block | For | Written as |
| --- | --- | --- |
| `alt` | one of several ways: `if` and `else`, a `switch`, success or failure | `{"alt": [{"when": "Card accepted", "steps": [...]}, {"when": "Card declined", "steps": [...]}]}` |
| `opt` | something that only happens sometimes: an `if` with no `else` | `{"opt": "Has a coupon", "steps": [...]}` |
| `loop` | something repeated: for each item, a retry, polling | `{"loop": "For each item", "steps": [...]}` |
| `par` | things that happen at the same time: `Promise.all`, a fan-out | `{"par": [{"when": "Email", "steps": [...]}, {"when": "Stats", "steps": [...]}]}` |
| `break` | a way the flow stops early: an error, a refusal | `{"break": "Out of stock", "steps": [...]}` |

`alt` and `par` take two or more branches, each with its `when`. List an `alt`'s main branch
first, the one taken when everything goes well. A `break` usually ends with a `return` message
to whoever is waiting.

## Participant types

| Type | For | Drawn as |
| --- | --- | --- |
| (none) | a service, an app, a module, a team | a box |
| `actor` | a person: a user, a customer, an agent | a box with a person icon |
| `database` | a database or a store: Postgres, Redis, S3 | a box with a database icon |
| `queue` | a queue or a stream: SQS, Kafka, a job queue | a box with a list icon |
| `boundary` | the edge of a system: a UI, a public API, in UML | a box with its UML icon |
| `control` | something that coordinates, in UML | a box with its UML icon |
| `collections` | many of the same thing, in UML | a box with its UML icon |

## The checks

`seqdiagram.py check sequence.json` fails on:

- a field it doesn't know, an id used twice, or a type not in the table;
- fewer than two participants, or a participant with no message to or from it;
- two participants with the same label, or a group whose participants aren't next to each other;
- a message to or from a participant that isn't there;
- an empty label, or one too long: 80 characters and 2 lines for a message or a reply, 40 for a
  participant, 60 for a block, 120 for a note;
- a `return` with a `reply` or `calls`, or a `reply` on a message to the same participant;
- an `alt` or `par` with fewer than two branches, or a branch with no `when` or no steps;
- a block or `calls` with no steps;
- a note over a participant that isn't there, over more than two, or with a `side` over two;
- a `ref` whose lines are past the end of its file;
- something that looks like a secret anywhere in the file: a bearer token, a JWT, an API key, a
  password or token written out (`password=...`), a private key or a card number. A board is
  shared: write a placeholder like `<token>` instead;
- more than 20 participants or 100 messages (replies included): chart part of the flow, and put
  the rest in a diagram of its own.

It warns about:

- **messages without a `ref`**, when the source is code or a test: say where each comes from;
- an email address, a long random-looking string, or a `ref` to a file it can't find;
- steps in a message's `calls` that don't start from its receiver;
- steps after a `return` in the same list, which can't happen;
- labels that read like code (`db.carts.findOpen(id)`, `=>`, `;`, `&&`): say it in words, or as
  the API call it is;
- a label over 50 characters, or blocks more than 4 deep: hard to read;
- more than 12 participants or 50 messages: offer to split the flow.
