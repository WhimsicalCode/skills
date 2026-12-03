# flow.json

`flow.json` is your reading of one function: its steps, the links between them, and which lines
of the code each one stands for. The flowchart is drawn from it, so whatever the language, the
rest of the run is the same. `codeflow.py check` checks it and fails with every problem it finds,
each with what to do.

```json
{
  "title": "place_order",
  "source": {"file": "src/checkout.py", "symbol": "place_order", "lines": [62, 113],
             "language": "python", "commit": "4f2a9c1"},
  "direction": "top-down",
  "steps": [
    {"id": "start", "kind": "start", "label": "place_order(cart, customer)", "lines": [62, 63]},
    {"id": "empty", "kind": "decision", "label": "Cart empty?", "lines": 64},
    {"id": "raise_empty", "kind": "error", "label": "Raise EmptyCartError", "lines": 65},
    {"id": "items", "kind": "loop", "label": "For each item in the cart", "lines": 72},
    {"id": "stock", "kind": "io", "label": "Look up its stock", "lines": 73},
    {"id": "price", "kind": "call", "label": "Price the order", "lines": 84, "flow": "price_order.json"},
    {"id": "placed", "kind": "end", "label": "Return the placed order", "lines": 113},
    {"id": "no_credit", "kind": "end", "label": "Refuse: no credit", "lines": 91, "failure": true}
  ],
  "links": [
    {"from": "start", "to": "empty"},
    {"from": "empty", "to": "items", "label": "No"},
    {"from": "empty", "to": "raise_empty", "label": "Yes"},
    {"from": "items", "to": "stock", "label": "Next item"},
    {"from": "stock", "to": "items", "label": "Out of stock", "lines": 75}
  ],
  "groups": [
    {"id": "stock_check", "label": "Check the stock", "steps": ["items", "stock"]}
  ],
  "skipped": [
    {"lines": 68, "why": "logging"}
  ]
}
```

## Fields

- **title**: what the chart is called, usually the function's name. The board is
  `<title> flowchart`.
- **source**: where the code is. All of it is optional, but give what you know:
  - `file`: its path, relative to the folder you were started in. With `lines`, `check` reads
    it to find branches you left out (see below).
  - `symbol`: the function, method or handler (`place_order`, `OrderService.place`).
  - `lines`: the first and last line of the code you charted, `[first, last]`.
  - `language`, `commit` (the short hash from `git rev-parse --short HEAD`, if it's a git
    repository) and `url` (a link to the code, if the user gave one).
- **direction**: `top-down` (the default) or `left-right`.
- **steps**: everything that happens, each once:
  - `id`: a short name, letters, digits and `_` (`check_stock`). Links use it.
  - `kind`: one of the kinds below.
  - `label`: what happens, in plain words, as a reader of the chart would say it: "Cart empty?",
    "Charge the card", not `if not cart.items:`. At most 80 characters, and 3 lines (`\n`).
    Only the `start` step reads like code: the function's name and its main arguments.
  - `lines`: the line it stands for, or `[first, last]` for several. Give it whenever you
    know the lines.
  - `failure`: `true` on an `end` that gives up without raising: a refusal, an error code,
    `null` for "not found".
  - `flow`: on a `call`, the file of the called function's own flowchart, in the same folder,
    when you chart it too (`"price_order.json"`).
- **links**: the arrows, `from` one step `to` another. List a decision's main branch first, the
  one the code takes when everything goes well: the chart puts it in a straight line.
  - `label`: required on every link out of a `decision`, and out of a `loop` with two links:
    `Yes` and `No`, or the case (`Card`, `Invoice`, `Anything else`), or `Next item` and `Done`.
  - `lines`: the lines a link stands for, like a `case`, `except`, `break` or `continue`.
- **groups**: optional boxes around steps that belong together: a `try` block, a retry loop, a
  transaction, a phase of the function. Two groups either hold none of the same steps, or one
  holds all of the other's. Use one to three, not one per `if`.
- **skipped**: lines you left out on purpose, with why: logging, metrics, comments, type
  checks that can't fail. `check` counts them as covered, and the report lists them.

## Kinds

| Kind | For | Drawn as |
| --- | --- | --- |
| `start` | where the function starts: its name and main arguments | purple pill |
| `step` | something it does: work out, set, build, wait | plain box |
| `decision` | a choice: `if`, `switch`, `match`, a ternary, a guard | yellow diamond |
| `loop` | the head of a loop: `for`, `while`, a retry | orange hexagon |
| `call` | a call to another function of the code, worth its own chart | dashed blue box |
| `io` | a read or write outside the function: database, network, file, queue, email | blue parallelogram |
| `end` | a return, or the end of the function | green pill; red outline with `failure` |
| `error` | a raise or throw, or a crash it lets through | red pill |

## The checks

`codeflow.py check flow.json` fails on:

- a field it doesn't know, an id used twice, or a kind not in the table;
- a label that's empty, over 80 characters or over 3 lines;
- no `start`, more than one, or no `end` or `error`;
- a link to a step that isn't there, the same link twice, or a link into `start`;
- a decision with fewer than two links out, or one without a label;
- a `start`, `step`, `call` or `io` with more than one link out (make the choice a `decision`),
  or an `end` or `error` with any;
- a step the start doesn't lead to;
- groups that overlap without one holding the other;
- more than 80 steps: chart part of the function, or chart a called function on its own.

It warns about:

- **branches you didn't cover**: lines of the source, inside `source.lines`, that start with
  a branch word (`if`, `elif`, `else if`, `switch`, `match`, `case`, `when`, `for`, `while`,
  `catch`, `except`, `return`, `raise`, `throw`, `break`, `continue`, `yield`, `guard`) and that
  no step, link or `skipped` entry covers. Each is a place where the code can go another way:
  give it a step or a link, or put it in `skipped` with why;
- steps from which no `end` or `error` can be reached (a loop that never stops: fine for a
  server's main loop, a mistake otherwise);
- a decision label over 40 characters, which makes a big diamond;
- labels that read like code (`==`, `!=`, `&&`, `||`, `=>`, `;`): say it in words;
- more than 40 steps, which is hard to read: offer to fold some steps together.
