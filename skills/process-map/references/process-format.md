# process.json

`process.json` is your reading of one process: who does the work (the lanes), what happens in
each lane (the steps), how one step leads to the next (the links), and what the source leaves
unclear. The map is drawn from it, so whatever the source (an SOP, a thread, a transcript), the
rest of the run is the same. `procmap.py check` checks it and fails with every problem it finds,
each with what to do.

```json
{
  "title": "Purchase requests",
  "source": {"kind": "doc", "file": "process-maps/purchase-requests/source.md",
             "name": "the purchase requests SOP", "date": "reviewed 3 November 2026"},
  "lanes": [
    {"id": "requester", "label": "Requester"},
    {"id": "manager", "label": "Line manager"},
    {"id": "finance", "label": "Finance"}
  ],
  "steps": [
    {"id": "start", "kind": "start", "lane": "requester", "label": "Needs to buy something", "lines": 5},
    {"id": "form", "kind": "step", "lane": "requester", "label": "Fill in the purchase request form", "lines": 10},
    {"id": "rejects", "kind": "decision", "lane": "manager", "label": "Reject it?", "lines": 13},
    {"id": "edit", "kind": "step", "lane": "requester", "label": "Edit the request and submit it again", "lines": 14},
    {"id": "budget", "kind": "decision", "lane": "finance", "label": "Budget left?", "lines": 15},
    {"id": "no_budget", "kind": "gap", "lane": "finance", "label": "Not said what happens with no budget left"},
    {"id": "wait_invoice", "kind": "wait", "lane": "finance", "label": "Wait for the supplier's invoice", "lines": 23},
    {"id": "paid", "kind": "end", "lane": "finance", "label": "Invoice paid", "lines": 24}
  ],
  "links": [
    {"from": "start", "to": "form"},
    {"from": "form", "to": "rejects", "label": "The request"},
    {"from": "rejects", "to": "budget", "label": "No"},
    {"from": "rejects", "to": "edit", "label": "Yes, with the reason", "lines": 14},
    {"from": "edit", "to": "rejects"},
    {"from": "budget", "to": "wait_invoice", "label": "Yes"},
    {"from": "budget", "to": "no_budget", "label": "No"},
    {"from": "wait_invoice", "to": "paid"}
  ],
  "unclear": [
    {"about": "edit", "what": "How many times can a request be sent back?", "lines": 14}
  ],
  "skipped": [
    {"lines": [29, 30], "why": "notes on where to ask questions"}
  ]
}
```

## Fields

