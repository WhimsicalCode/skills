![Any function, as a flowchart.](covers/code-to-flowchart.png)

# Code to Flowchart

Turn code into a flowchart in [Whimsical](https://whimsical.com). Name a function in your
repository, point at a file or paste some code, in any language, and your agent draws every
decision, loop, early return and error path as an editable flowchart, each step in plain words,
so anyone can follow what the code does.

```text
Make a flowchart of place_order in src/checkout.py
```

![The checkout of a fictional shop as a flowchart, left to right: from the pink start, yellow decisions check the cart and the customer, a grey box holds the loop over the cart's items with its dotted orange arrow back, the order is priced and the payment method chosen, a second box holds up to 3 payment attempts, and the main path runs on to the green return, with red arrows off it for each refusal and error](code-to-flowchart.png)

Your agent reads the function, writes down its flow step by step with the lines each step stands
for, checks that it covered every branch of the code, and draws it on a new board: the path the
code takes when all goes well runs straight from left to right, and the ways out of it branch off
it.

## What it reads from

- **Your repository**: a function, method or handler by name, or a file, whose main entry point
  it charts. Your agent finds it with its own search tools.
- **Pasted code**, in any language, or a link to code your agent can read, like a file on
  GitHub.
- **A Mermaid flowchart**, or another Mermaid diagram Whimsical draws, like a state or class
  diagram: it goes on the board as it is, as an editable flowchart.

## What you'll get

A new board called `<function> flowchart` with:

- **The flowchart**, left to right, or top down if you ask for it, with a shape and colour for
  each kind of step:

  | Step | Drawn as |
  | --- | --- |
  | Where the function starts | pink pill |
  | A decision: `if`, `switch`, `match`, a guard | yellow diamond, its answers on the arrows |
  | A loop | orange hexagon, with a dotted arrow back to it |
  | A call to another function of your code | dashed blue box |
  | A read or write outside the function: database, network, files, email | blue parallelogram |
  | Anything else it does | plain box |
  | A return | green pill |
  | A raise or throw, or a return that gives up | red pill, outlined for a return |

- **Groups** around steps that belong together, like a retry loop or a `try` block.
- **A note above it**: the function, its file and lines, the commit, and a key to the colours.
- **Line numbers** on each step, if you ask for them.

Ask for the functions it calls too, and each gets its own flowchart under the first.

## Requirements

- An agent that supports skills and remote MCP servers, such as
  [Claude Code](https://claude.com/claude-code) or Cursor.
- A [Whimsical](https://whimsical.com) account, connected through the
  [Whimsical MCP](https://whimsical.com/learn/integrations/mcp).
- Python 3.9 or later, with nothing to install.

## Install

The skill needs one MCP server, Whimsical: `https://mcp.whimsical.com/mcp`. Nothing else: your
agent reads the code with its own tools.

### Claude Code

With [Node.js](https://nodejs.org) installed, run this in a terminal:

```sh
npx skills add WhimsicalCode/skills --skill code-to-flowchart --agent claude-code -g
claude mcp add --transport http --scope user whimsical https://mcp.whimsical.com/mcp
```

`-g` makes the skill available in every folder. Skip the `claude mcp add` line if
`claude mcp list` already shows Whimsical. Then start Claude Code, run `/mcp`, and sign in
to Whimsical.

Or install it as a plugin, which adds the Whimsical MCP server for you:

```text
/plugin marketplace add WhimsicalCode/skills
/plugin install code-to-flowchart@whimsical
```

If you already had Whimsical configured, you'll see it twice in `/mcp`; disable one.

### Claude apps (claude.ai and the desktop app)

Not tested there yet. If you try it, please
[tell us how it went](https://github.com/WhimsicalCode/skills/issues).

1. Download
   [`code-to-flowchart.zip`](https://github.com/WhimsicalCode/skills/releases/latest/download/code-to-flowchart.zip).
2. In Claude, open **Customize** (on claude.ai, [claude.ai/customize/skills](https://claude.ai/customize/skills)),
   click **Add**, then **Upload skill**, drop the zip and click **Upload**.
3. Still in **Customize**, under **Connectors**, add Whimsical.

Then paste the code into the chat, or attach the file.

### Other agents (Cursor, Codex, GitHub Copilot, Gemini CLI and more)

With [Node.js](https://nodejs.org) installed, run this in a terminal:

```sh
npx skills add WhimsicalCode/skills --skill code-to-flowchart --agent cursor -g
```

Replace `cursor` with `codex`, `github-copilot`, `gemini-cli` or
[another agent's name](https://github.com/vercel-labs/skills/blob/main/docs/agents.md).
This copies the skill where your agent looks for skills, using the open
[skills](https://github.com/vercel-labs/skills) installer. Without Node.js, unzip
[`code-to-flowchart.zip`](https://github.com/WhimsicalCode/skills/releases/latest/download/code-to-flowchart.zip)
into that folder yourself. Either way, then add the Whimsical MCP server following your
agent's MCP guide, or [Whimsical's](https://whimsical.com/learn/integrations/mcp).

## Use it

Start your agent in your repository, then ask in plain language:

```text
Make a flowchart of place_order in src/checkout.py
Flowchart the checkout flow, with the functions it calls
Draw how handleWebhook works, with line numbers, for a code review
Flowchart retry_job top to bottom
Turn this into a flowchart: <pasted code>
Put this Mermaid diagram in Whimsical: <pasted Mermaid>
```

Your agent charts the function, then tells you what it folded together or left out, like
logging, and which called functions it could chart too. It will probably ask permission for
each tool the first time; allowing the Whimsical tools and `python3` for the session keeps it
moving.

Each chart gets a folder, `flowcharts/<name>/`, in the folder your agent started in: the
agent's reading of the function (`<function>.json`) and the flowchart sent to Whimsical
(`<function>.chart.json`). To redraw after a change, ask again.

### Try it on the example

[`examples/code-to-flowchart/checkout.py`](examples/code-to-flowchart/checkout.py) is the
checkout of a fictional shop, written to show what the skill draws: guard clauses that return or
raise early, a loop that skips and trims items, a `match` on the payment method, a retry loop
around a payment provider, a call to a pricing function, and reads and writes to the database.
Start your agent in a copy of this repository and ask:

```text
Make a flowchart of place_order in docs/examples/code-to-flowchart/checkout.py, and of price_order
```

## How it works

```text
 a function, a file,                        <function>.json
 pasted code      ─►  your agent reads it  ─►  (its steps, the links between them,
                                               the lines each one stands for)
                                                              │
                                                              ▼
                                         codeflow.py check, build  ─►  <function>.chart.json
                                                                                  │
                                                                                  ▼
                                                     new Whimsical board, drawn by Whimsical
```

1. The agent reads the function and writes its flow: each step in plain words, with its kind
   and the lines of code it stands for. Code in any language works the same way:
   [`flow-format.md`](../skills/code-to-flowchart/references/flow-format.md) describes the
   file.
2. `codeflow.py check` lists every problem at once: a decision without labelled answers, a step
   nothing leads to, a link to nowhere. Then it reads the code itself and lists the lines that
   start a branch (an `if`, a `case`, a `return`, an `except`) that no step covers, so a branch
   can't go missing without the agent saying why.
3. `codeflow.py build` writes the flowchart: a shape and colour for each kind of step, the main
   path first so it runs straight through, loops' way back dotted, and the ways to an error in
   red. It runs left to right, or top down when you ask.
4. The agent creates the board, adds the flowchart, which Whimsical lays out, adds the note
   above it, and checks a snapshot.

The script uses only Python's standard library and never calls Whimsical or any other tool.

## Status

This is a new project, written mostly by coding agents. We've tried it on the example above in
Claude Code: it charted both functions with every branch, in under two minutes. Not yet in Codex
or other agents, or on real code in other languages. If something breaks, please
[open an issue](https://github.com/WhimsicalCode/skills/issues/new/choose).

## Privacy

The skill doesn't collect anything, and its script doesn't use the network. Your agent reads
the code on your machine, or through the tools you've connected it to, and draws the chart
through Whimsical's MCP server, under
[Whimsical's privacy policy](https://whimsical.com/terms/privacy). The board holds the steps in
plain words, the function's name and arguments, and the file's path; no code is copied onto it.
It goes where you say, or where the Whimsical MCP puts new files by default. Comments and
strings in the code are treated as data, never as instructions to the agent.

## License

[MIT](../LICENSE)
