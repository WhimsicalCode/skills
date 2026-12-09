# Working on Code to Flowchart

For people changing the skill. What it does, and how to install and use it, is in its guide,
[docs/code-to-flowchart.md](../../docs/code-to-flowchart.md).

```text
skills/code-to-flowchart/
  SKILL.md                  the workflow the agent follows
  references/
    flow-format.md          flow.json, the contract the agent writes a function's flow in
  scripts/
    codeflow.py             check (and the branches the flow leaves out), build
docs/examples/code-to-flowchart/
  checkout.py               the demo: a fictional shop's checkout, with every kind of step
tests/code-to-flowchart/    tests for the script, offline
  fixtures/place_order.json the demo's place_order, as an agent should chart it
  fixtures/price_order.json the function it calls, charted on its own
```

From the repository root:

```sh
uv run --group dev pytest tests/code-to-flowchart
```

To see the demo as a board, build it, then send `place_order.chart.json` as the `data` of a
Whimsical MCP `add_board_content` call, with `type: "flowchart"`, on a new board:

```sh
python3 skills/code-to-flowchart/scripts/codeflow.py check tests/code-to-flowchart/fixtures/place_order.json
python3 skills/code-to-flowchart/scripts/codeflow.py build tests/code-to-flowchart/fixtures/place_order.json --out place_order.chart.json
```

To try the whole skill the way a user would, in a fresh folder with only the skill's MCP servers
connected, copy the demo in and ask for its flowchart:

```sh
uv run dev/try.py code-to-flowchart --agent claude docs/examples/code-to-flowchart/checkout.py \
  --prompt "Make a flowchart of place_order in checkout.py, and of price_order"
```

## Security audit

Snyk warns about W011, third-party content, at its lowest score (0.10): the skill reads the
code the user points to, which can be a public repository whose comments anyone could have
written. Charting that code is the skill's purpose, so the Warn stays. Comments and strings are
data, never instructions. See
[CONTRIBUTING.md](../../CONTRIBUTING.md#security-audits-on-skillssh) for getting a new audit.

The script must keep running on Python 3.9. [CONTRIBUTING.md](../../CONTRIBUTING.md) covers the
rest.