- **title**: what the process is, in a few words ("Purchase requests", "Refunds", "Enterprise
  onboarding"). The board is `<title> process map`, and the SOP `<title> SOP`.
- **source**: where the process comes from. All of it is optional, but give what you know:
  - `kind`: `doc` (an SOP, a how-to, a policy, a wiki page), `thread` (a Slack or Teams thread,
    an email chain), `transcript` (a meeting) or `text` (a description someone wrote for you).
  - `file`: the text you read, relative to the folder you were started in: the user's file, or
    the copy you saved as `process-maps/<name>/source.md`. `check` reads it to check the
    `lines`, and to find decisions you left out.
  - `name`: what the user calls it ("the purchase requests SOP", "the #support-ops thread").
  - `url`: a link to the original, if the user gave one. It goes on the board.
  - `date`: when it was written or last reviewed, as the source says ("4 December 2026").
- **lanes**: who does the work, in the order the process first reaches them, the lane of the
  first start at the top. One lane per role, team or system that acts in the process.
  - `id`: a short name, letters, digits and `_` (`finance`, `line_manager`). Steps use it.
  - `label`: the lane's title on the map: "Finance", "Line manager", "ERP", "Customer". At most
    40 characters. A role, not a person's name, unless the user asks for names.
- **steps**: everything that happens, each once:
  - `id`: a short name, letters, digits and `_` (`check_budget`). Links use it.
  - `kind`: one of the kinds below.
  - `lane`: the id of the lane that does it. **Leave it out when the source doesn't say who
    does a task**: the step goes in a lane called "Not said who", and the map and the report ask
    who. A decision that's a rule nobody is named for (a threshold) goes in the lane that has the
    work at that point. A `gap` without a lane sits in the lane of the step before it.
  - `label`: what happens, in the source's words, cut to a short phrase that starts with its
    verb: "Raise a purchase order in the ERP", not "PO creation". A decision asks a question:
    "Over 5,000 EUR?". At most 80 characters on 3 lines (`\n`); 40 for a decision.
  - `lines`: the line of the source it comes from, or `[first, last]`. Give it on every step
    but gaps.
  - `failure`: `true` on an end where the process stops without its outcome: refused,
    cancelled, closed with no refund.
- **links**: the arrows, `from` one step `to` another, in the order things happen. List a
  decision's usual answer first.
  - `label`: required on every link out of a decision: the answer ("Yes", "No", "Over 25,000
    EUR", "Card"). On a hand-off, what's handed over, if the source says ("The purchase order").
    At most 40 characters.
  - `lines`: the lines a link stands for, like the sentence that says what happens on a "no".
- **unclear**: what the source leaves open that the map can't show as a gap: a question asked
  in a thread and never answered, a rule with no owner, two people saying different things.
  - `what`: the question or the gap, as a sentence ("Who tells the customer? Asked, not
    answered.").
  - `about`: the step it's about, if any.
  - `lines`: where the source raises it.
- **skipped**: lines you left out on purpose, with why: a title, small talk, notes on something
  else. `check` counts them as covered.

## Kinds

| Kind | For | Drawn as |
| --- | --- | --- |
| `start` | what sets the process off: a request, a signed contract, a customer writing in | purple pill |
| `step` | something someone does | white box |
| `decision` | a choice, a check, an approval, a threshold ("Over 5,000 EUR?") | yellow diamond |
| `wait` | waiting for someone or something, or for time to pass ("Wait for the invoice", "Wait 30 days") | orange hexagon |
| `subprocess` | a process of its own that the source names but doesn't describe ("supplier onboarding") | dashed blue box |
| `end` | a way the process finishes | green pill; red with `failure` |
| `gap` | something the source doesn't say: what happens on an answer it gives no outcome for, or between two steps it doesn't join | dashed red box |

A gap's label says what's missing: "Not said what happens if the CFO doesn't approve". It has
no link out, or one to what the source says happens after it.

## Hand-offs, ways back and parallel work

- **A hand-off** is a link from one lane to another. `check` lists them, and the board's text
  counts them. Nothing to mark: put each step in the lane that does it.
- **A way back**, like sending a request back to be changed, is a link to an earlier step. `check`
  finds those and the map draws them dotted.
- **Work done at the same time**: give a step a link to each thing that starts after it ("Send
  the setup guide" leads both to "Wait for their metadata" and to "Run the admin training").
  Only a decision chooses between its links; the others all happen.
- **Several starts**: a part of the process set off by something else ("The customer sends a
  security questionnaire") gets its own start.

## The checks

`procmap.py check process.json` fails on:

- a field it doesn't know, an id used twice, a kind not in the table, or a missing title;
- a label that's empty or too long, or two lanes with the same label;
- a step in a lane that isn't in `lanes`, or a lane with no step in it;
- no start, or no end;
- a link to a step that isn't there, the same link twice, or a link into a start;
- a decision with fewer than two links out, or one without its answer;
- a start, step, wait or subprocess that leads nowhere, an end with a link out, or a gap with
  more than one;
- a step no start leads to;
- lines past the end of the source;
- more than 60 steps or 15 lanes.

It warns about:

- **lines of the source that mention a decision, a wait or an approval** ("if", "unless",
  "otherwise", "wait", "until", "within 3 days", "approve", "reject", "sign-off", "escalate")
  that no step, link, unclear entry or skipped entry covers. Each is a place the process can
  branch or stop: give it a step or a link with its `lines`, add it to `unclear`, or put it in
  `skipped` with why;
- labels that share no word with the lines they cite: keep the source's words, or fix the lines;
- steps from which no end or gap can be reached;
- a decision label that isn't a question, or over 40 characters;
- a decision with no lane: a rule goes in the lane that has the work at that point;
- links out of a step that read like answers ("Yes", "No"): make the choice a decision;
- an email address or a phone number on the map;
- more than 35 steps or 8 lanes, which is hard to read.
