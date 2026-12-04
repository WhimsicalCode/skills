# Working on Sequence Diagram

For people changing the skill. What it does, and how to install and use it, is in its guide,
[docs/sequence-diagram.md](../../docs/sequence-diagram.md).

```text
skills/sequence-diagram/
  SKILL.md                    the workflow the agent follows
  references/
    sequence-format.md        sequence.json, the contract the agent writes a flow in
    sources.md                how to read each kind of source into it
  scripts/
    seqdiagram.py             check (and the secrets it refuses), build
docs/examples/sequence-diagram/
  orders.ts, inventory.ts,    the demo: a fictional shop's order route, across three files
  payments.ts
  refunds.md                  the same shop's refund process, as a doc
tests/sequence-diagram/       tests for the script, offline
  fixtures/place-order.json   the demo's POST /orders, as an agent should read it
  fixtures/refunds.json       the refund process, from the doc
```

From the repository root:

```sh
uv run --group dev pytest tests/sequence-diagram
```

To see the demo as a board, build it, then send `place-order.diagram.json` as the `data` of a
Whimsical MCP `add_board_content` call, with `type: "sequence_diagram"`, on a new board:

```sh
python3 skills/sequence-diagram/scripts/seqdiagram.py check tests/sequence-diagram/fixtures/place-order.json
python3 skills/sequence-diagram/scripts/seqdiagram.py build tests/sequence-diagram/fixtures/place-order.json --out place-order.diagram.json
```

To try the whole skill the way a user would, in a fresh folder with only the skill's MCP servers
connected, copy the demo in and ask for its sequence diagram:

```sh
uv run dev/try.py sequence-diagram --agent claude docs/examples/sequence-diagram/orders.ts \
  docs/examples/sequence-diagram/inventory.ts docs/examples/sequence-diagram/payments.ts \
  --prompt "Draw a sequence diagram of what happens on POST /orders"
```

Whimsical draws a long activation bar over the tags of the blocks along its lifeline, so `build`
only puts a bar on a call with a reply and no `calls`. If that's fixed, bars can go back on
every call with a reply.

The script must keep running on Python 3.9. [CONTRIBUTING.md](../../CONTRIBUTING.md) covers the
rest.
