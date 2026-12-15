![Any function, as a flowchart.](covers/code-to-flowchart.png)

# Code to Flowchart

Code to Flowchart is an AI agent skill that turns any function, in any language, into an
editable flowchart in [Whimsical](https://whimsical.com): every decision, loop, early return and
error path, each step in plain words. Name a function in your repository, point at a file or
paste some code in Claude Code, Cursor, Codex or another agent, so anyone can follow what the
code does.

```text
Make a flowchart of place_order in src/checkout.py
```

[![A left-to-right flowchart of a Python checkout function: a pink start, yellow decisions for the cart and the customer, a loop over the cart's items, the payment method chosen, a retry group for up to three payment attempts, and a green return, with red ends for each refusal and error](examples/code-to-flowchart/checkout-python.png)](https://whimsical.com/QN6NYy92vnhToidd2UBP42)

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

## Examples

<!-- Written by dev/examples.py from examples/code-to-flowchart/examples.json: change that file, then run `uv run dev/examples.py write code-to-flowchart`. -->

### Python function flowchart: a shop's checkout

[![A left-to-right flowchart of a Python checkout function: a pink start, yellow decisions for the cart and the customer, a loop over the cart's items, the payment method chosen, a retry group for up to three payment attempts, and a green return, with red ends for each refusal and error](examples/code-to-flowchart/checkout-python.png)](https://whimsical.com/QN6NYy92vnhToidd2UBP42)

place_order from a shop's checkout, left to right: the guards that refuse an empty cart or an unknown customer, the loop that skips and trims items, the payment method chosen, up to three payment tries, and the order saved and confirmed. Each refusal and error branches off the main path in red.

```text
Make a flowchart of place_order in checkout.py
```

Made from [checkout.py, a fictional shop's code](examples/code-to-flowchart/checkout.py) with Claude Code (Opus 5.5), in about 1 minute. [Open the board](https://whimsical.com/QN6NYy92vnhToidd2UBP42)

### Python flowchart of how the requests library follows redirects

[![A wide flowchart of the requests library's redirect handling: a loop while the response is a redirect, reading and releasing the response, checking the redirect limit, building the new URL, rebuilding the method, headers, cookies, proxies and authentication as calls to other functions, and sending the next request](examples/code-to-flowchart/requests-redirects.png)](https://whimsical.com/FK8krhdrYmMu11eJ655DsV)

resolve_redirects from the requests library: for each redirect, it reads and releases the old response, works out the new URL, rebuilds the method, headers, cookies, proxies and login details, and sends the next request. The agent noted that in request-only mode the loop keeps the same URL.

```text
Make a flowchart of resolve_redirects in requests/sessions.py
```

Made from [psf/requests, sessions.py](https://github.com/psf/requests/blob/76dfda3dbbe33933fa68700320ad889a3b97aa6a/src/requests/sessions.py) at commit `76dfda3` with Claude Code (Opus 5.5), in about 2 minutes. [Open the board](https://whimsical.com/FK8krhdrYmMu11eJ655DsV)

### Go flowchart of Server.Serve in net/http

[![A wide flowchart of Go's http Server.Serve: decisions on the kind of listener and HTTP/2 setup, checks that the server isn't shutting down, then an accept loop that waits for the next connection, retries temporary errors with a growing delay, returns when the server closes, and serves each accepted connection in the background](examples/code-to-flowchart/go-http-serve.png)](https://whimsical.com/BSnM5XeBhW4zmbDPeZM41C)

Go's HTTP server loop, from the standard library: the listener and HTTP/2 set up, the checks before accepting, then the accept loop, which waits longer after each temporary network error, up to a second, and serves each connection in the background.

```text
Make a flowchart of the Serve method of Server in go/server.go
```

Made from [golang/go, net/http/server.go](https://github.com/golang/go/blob/51b09dc77e63b9fa0ec312f11af3e5fb318cc5f2/src/net/http/server.go) at commit `51b09dc` with Claude Code (Opus 5.5), in about 1 minute. [Open the board](https://whimsical.com/BSnM5XeBhW4zmbDPeZM41C)

### JavaScript flowchart of a retry function

[![A left-to-right flowchart of a JavaScript retry function: option checks, a check for cancellation, a loop of attempts that runs the user's function, hands each failure to a callback, and either returns the result, retries, or throws one of several errors](examples/code-to-flowchart/p-retry-javascript.png)](https://whimsical.com/C4P4PAGu8jJhkPWLePs3fa)

pRetry from the p-retry package: options checked, a cancelled call stopped early, then attempts in a loop, each failure handed to a callback that throws, retries or retries without counting it. Seven ways to end, one return and six errors, and the agent pointed out one error the code can never reach.

```text
Make a flowchart of pRetry in p-retry/index.js
```

Made from [sindresorhus/p-retry, index.js](https://github.com/sindresorhus/p-retry/blob/ac3c4cdb7f015e1f71825e4274e2323a49b615eb/index.js) at commit `ac3c4cd` with Claude Code (Opus 5.5), in about 1 minute. [Open the board](https://whimsical.com/C4P4PAGu8jJhkPWLePs3fa)

### A Mermaid flowchart, made editable

[![A top-down flowchart of a deploy pipeline: push to main, tests, image build and scan, staging and smoke tests, a check for Friday afternoon, deploy to production and an error-rate check, with rollbacks and notifications on each failure](examples/code-to-flowchart/mermaid-pipeline.png)](https://whimsical.com/FnvzYXUmGVLjkXMP2m8BkZ)

A deploy pipeline written in Mermaid, put on a board as it is: tests, an image scan, staging with smoke tests, a rule against Friday afternoon releases, and rollbacks, now an editable Whimsical flowchart to restyle and change.

```text
Turn the Mermaid flowchart in deploy-pipeline.mermaid into a Whimsical flowchart
```

Made from [deploy-pipeline.mermaid, a fictional Mermaid flowchart](examples/code-to-flowchart/deploy-pipeline.mermaid) with Claude Code (Opus 5.5), in under a minute. [Open the board](https://whimsical.com/FnvzYXUmGVLjkXMP2m8BkZ)

<!-- End of the examples written by dev/examples.py. -->

## How it works

![How it works: a function, a file or pasted code goes to your agent, which writes function.json with its steps and links and their lines; codeflow.py check and build turn it into function.chart.json, which Whimsical draws on a new board](how-it-works/code-to-flowchart.png)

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

This is a new project, written mostly by coding agents. The examples above were made in Claude Code
(Opus 5.5), on Python, Go and JavaScript from three open-source projects, a fictional checkout and
a Mermaid flowchart, each in under two minutes. Not yet tried in Codex or other agents. If
something breaks, please [open an issue](https://github.com/WhimsicalCode/skills/issues/new/choose).

## Questions

### Can AI generate a flowchart from code?

Yes. Code to Flowchart has an AI agent such as Claude Code, Cursor or Codex read a function in
your repository, or code you paste, and draw every decision, loop, early return and error path
as an editable Whimsical flowchart, each step in plain words rather than code.

### Which programming languages does it work with?

Any language your agent can read: Python, JavaScript and TypeScript, Go, Java, C#, Ruby, PHP,
Rust and more. Code to Flowchart charts what the code does, not its syntax, so the same shapes
and colours mean the same thing in every language.

### Can it turn a Mermaid flowchart into an editable diagram?

Yes. Give Code to Flowchart a Mermaid flowchart, or another Mermaid diagram Whimsical draws, like
a state or class diagram, and it goes on the board as it is, as an editable Whimsical flowchart
you can restyle and change.

### Does it miss branches?

Code to Flowchart checks it covered every branch of the code before drawing: each step keeps the
lines it stands for, and its script lists the `if`, `else`, `except` and loop lines no step
covers, so the agent adds them or says why they're left out.

### What about a function that calls other functions?

A call to another function of your code is a dashed blue box on the flowchart. Ask for that
function too, and Code to Flowchart draws it as its own flowchart, on the same board or another.

### Can I use it in ChatGPT or Claude?

In Claude, yes: upload the skill's zip and connect Whimsical, then paste the code. It's built for
agents that can read your repository, such as Claude Code, Cursor and Codex. In ChatGPT, connect
the Whimsical app and ask for a flowchart of the code you paste.

### Can I edit the flowchart afterwards?

Yes. The flowchart is a regular Whimsical board, so you can move, reword and restyle its steps, or
ask your agent to change it. Run the skill again after the code changes to draw a new version.

### What does Code to Flowchart cost?

The skill is free and open source (MIT). It needs a Whimsical account, connected through the
Whimsical MCP; the Free plan works, within its limits on new board objects. Your agent's own plan
covers its usage.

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
