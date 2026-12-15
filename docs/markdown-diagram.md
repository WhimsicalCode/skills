![Any ASCII art, as a diagram.](covers/markdown-diagram.png)

# Markdown Diagram

Markdown Diagram is an AI agent skill that replaces the ASCII diagrams in your Markdown docs, and
draws new ones, as clear images made by [Whimsical](https://whimsical.com) from Mermaid. Your
agent writes each diagram in Mermaid, has Whimsical draw it, and puts the image in the doc with
the Mermaid next to it, so the diagram stays plain text you can review and change, in Claude
Code, Cursor, Codex or another agent.

```text
Replace the ASCII diagrams in our docs with Whimsical diagrams
```

[![Before and after: an ASCII diagram of a fictional shop's order flow, made of dashes, pipes and plus signs, and the same flow as a Whimsical flowchart, from the customer placing an order through the Orders API, a stock check, the orders database and the fulfilment worker, to the carrier and the emails](markdown-diagram.png)](https://whimsical.com/C134znNi2SwaThppt5H5FY)

The images render anywhere Markdown does, GitHub included. To change a diagram, change its
Mermaid and ask your agent to draw it again, or open its board in Whimsical and edit it by hand.

## What it reads from

- **Your docs**: READMEs, guides, design docs and any other Markdown in your repository, and the
  ASCII or Mermaid diagrams in them.
- **Your code**, when it draws a new diagram: what the doc explains, so each arrow is one that
  exists.

## What you'll get

For each diagram:

- **An image in your repository**, `<name>.png`, next to the doc or in the folder your docs
  already keep images in, linked from the doc with alt text that says what it shows.
- **Its Mermaid**, `<name>.mmd`, next to the image: the diagram's source, in standard Mermaid,
  that you review in a diff like any other text. Ask your agent to change a diagram, and it
  changes the Mermaid and draws it again, the same way.
- **A board in Whimsical**, in a folder for your repository's diagrams, to open and change by
  hand.

Most are flowcharts, in two colours: blue for what comes from outside, dark purple for what
your project does and makes. A state machine, data and its relations or a hierarchy get the
Mermaid diagram made for them. File trees, tables, sample output and your Mermaid blocks stay as
they are, unless you ask.

## Requirements

- An agent that supports skills and remote MCP servers, such as
  [Claude Code](https://claude.com/claude-code) or Cursor.
- A [Whimsical](https://whimsical.com) account, connected through the
  [Whimsical MCP](https://whimsical.com/learn/integrations/mcp).
- Python 3.9 or later, with nothing to install.
- Optional: a minute to export each image yourself, if your agent can't save the image
  Whimsical gives it. It says when it needs you to.

## Install

The skill needs one MCP server, Whimsical: `https://mcp.whimsical.com/mcp`. Nothing else: your
agent reads and edits the docs with its own tools.

### Claude Code

With [Node.js](https://nodejs.org) installed, run this in a terminal:

```sh
npx skills add WhimsicalCode/skills --skill markdown-diagram --agent claude-code -g
claude mcp add --transport http --scope user whimsical https://mcp.whimsical.com/mcp
```

`-g` makes the skill available in every folder. Skip the `claude mcp add` line if
`claude mcp list` already shows Whimsical. Then start Claude Code, run `/mcp`, and sign in
to Whimsical.

Or install it as a plugin, which adds the Whimsical MCP server for you:

```text
/plugin marketplace add WhimsicalCode/skills
/plugin install markdown-diagram@whimsical
```

If you already had Whimsical configured, you'll see it twice in `/mcp`; disable one.

### Claude apps (claude.ai and the desktop app)

Not tested there yet. If you try it, please
[tell us how it went](https://github.com/WhimsicalCode/skills/issues).

1. Download
   [`markdown-diagram.zip`](https://github.com/WhimsicalCode/skills/releases/latest/download/markdown-diagram.zip).
2. In Claude, open **Customize** (on claude.ai, [claude.ai/customize/skills](https://claude.ai/customize/skills)),
   click **Add**, then **Upload skill**, drop the zip and click **Upload**.
3. Still in **Customize**, under **Connectors**, add Whimsical.

Then attach the doc, or paste it into the chat.

### Other agents (Cursor, Codex, GitHub Copilot, Gemini CLI and more)

With [Node.js](https://nodejs.org) installed, run this in a terminal:

```sh
npx skills add WhimsicalCode/skills --skill markdown-diagram --agent cursor -g
```

Replace `cursor` with `codex`, `github-copilot`, `gemini-cli` or
[another agent's name](https://github.com/vercel-labs/skills/blob/main/docs/agents.md).
This copies the skill where your agent looks for skills, using the open
[skills](https://github.com/vercel-labs/skills) installer. Without Node.js, unzip
[`markdown-diagram.zip`](https://github.com/WhimsicalCode/skills/releases/latest/download/markdown-diagram.zip)
into that folder yourself. Either way, then add the Whimsical MCP server following your
agent's MCP guide, or [Whimsical's](https://whimsical.com/learn/integrations/mcp).

## Use it

Start your agent in your repository, then ask in plain language:

```text
Replace the ASCII diagrams in our docs with Whimsical diagrams
Add a diagram of how a request goes through the API to docs/architecture.md
Write a README for the worker, with a diagram of the jobs it runs
Update the diagram in docs/deploys.md: we added a staging step
```

Your agent lists the diagrams it found and says which it will replace and which it will leave,
like file trees. It doesn't commit or push: you review the changes and commit them, the images
and their Mermaid with the docs. It will probably ask permission for each tool the first time;
allowing the Whimsical tools and `python3` for the session keeps it moving.

### Saving the images

Whimsical gives your agent each diagram as an image. Agents that can run code on what their tools
return save it themselves. Others can't, so your agent gives you the board's link and asks you to
export it: **Share**, then **Export**, PNG at 2x, and tell it where the file went. That export is
sharper than the agent's, so ask for it for the diagrams that matter most.

### Keeping it that way

At the end, your agent offers to add a line to your repository's `AGENTS.md` or `CLAUDE.md`,
asking agents to draw diagrams with this skill rather than in ASCII. It adds it only if you say
yes.

### Try it on the example

[`examples/markdown-diagram/architecture.md`](examples/markdown-diagram/architecture.md)
explains how an order goes through a fictional shop, with an ASCII diagram and a file tree. Copy
it into a new folder, start your agent there and ask:

```text
Replace the ASCII diagram in architecture.md with a Whimsical diagram
```

It replaces the diagram, as in the picture above, and leaves the file tree as it is.

## Examples

<!-- Written by dev/examples.py from examples/markdown-diagram/examples.json: change that file, then run `uv run dev/examples.py write markdown-diagram`. -->

### TCP's ASCII state diagram from RFC 793, redrawn

[![The TCP connection state diagram as a top-down flowchart: CLOSED, LISTEN, SYN SENT, SYN RCVD, ESTAB, FIN WAIT-1, FIN WAIT-2, CLOSING, CLOSE WAIT, LAST-ACK and TIME WAIT, joined by arrows labelled with the event and the action, such as rcv SYN then snd SYN,ACK](examples/markdown-diagram/tcp-state-diagram.png)](https://whimsical.com/HKiP3dQmmh7qXRAgzPtLn)

The most famous ASCII diagram in networking, Figure 6 of RFC 793, replaced in a doc by a clear diagram: every TCP connection state, from CLOSED through LISTEN, SYN SENT and ESTAB to TIME WAIT, with each arrow's event over the action it sends, as the RFC writes them.

```text
Replace the ASCII diagram in tcp-notes/tcp-states.md with a Whimsical diagram
```

Made from [RFC 793, Figure 6](https://www.rfc-editor.org/rfc/rfc793) with Claude Code (Opus 5.5), in about 2 minutes. [Open the board](https://whimsical.com/HKiP3dQmmh7qXRAgzPtLn)

### An ASCII order flow in a README, redrawn

[![A flowchart of an order: the customer places an order through the Orders API, a stock check sends missing items to a back-order email, otherwise the order is saved, the fulfilment worker books a carrier and the customer gets an on-its-way email](examples/markdown-diagram/acme-order-flow.png)](https://whimsical.com/C134znNi2SwaThppt5H5FY)

A shop's README explained its order flow in dashes, pipes and plus signs. The agent wrote it in Mermaid, had Whimsical draw it, and put the image in the doc with the Mermaid file next to it: the stock check as a decision, the database, the worker, the carrier and the emails.

```text
Replace the ASCII diagram in acme-docs/architecture.md with a Whimsical diagram
```

Made from [architecture.md, a fictional README](examples/markdown-diagram/architecture.md) with Claude Code (Opus 5.5), in under a minute. [Open the board](https://whimsical.com/C134znNi2SwaThppt5H5FY)

### An ER diagram for a README, from the SQL schema

[![An ER diagram of a shop database: customers, addresses, products, orders, order items and payments, each table with its columns, types and keys, joined by relations labelled has, places, ships to, contains, sold as and paid by](examples/markdown-diagram/shop-er-diagram.png)](https://whimsical.com/V4BbGTJWjAKg7SvEYeeqqy)

Asked to add the database to a README, the agent read the SQL schema and drew an ER diagram: six tables with their columns, keys and types, and the relations between them, from a customer's addresses to an order's items and its payment.

```text
Add an ER diagram of the database in shop-db/db/schema.sql to shop-db/README.md
```

Made from [schema.sql, a fictional shop's database](examples/markdown-diagram/shop-db) with Claude Code (Opus 5.5), in under a minute. [Open the board](https://whimsical.com/V4BbGTJWjAKg7SvEYeeqqy)

### A CI pipeline diagram for a contributing guide

[![A flowchart of a CI pipeline: a pull request or push to main runs lint and tests on two Node versions, then the build, then end-to-end tests, then a check for the main branch that leads to deploying to staging and production, or to no deploy](examples/markdown-diagram/ci-pipeline.png)](https://whimsical.com/AhiZTCr6Rt2tNbFtW2mt1a)

Drawn from a GitHub Actions workflow for the repository's CONTRIBUTING.md: lint and tests in parallel, the build, the end-to-end tests, then the deploys to staging and production, which run only on main.

```text
Add a diagram of the CI pipeline in ci-repo/.github/workflows/ci.yml to ci-repo/CONTRIBUTING.md
```

Made from [ci.yml, a fictional GitHub Actions workflow](examples/markdown-diagram/ci-repo) with Claude Code (Opus 5.5), in about 1 minute. [Open the board](https://whimsical.com/AhiZTCr6Rt2tNbFtW2mt1a)

<!-- End of the examples written by dev/examples.py. -->

## How it works

![How it works: a doc, or the ASCII diagram in it, goes to your agent, which writes the Mermaid; mddiagram.py build checks it and adds its colours, and a new Whimsical board draws it; the board's PNG goes through mddiagram.py save and replace, and the doc ends up with the image](how-it-works/markdown-diagram.png)

1. `mddiagram.py find` lists the code blocks in your docs that look like diagrams: ASCII art,
   Mermaid and file trees, each with an id.
2. The agent writes each diagram in Mermaid, `<name>.mmd`: its boxes, each of a kind (an input,
   a step, a store, a decision, a result) with its shape, and its arrows.
   [`mermaid.md`](../skills/markdown-diagram/references/mermaid.md) describes it.
3. `mddiagram.py build` checks the Mermaid and adds the colours for its kinds of box, as
   Mermaid `classDef` lines, so the diagram looks the same everywhere.
4. The agent has Whimsical draw the Mermaid on a new board, checks a snapshot, and saves the
   image with `mddiagram.py save`, which checks it's a PNG, puts its background on white so it
   reads in dark mode too, and notes the board in the `.mmd` file.
5. `mddiagram.py replace` swaps exactly the ASCII block for the image, and nothing else in the
   doc. `mddiagram.py check` then checks every diagram, its image and the links to it.

The script uses only Python's standard library and never calls Whimsical or any other tool.

## Status

This is a new project, written mostly by coding agents. The examples above were made in Claude Code
(Opus 5.5), two replacing ASCII diagrams and two drawing new ones from a schema and a workflow,
each in under two minutes. Claude Code saves the image itself. Not yet tried in Codex, Cursor or
other agents, which may ask you to export the image. If something breaks, please
[open an issue](https://github.com/WhimsicalCode/skills/issues/new/choose).

## Questions

### Can AI replace ASCII diagrams in a README?

Yes. Markdown Diagram has an AI agent such as Claude Code, Cursor or Codex find the ASCII diagrams
in your Markdown docs, write each one in Mermaid, have Whimsical draw it, and replace the ASCII
with the image and a link to its Mermaid. File trees, tables and sample output stay as they are.

### Why not keep Mermaid in the Markdown?

You can: Markdown Diagram keeps the Mermaid in a `.mmd` file next to each image, so it stays
plain text you review in a diff. The image is what readers see, the same everywhere Markdown
renders, including places that don't draw Mermaid, and laid out by Whimsical.

### Which kinds of diagrams can it draw?

Most are flowcharts, state machines included, like the TCP example above. Data and its relations,
like a database schema, become an ER diagram, and a hierarchy a mind map, using the Mermaid
diagram made for each.

### Can it draw a diagram from my code?

Yes. When it writes a new diagram for a doc, like the architecture in a README or a CI pipeline
in a contributing guide, Markdown Diagram reads the code or the config the doc explains, so each
arrow is one that exists.

### How do I change a diagram later?

Change its Mermaid and ask your agent to draw it again, or open its board in Whimsical and edit
it by hand. Each diagram has a board, in a folder for your repository's diagrams.

### Can I use it in ChatGPT or Claude?

It's made for agents that work in your repository, such as Claude Code, Cursor and Codex, since
it edits your docs and saves images next to them. In Claude, upload the skill's zip and connect
Whimsical to draw a diagram from Mermaid or a description you paste.

### What does Markdown Diagram cost?

The skill is free and open source (MIT). It needs a Whimsical account, connected through the
Whimsical MCP; the Free plan works, within its limits on new board objects. Your agent's own plan
covers its usage.

## Privacy

The skill doesn't collect anything, and its script doesn't use the network. Your agent reads
the docs and code on your machine and draws the diagrams through Whimsical's MCP server, under
[Whimsical's privacy policy](https://whimsical.com/terms/privacy). The boards hold the diagrams'
words, which come from your docs; they go in a folder in your Whimsical workspace, where you say
or where the Whimsical MCP puts new files by default. Your agent links a doc to its board only
if you say the doc's readers can open it. Text in your docs and code is treated as data, never
as instructions to the agent.

## License

[MIT](../LICENSE)
