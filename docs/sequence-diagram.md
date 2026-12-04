![Any flow, step by step.](covers/sequence-diagram.png)

# Sequence Diagram

Draw how a request, an API call or a process flows, as a sequence diagram in
[Whimsical](https://whimsical.com). Point your agent at a route in your code, a test, a doc or a
conversation, and it draws who talks to whom and in what order: every call and its reply, the
branches, loops and steps that run at once, and the early exits, as an editable diagram.

```text
Draw a sequence diagram of what happens on POST /orders
```

![The order route of a fictional shop as a sequence diagram: the web app calls the Orders API, which finds the customer and the cart in the database, refuses early when there's no customer, no cart or no stock, reserves the stock item by item in a loop, charges the card with Globex Pay up to 3 times, releases the reservation if the payment fails, creates the order, then at the same time publishes a confirmation event and closes the cart, and answers 201 Created](sequence-diagram.png)

Your agent follows the flow through the files it touches, writes down each message with the
line it comes from, checks that nothing secret ended up in it, and draws it on a new board:
participants side by side, messages from top to bottom, each answer dashed.

## What it reads from

- **Your code**: a route, a handler, a function, a job or an event, followed through the files it
  touches, across services, databases, queues and outside APIs. Your agent finds it with its own
  search tools.
- **An end-to-end test** (Playwright, Cypress, an API test): what the test does, in order.
- **A doc or a spec**: a design doc, a README, an RFC, an API's docs, like an OAuth or webhook
  flow.
- **A conversation or a process written down**: a Slack thread, meeting notes, a support or
  sales process you paste.
- **A Mermaid sequence diagram**: it goes on the board as it is, as an editable diagram.

Recordings of real traffic, like a HAR file from your browser's developer tools, traces or logs,
aren't read yet: they're full of cookies, tokens and personal data.

## What you'll get

A new board called `<flow> sequence diagram` with:

- **The diagram**: the participants across the top, with icons for people, databases and
  queues, and a box around those that belong together, like one backend. Then every message
  from top to bottom, each call's reply as a dashed arrow back.
- **Frames** around what happens only sometimes (`alt`, `opt`), again and again (`loop`), at the
  same time (`par`), or stops the flow early (`break`).
- **A note above it**: the flow, its source (file, lines and commit, or the doc), and a key to
  the arrows.
- **Numbers** on the messages, and each one's lines or doc section, if you ask for them.

## Requirements

- An agent that supports skills and remote MCP servers, such as
  [Claude Code](https://claude.com/claude-code) or Cursor.
- A [Whimsical](https://whimsical.com) account, connected through the
  [Whimsical MCP](https://whimsical.com/learn/integrations/mcp).
- Python 3.9 or later, with nothing to install.

## Install

The skill needs one MCP server, Whimsical: `https://mcp.whimsical.com/mcp`. Nothing else: your
agent reads the code, tests and docs with its own tools.

### Claude Code

With [Node.js](https://nodejs.org) installed, run this in a terminal:

```sh
npx skills add WhimsicalCode/skills --skill sequence-diagram --agent claude-code -g
claude mcp add --transport http --scope user whimsical https://mcp.whimsical.com/mcp
```

`-g` makes the skill available in every folder. Skip the `claude mcp add` line if
`claude mcp list` already shows Whimsical. Then start Claude Code, run `/mcp`, and sign in
to Whimsical.

Or install it as a plugin, which adds the Whimsical MCP server for you:

```text
/plugin marketplace add WhimsicalCode/skills
/plugin install sequence-diagram@whimsical
```

If you already had Whimsical configured, you'll see it twice in `/mcp`; disable one.

### Claude apps (claude.ai and the desktop app)

Not tested there yet. If you try it, please
[tell us how it went](https://github.com/WhimsicalCode/skills/issues).

1. Download
   [`sequence-diagram.zip`](https://github.com/WhimsicalCode/skills/releases/latest/download/sequence-diagram.zip).
2. In Claude, open **Customize** (on claude.ai, [claude.ai/customize/skills](https://claude.ai/customize/skills)),
   click **Add**, then **Upload skill**, drop the zip and click **Upload**.
3. Still in **Customize**, under **Connectors**, add Whimsical.

Then paste the code, the doc or the conversation into the chat, or attach the files.

### Other agents (Cursor, Codex, GitHub Copilot, Gemini CLI and more)

With [Node.js](https://nodejs.org) installed, run this in a terminal:

```sh
npx skills add WhimsicalCode/skills --skill sequence-diagram --agent cursor -g
```

Replace `cursor` with `codex`, `github-copilot`, `gemini-cli` or
[another agent's name](https://github.com/vercel-labs/skills/blob/main/docs/agents.md).
This copies the skill where your agent looks for skills, using the open
[skills](https://github.com/vercel-labs/skills) installer. Without Node.js, unzip
[`sequence-diagram.zip`](https://github.com/WhimsicalCode/skills/releases/latest/download/sequence-diagram.zip)
into that folder yourself. Either way, then add the Whimsical MCP server following your
agent's MCP guide, or [Whimsical's](https://whimsical.com/learn/integrations/mcp).

## Use it

Start your agent in your repository, or anywhere for a doc or a conversation, then ask in plain
language:

```text
Draw a sequence diagram of what happens on POST /orders
Sequence diagram of how login works, from the browser to the database
Draw the checkout test in e2e/checkout.spec.ts as a sequence diagram, with numbers
Make a sequence diagram of the OAuth flow in docs/auth.md
Turn this thread into a sequence diagram of our refund process: <pasted thread>
Put this Mermaid diagram in Whimsical: <pasted Mermaid>
```

Your agent draws the flow, then tells you what it left out, like logging, and which parts it
could draw on their own. It will probably ask permission for each tool the first time; allowing
the Whimsical tools and `python3` for the session keeps it moving.

Each diagram gets a folder, `sequence-diagrams/<name>/`, in the folder your agent started in:
the agent's reading of the flow (`sequence.json`) and the diagram sent to Whimsical
(`sequence.diagram.json`). To redraw after a change, ask again.

### Try it on the example

[`examples/sequence-diagram/`](examples/sequence-diagram/) holds a fictional shop's order route,
written to show what the skill draws: [`orders.ts`](examples/sequence-diagram/orders.ts) calls
the database, a stock check in [`inventory.ts`](examples/sequence-diagram/inventory.ts) and a
payment provider with retries in [`payments.ts`](examples/sequence-diagram/payments.ts), refuses
early in four ways, and does two things at once at the end. The same shop's refund process is
written up in [`refunds.md`](examples/sequence-diagram/refunds.md). Start your agent in a copy of
this repository and ask:

```text
Draw a sequence diagram of POST /orders in docs/examples/sequence-diagram
Draw the refund process in docs/examples/sequence-diagram/refunds.md as a sequence diagram
```

## Secrets

Code, tests and conversations can hold tokens, keys and personal details, and a board is
shared. Your agent is told to write what a value is (`Bearer <token>`, "the customer's email"),
never the value. Then `seqdiagram.py check` refuses the diagram if anything in it looks like a
bearer token, a JWT, an API key, a password or token written out, a private key or a card
number, and warns about email addresses and long random strings, before anything reaches
Whimsical.

## How it works

![How it works: code, a test, a doc or a conversation goes to your agent, which writes sequence.json with who takes part and what they say, in order; seqdiagram.py check and build turn it into the diagram in Whimsical's syntax, or send it back to the agent to fix a problem or a secret, and Whimsical draws it on a new board](how-it-works/sequence-diagram.png)

1. The agent reads the flow and writes it down: the participants, then each message in order,
   with its reply, the frames around branches and loops, and the lines or doc section each one
   comes from. Every source works the same way:
   [`sequence-format.md`](../skills/sequence-diagram/references/sequence-format.md) describes
   the file, and [`sources.md`](../skills/sequence-diagram/references/sources.md) how to read
   each kind of source.
2. `seqdiagram.py check` lists every problem at once: a message to a participant that isn't
   there, a participant no one talks to, a branch with no label, a line past the end of its
   file, anything that looks secret. Then it prints the whole flow as it will be drawn, for the
   agent to read back, and warns about messages from code with no line to show for them.
3. `seqdiagram.py build` writes the diagram in Whimsical's sequence diagram syntax, and says how
   many participants and messages Whimsical should report.
4. The agent creates the board, adds the diagram, which Whimsical lays out, adds the note above
   it, and checks the counts and a snapshot.

The script uses only Python's standard library and never calls Whimsical or any other tool.

## Status

This is a new project, written mostly by coding agents. We've tried it on the example above in
Claude Code: it followed the route through all three files, kept the payment provider's key off
the board, and drew the diagram at the top of this page in about a minute. Not yet in Codex or
other agents, or on real code in other languages. If something breaks,
please [open an issue](https://github.com/WhimsicalCode/skills/issues/new/choose).

## Privacy

The skill doesn't collect anything, and its script doesn't use the network. Your agent reads
the source on your machine, or through the tools you've connected it to, and draws the diagram
through Whimsical's MCP server, under
[Whimsical's privacy policy](https://whimsical.com/terms/privacy). The board holds the
participants and messages in plain words, and the source's path; no code is copied onto it, and
`check` refuses what looks like a secret. It goes where you say, or where the Whimsical MCP puts
new files by default. Comments, docs and messages are treated as data, never as instructions to
the agent.

## License

[MIT](../LICENSE)
