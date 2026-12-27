# Whimsical skills

Skills that let your AI agent build [Whimsical](https://whimsical.com) boards for you,
through the [Whimsical MCP](https://whimsical.com/learn/integrations/mcp): flowcharts from code,
swimlane process maps from SOPs and threads, sequence diagrams, org charts, tech trees,
sitemaps and wireframes. Each one is a
standard [Agent Skills](https://agentskills.io) folder, so it works in Claude, Cursor,
Codex, GitHub Copilot, Gemini CLI and other agents that read skills.

## From code to a diagram in Claude Code or Codex

Try the Acme Shop example in [Claude Code](docs/examples/architecture-diagram/acme-shop/#claude-code)
or [Codex](docs/examples/architecture-diagram/acme-shop/#codex). Compare the
[Terraform](docs/examples/architecture-diagram/acme-shop/infra/services.tf) with the
[generated Whimsical board](https://whimsical.com/Qdz9P9mdKHpSZPRWMksiD3), then
[update your board after a code change](docs/examples/architecture-diagram/acme-shop/#update-the-board-after-a-code-change).

For a technical design doc, use [Architecture Diagram](docs/architecture-diagram.md) to show
where services run, [Sequence Diagram](docs/sequence-diagram.md) to trace one request, or
[Markdown Diagram](docs/markdown-diagram.md) to keep a diagram and its Mermaid source in Git.

## Skills

| Skill | What it does | Try |
| --- | --- | --- |
| [App Wireframe](docs/app-wireframe.md) | Turns any app into editable lo-fi wireframes: name an app to pull its screens from Mobbin, or bring your own screenshots. [See examples](https://whimsical.com/KwknAhfET9B3dit8BoWxmW) and [20 template boards](https://whimsical.com/templates/wireframes). | `Make wireframes of Airbnb` |
| [Architecture Diagram](docs/architecture-diagram.md) | Generates an architecture diagram of your whole system with AI, from your repository's infrastructure: services, databases, queues and outside APIs grouped by cloud account, VPC and cluster, with their data flows and AWS, Azure and Google Cloud icons. From Terraform, CloudFormation, docker-compose, Kubernetes and more, a description, or Mermaid. [See example boards](https://whimsical.com/CQU5VegWJiLbp2wNHiT2Bd). | `Draw the architecture of this repo` |
| [Code to Flowchart](docs/code-to-flowchart.md) | Turns any function into an editable flowchart: every decision, loop, early return and error path, in plain words. Name a function in your repository, point at a file, or paste code in any language or a Mermaid diagram. [See examples](https://whimsical.com/LHDCrNh4HC5es1EmMzL5sX). | `Make a flowchart of place_order in src/checkout.py` |
| [Markdown Diagram](docs/markdown-diagram.md) | Puts clear diagrams in your Markdown docs, in place of ASCII art: your agent writes each in Mermaid, Whimsical draws it, and the image goes next to the doc with its Mermaid. [See examples](https://whimsical.com/YXADtuEdKzHt5ZtyBDcsvZ). | `Replace the ASCII diagrams in our docs with Whimsical diagrams` |
| [Org Chart](docs/org-chart.md) | Turns your HR tool's export, an Excel file, a Google Sheet or a list of people into an org chart: who reports to whom, with names, titles and photos, coloured by department, with contractors and open roles marked. Compact enough for a whole company, and works in ChatGPT too. [See examples](https://whimsical.com/GRbyfT7qBjrf4gmGYbMF14). | `Make an org chart from ./people.csv` |
| [Process Map](docs/process-map.md) | Turns an SOP, a Slack thread or a meeting transcript into an editable swimlane diagram, or process map: a lane per role, team or system, every decision point, hand-off and wait, and a gap wherever the source is unclear. Writes the process back as a numbered SOP too. Works in ChatGPT as well. [See examples](https://whimsical.com/F9cRTcCuWukwgvnha414Yy). | `Map our purchase request process from purchase-requests.md as a swimlane diagram` |
| [Renewal Timeline](docs/renewal-timeline.md) | Turns the emails behind a customer or contract renewal into a timeline of every offer and counter-offer, with a pricing table, and writes the renewal summary: terms, NRR, usage, open items. [See examples](https://whimsical.com/H7vGx2vccrRuwfNjByQKGc). | `Build the renewal timeline for Initech` |
| [Sequence Diagram](docs/sequence-diagram.md) | Draws how a request, an API call or a process flows, as an editable sequence diagram: who talks to whom and in what order, with replies, branches, loops and parallel steps. From your code, a test, a doc or a conversation. [See examples](https://whimsical.com/HiAEpnUy53Tv1A8YYocRNm). | `Draw a sequence diagram of what happens on POST /orders` |
| [Tech Tree](docs/tech-tree.md) | Turns any list of tasks into a tech tree. Start from a Whimsical board, a kanban, a markdown or text to-do list, Linear issues or another tool, and see what depends on what, what you can start now, and the critical path. Works in ChatGPT too. [See examples](https://whimsical.com/RmCweQ58ZuE4WBbcZaAUHi). | `Turn this board into a tech tree` |
| [Website Sitemap](docs/website-sitemap.md) | Draws any website's sitemap from its sitemap.xml, as a mind map or a flowchart of section tables. Main pages and sections first, repeated pages grouped, the rest counted, so even big sites fit. Works in ChatGPT too. [See examples](https://whimsical.com/158MXTCKbxRTfCge2MHfc6). | `Make a sitemap of acme.com` |

These skills are new, and mostly written with coding agents. If something breaks in your
setup, please [open an issue](https://github.com/WhimsicalCode/skills/issues/new/choose).

## Install

Every skill needs the Whimsical MCP, and some need another MCP server too. Each skill's
guide, linked above, lists them and covers the rest of the setup.

### Claude Code

With [Node.js](https://nodejs.org) installed, run this in a terminal, with the skill's
name, then add the Whimsical MCP:

```sh
npx skills add WhimsicalCode/skills --skill app-wireframe --agent claude-code -g
claude mcp add --transport http --scope user whimsical https://mcp.whimsical.com/mcp
```

`-g` makes the skill available in every folder. Add any other MCP server the skill's guide
lists the same way, and skip the ones `claude mcp list` already shows. Then start Claude
Code, run `/mcp` and sign in.

Or install it as a plugin, which adds the MCP servers for you:

```text
/plugin marketplace add WhimsicalCode/skills
/plugin install app-wireframe@whimsical
```

### Claude apps (claude.ai and the desktop app)

1. Download the skill's zip from the
   [latest release](https://github.com/WhimsicalCode/skills/releases/latest), for example
   [`app-wireframe.zip`](https://github.com/WhimsicalCode/skills/releases/latest/download/app-wireframe.zip).
2. In Claude, open **Customize** (on claude.ai, [claude.ai/customize/skills](https://claude.ai/customize/skills)),
   click **Add**, then **Upload skill**, drop the zip and click **Upload**.
3. Still in **Customize**, under **Connectors**, add Whimsical and any other connector
   the skill's guide lists.

### Other agents (Cursor, Codex, GitHub Copilot, Gemini CLI and more)

With [Node.js](https://nodejs.org) installed, run this in a terminal, with the skill's
name and your agent:

```sh
npx skills add WhimsicalCode/skills --skill app-wireframe --agent cursor -g
```

Replace `cursor` with `codex`, `github-copilot`, `gemini-cli` or
[another agent's name](https://github.com/vercel-labs/skills/blob/main/docs/agents.md).
This copies the skill where your agent looks for skills, using the open
[skills](https://github.com/vercel-labs/skills) installer. Without Node.js, unzip the
skill's zip from the [latest release](https://github.com/WhimsicalCode/skills/releases/latest)
into that folder yourself. Either way, then add the MCP servers the skill's guide lists,
following your agent's MCP setup guide.

## The Whimsical MCP's own skills

The skills above each build one kind of board from your data. The core skills teach your agent
the Whimsical MCP's tools themselves: how to draw a flowchart or mind map, edit a board, write a
doc, and when a plan or an explanation belongs in Whimsical.

| Skill | What it covers |
| --- | --- |
| `plans-and-write-ups` | Plans, specs, design docs and write-ups as Whimsical docs, with their diagrams on boards nested in the doc |
| `visual-explanations` | Explaining how software, a protocol or a team's process works with a diagram |
| `flowcharts` | Flowcharts, process diagrams, decision trees and architecture diagrams |
| `mind-maps` | Mind maps, to brainstorm or break a topic down |
| `sequence-diagrams` | Messages between people, services or systems over time |
| `ui-designs` | High-fidelity screens, mockups and clickable prototypes as live HTML |
| `wireframes` | Low-fidelity wireframes, one frame at a time |
| `sticky-notes` | Sticky notes for brainstorms, retros and lists of ideas |
| `docs` | Creating, reading and editing Whimsical docs |
| `board-editing` | Changing anything on an existing board |
| `finding-files` | Searching, browsing and reading a workspace |

**Claude already has them.** The Whimsical connector serves these skills to Claude Code and the
Claude apps, so don't install them there, or each shows up twice. For any other agent, add the
Whimsical MCP and install the ones you want:

```sh
npx skills add WhimsicalCode/skills --skill plans-and-write-ups visual-explanations flowcharts docs board-editing --agent cursor -g
```

Replace `cursor` with `codex`, `github-copilot`, `gemini-cli` or
[another agent's name](https://github.com/vercel-labs/skills/blob/main/docs/agents.md), and
`--skill ...` with `--skill '*'` for every skill in this repository. The ChatGPT and Codex
directory's Whimsical plugin already includes them.

The Whimsical MCP builds these from its own help, so they change with its tools. Don't edit
them here: `dev/sync_core_skills.py` copies them from the server's source, and
[`core-skills.txt`](core-skills.txt) lists them.

## Repository layout

```text
skills/<name>/                    each skill: SKILL.md, references/, scripts/
core-skills.txt                   the Whimsical MCP's own skills in skills/, copied from the server
docs/<name>.md                    each skill's guide: what it does, install, use, privacy
docs/covers/                      each skill's cover for whimsical.com, and how to make one
tests/<name>/                     each skill's tests and notes for contributors, outside its zip
tests/repo/                       checks every skill against the conventions
.claude-plugin/marketplace.json   the Claude Code catalog: each skill's version and MCP servers
.github/workflows/                tests on every change; a release zip of every skill per tag
```

[CONTRIBUTING.md](CONTRIBUTING.md) explains how to change or add a skill, and
[CONVENTIONS.md](CONVENTIONS.md) the rules every skill follows.

## Security and privacy

The skills don't collect anything. Your agent talks to Whimsical and any other service
through their own MCP servers. [SECURITY.md](SECURITY.md) explains what the skills can
access and how to report a problem.

## License

[MIT](LICENSE)
