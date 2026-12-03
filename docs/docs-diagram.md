![Any ASCII art, as a diagram.](covers/docs-diagram.png)

# Docs Diagram

Put real diagrams in your Markdown docs. Your agent draws them in
[Whimsical](https://whimsical.com), exports each one as an image and puts it in the doc, next to
a small spec it can be updated from. It replaces the ASCII diagrams already there, and draws new
ones for the docs it writes with you.

```text
Replace the ASCII diagrams in our docs with Whimsical diagrams
```

![Before and after: an ASCII diagram of a fictional shop's order flow, made of dashes, pipes and plus signs, and the same flow as a Whimsical flowchart, from the customer placing an order through the Orders API, a stock check, the orders database and the fulfilment worker, to the carrier and the emails](docs-diagram.png)

The diagrams render anywhere Markdown does, GitHub included, and anyone on your team can open
the board behind each one and change it.

## What it reads from

- **Your docs**: READMEs, guides, design docs and any other Markdown in your repository, and the
  ASCII or Mermaid diagrams in them.
- **Your code**, when it draws a new diagram: what the doc explains, so each arrow is one that
  exists.

## What you'll get

For each diagram:

- **An image in your repository**, `<name>.png`, next to the doc or in the folder your docs
  already keep images in, linked from the doc with alt text that says what it shows.
- **Its spec**, `<name>.diagram.json`: the boxes, arrows and words of the diagram. Ask your agent
  to change a diagram, and it changes the spec and draws it again, the same way.
- **A board in Whimsical**, in a folder for your repository's diagrams, to open and change by
  hand.

The diagrams are flowcharts, in two colours: blue for what comes from outside, dark purple for
what your project does and makes. Messages back and forth become a sequence diagram, and a
hierarchy a mind map. File trees, tables and sample output stay as text.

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
npx skills add WhimsicalCode/skills --skill docs-diagram --agent claude-code -g
claude mcp add --transport http --scope user whimsical https://mcp.whimsical.com/mcp
```

`-g` makes the skill available in every folder. Skip the `claude mcp add` line if
`claude mcp list` already shows Whimsical. Then start Claude Code, run `/mcp`, and sign in
to Whimsical.

Or install it as a plugin, which adds the Whimsical MCP server for you:

```text
/plugin marketplace add WhimsicalCode/skills
/plugin install docs-diagram@whimsical
```

If you already had Whimsical configured, you'll see it twice in `/mcp`; disable one.

### Claude apps (claude.ai and the desktop app)

Not tested there yet. If you try it, please
[tell us how it went](https://github.com/WhimsicalCode/skills/issues).

1. Download
   [`docs-diagram.zip`](https://github.com/WhimsicalCode/skills/releases/latest/download/docs-diagram.zip).
2. In Claude, open **Customize** (on claude.ai, [claude.ai/customize/skills](https://claude.ai/customize/skills)),
   click **Add**, then **Upload skill**, drop the zip and click **Upload**.
3. Still in **Customize**, under **Connectors**, add Whimsical.

Then attach the doc, or paste it into the chat.

### Other agents (Cursor, Codex, GitHub Copilot, Gemini CLI and more)

With [Node.js](https://nodejs.org) installed, run this in a terminal:

```sh
npx skills add WhimsicalCode/skills --skill docs-diagram --agent cursor -g
```

Replace `cursor` with `codex`, `github-copilot`, `gemini-cli` or
[another agent's name](https://github.com/vercel-labs/skills/blob/main/docs/agents.md).
This copies the skill where your agent looks for skills, using the open
[skills](https://github.com/vercel-labs/skills) installer. Without Node.js, unzip
[`docs-diagram.zip`](https://github.com/WhimsicalCode/skills/releases/latest/download/docs-diagram.zip)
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
and their specs with the docs. It will probably ask permission for each tool the first time;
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

[`examples/docs-diagram/architecture.md`](examples/docs-diagram/architecture.md) explains how an
order goes through a fictional shop, with an ASCII diagram and a file tree. Copy it into a new
folder, start your agent there and ask:

```text
Replace the ASCII diagram in architecture.md with a Whimsical diagram
```

It replaces the diagram, as in the picture above, and leaves the file tree as it is.

## How it works

![How it works: a doc, or the ASCII diagram in it, goes to your agent, which writes name.diagram.json; docsdiagram.py build turns it into what a new Whimsical board draws; the board's PNG goes through docsdiagram.py save and replace, and the doc ends up with the image and its spec](how-it-works/docs-diagram.png)

1. `docsdiagram.py find` lists the code blocks in your docs that look like diagrams: ASCII art,
   Mermaid and file trees, each with an id.
2. The agent writes each diagram's spec: its boxes, each of a kind (an input, a step, a store, a
   decision, a result), and its arrows.
   [`spec-format.md`](../skills/docs-diagram/references/spec-format.md) describes it.
3. `docsdiagram.py build` checks the spec and turns it into a Whimsical flowchart: a shape and
   colour for each kind, left to right, or top down when a row would be too long to read at a
   doc's width.
4. The agent draws it on a new board, checks a snapshot, and saves the image with
   `docsdiagram.py save`, which checks it's a PNG and records the board in the spec.
5. `docsdiagram.py replace` swaps exactly the ASCII block for the image, and nothing else in the
   doc. `docsdiagram.py check` then checks every image, its spec and the links to it.

The script uses only Python's standard library and never calls Whimsical or any other tool.

## Status

This is a new project, written mostly by coding agents. We've tried it on the example above and
for this guide's "How it works" diagram, in an agent that saves the images itself. Not yet in
Claude Code, Codex, Cursor or other agents, or on other repositories. If something breaks, please
[open an issue](https://github.com/WhimsicalCode/skills/issues/new/choose).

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
