![Any to-do list, as a tech tree.](covers/tech-tree.png)

# Tech Tree

Tech Tree is an AI agent skill that turns any list of tasks into a dependency diagram in
[Whimsical](https://whimsical.com), called a tech tree: each task right after what it needs, with
the critical path in orange. Start from a Whimsical board, a kanban, a to-do list, Linear or Jira
issues, in Claude, ChatGPT, Cursor or Codex, and see at a glance what you can start now, what's
waiting and what can happen in parallel.

```text
Turn this board into a tech tree: https://whimsical.com/acme-launch-...
```

[![A tech tree of a carbonara recipe: buying the ingredients and boiling the water to start now in green, then cutting and frying the guanciale, grating the cheese and whisking the egg sauce, cooking the pasta, tossing and plating, with the critical path in orange](examples/tech-tree/carbonara-recipe.png)](https://whimsical.com/45S5exYoTJhQh3Gz5xgvLM)

Your agent reads every task, works out which tasks block which, checks the dependencies it
inferred with you, and draws the tree on a new board, laid out like a metro map: lines of tasks
run left to right, and arrows bend as little as they can and cross as rarely as they can.

## Any list of tasks

All the skill needs is a list of tasks. Your agent reads them, from wherever they are, into one
simple file, and the tree is drawn from that file, so every list works the same way:

- **Tasks**: one card each, with the task's title.
- **Status**: finished is done, started is in progress, the rest is to do. A ticked box (`[x]`)
  is done. A list with no status at all is all to do.
- **Dependencies**: the ones the list states first, like an arrow, a "blocked by" link or a task
  that says "after the lease is signed". Then the agent's judgement, for tasks that plainly can't
  start before another is done. Most to-do lists state none, so there the tree rests on the
  agent's judgement, and it says so.
- **Groups**: similar tasks to do side by side, like the shopping before a recipe.

The agent only adds a dependency of its own when a task can't start without the other, and shows
you those, with why, before drawing. Nothing in the list is changed: the tree goes on a new
board.

## What it reads from

### A file or a list you paste

A markdown to-do list, a checklist, notes from a meeting: paste it, or point the agent to the
file. Nothing else to connect.

### A Whimsical board

The board you're planning on, through the Whimsical MCP the skill already uses.

- **Tasks** are the board's cards. Sticky notes, text and shapes aren't tasks; if the board has
  only those, the agent asks before using them.
- **Status** comes from the cards' columns: Done, Shipped or Live is done; In progress, Review or
  QA is in progress; anything else is to do. A done tag or a fully ticked checklist counts too.
- **Dependencies** come from arrows already on the board, from what the cards say ("after the
  API is live", "blocked by legal"), and from the agent's judgement.
- **Groups** come from rectangles already drawn around cards, and from the agent's judgement.

### Linear

The issues of a project, a cycle, a team or a label, or the issues you list or link, through
the [Linear MCP](https://linear.app/docs/mcp). The skill has a guide for reading it:

- **Status** comes from each issue's workflow state. Canceled and duplicate issues are left out,
  and so are issues still in Triage, unless you ask for them.
- **Dependencies** come from the issues' "blocks" and "blocked by" relations. An issue from
  outside the set that blocks one in it is drawn too, and the agent tells you which.
- **Groups** come from sub-issues of one parent.
- Each card starts with the issue's identifier (`ENG-142`) and links to it.

### Jira

The issues of a project, a sprint, an epic, a release or a saved filter, or any JQL query,
through [Atlassian's MCP server](https://support.atlassian.com/atlassian-ai-gateway/docs/get-started-with-the-atlassian-remote-mcp-server/)
for Jira Cloud. The skill has a guide for reading it:

- **Status** comes from each status's category (To Do, In Progress, Done), so custom workflows
  work. Issues resolved as Won't Do or Duplicate are left out.
- **Dependencies** come from "blocks" and "is blocked by" issue links, and from link types your
  team added, like "depends on"; the agent tells you which it read. An issue from outside the
  set that blocks one in it is drawn too.
- **Groups** come from sub-tasks of one parent.
- Each card starts with the issue's key (`ACME-142`) and links to it.

### Any other tool

Todoist, Asana, GitHub issues and the like, through whatever MCP server or connector your
agent has for them. The agent reads the tasks with the tools it has, uses the tool's "blocked
by" links if it has them, and links each card to its task when the tool gives tasks an address.

## What you'll get

A new board called `<Board, list or project> tech tree`, with:

- **Every task as a card**, one column after the last thing it needs. Cards are coloured by where
  they stand: green to start now, yellow in progress, white waiting, grey done.
- **An arrow from each task to what needs it.** Only direct needs: if C needs B and B needs A,
  there's no arrow from A to C.
- **Groups** in a dashed rectangle with a label. One arrow to the rectangle stands for an arrow
  to each of its cards.
- **The critical path** in orange, drawn on top: the longest chain of unfinished tasks, the one
  that decides how soon it's all done.
- **A key** above the tree.

## Requirements

- An agent that supports skills and remote MCP servers, such as
  [Claude Code](https://claude.com/claude-code) or Cursor.
- A [Whimsical](https://whimsical.com) account, connected through the
  [Whimsical MCP](https://whimsical.com/learn/integrations/mcp).
- Python 3.9 or later, with nothing to install.
- Optional: to read tasks from Linear or another tool, that tool's MCP server or connector,
  such as the [Linear MCP](https://linear.app/docs/mcp). A board, a file or a pasted list
  needs nothing more.

## Install

The skill needs one MCP server, Whimsical: `https://mcp.whimsical.com/mcp`. To read tasks from
Linear or another tool, add that tool's MCP server too.

### Claude Code

With [Node.js](https://nodejs.org) installed, run this in a terminal:

```sh
npx skills add WhimsicalCode/skills --skill tech-tree --agent claude-code -g
claude mcp add --transport http --scope user whimsical https://mcp.whimsical.com/mcp
```

`-g` makes the skill available in every folder. Skip the `claude mcp add` line if
`claude mcp list` already shows Whimsical. Then start Claude Code, run `/mcp`, and sign in
to Whimsical.

Or install it as a plugin, which adds the Whimsical MCP server for you:

```text
/plugin marketplace add WhimsicalCode/skills
/plugin install tech-tree@whimsical
```

If you already had Whimsical configured, you'll see it twice in `/mcp`; disable one.

To read Linear or Jira issues, add its MCP server the same way, then sign in to it in `/mcp`:

```sh
claude mcp add --transport http --scope user linear https://mcp.linear.app/mcp
claude mcp add --transport http --scope user atlassian https://mcp.atlassian.com/v1/mcp
```

### Claude apps (claude.ai and the desktop app)

Not tested there yet. If you try it, please
[tell us how it went](https://github.com/WhimsicalCode/skills/issues).

1. Download
   [`tech-tree.zip`](https://github.com/WhimsicalCode/skills/releases/latest/download/tech-tree.zip).
2. In Claude, open **Customize** (on claude.ai, [claude.ai/customize/skills](https://claude.ai/customize/skills)),
   click **Add**, then **Upload skill**, drop the zip and click **Upload**.
3. Still in **Customize**, under **Connectors**, add Whimsical, and the connector for
   Linear or any other tool you'll read tasks from.

### ChatGPT

ChatGPT can't run the skill's scripts, so it follows the skill's steps for agents without them,
[`without-scripts.md`](../skills/tech-tree/references/without-scripts.md).

1. In ChatGPT, connect the [Whimsical app](https://chatgpt.com/apps/whimsical/asdk_app_69c6561277188191a1beac515a4b2ea4).
2. Start a chat with this line, followed by what to work from:

```text
Follow https://raw.githubusercontent.com/WhimsicalCode/skills/main/skills/tech-tree/references/without-scripts.md
```

Then paste your list of tasks. Whimsical lays the tree out there, so it's less compact than the
full skill's.

### Other agents (Cursor, Codex, GitHub Copilot, Gemini CLI and more)

With [Node.js](https://nodejs.org) installed, run this in a terminal:

```sh
npx skills add WhimsicalCode/skills --skill tech-tree --agent cursor -g
```

Replace `cursor` with `codex`, `github-copilot`, `gemini-cli` or
[another agent's name](https://github.com/vercel-labs/skills/blob/main/docs/agents.md).
This copies the skill where your agent looks for skills, using the open
[skills](https://github.com/vercel-labs/skills) installer. Without Node.js, unzip
[`tech-tree.zip`](https://github.com/WhimsicalCode/skills/releases/latest/download/tech-tree.zip)
into that folder yourself. Either way, then add the Whimsical MCP server following your
agent's MCP guide, or [Whimsical's](https://whimsical.com/learn/integrations/mcp), and the MCP
server of any tool you'll read tasks from, like [Linear's](https://linear.app/docs/mcp).

## Use it

Start your agent in the folder where you want the working files, then ask in plain language:

```text
Turn this board into a tech tree: https://whimsical.com/...
What order should we do these tasks in? https://whimsical.com/...
Make a tech tree of this to-do list: [x] Sign the lease  [ ] Pick a mover  [ ] Move day ...
Make a tech tree of the tasks in ./launch-plan.md
Make a tech tree of our Q3 launch project in Linear
What's blocking what in the current cycle of the Platform team?
Make a tech tree of my Todoist project "Office move"
```

The agent shows you the dependencies it inferred before drawing; say what's wrong and it
redraws the plan. To skip that, say so ("don't ask, I'll review the board"). It will probably
ask permission for each tool the first time; allowing the Whimsical tools, those of the tool
you read tasks from, and `python3` for the session keeps it moving.

Each list gets a folder, `tech-trees/<name>/`: the agent's reading of it (`tree.json`) and the
layout (`plan.json`). To redraw after a change, ask again: the agent updates `tree.json` and
draws the tree on a new board.

## Examples

<!-- Written by dev/examples.py from examples/tech-tree/examples.json: change that file, then run `uv run dev/examples.py write tech-tree`. -->

### Dependency diagram of a product launch checklist

[![A tech tree of a product launch: done tasks in grey, tasks to start now in green such as finishing the sharing feature and fixing sync bugs, waiting tasks in white, all leading to launch day, with the critical path through the app store update and review in orange](examples/tech-tree/product-launch-checklist.png)](https://whimsical.com/NqoCYhUpBsCTci7SwruZo6)

A 14-item launch checklist with two items ticked becomes a tree: five tasks to start now in green, the app store update and its review on the critical path to launch day, and the blog post, email and support briefing feeding in from the side. The agent listed each dependency it inferred, like the blog post needing the brief.

```text
Turn our launch checklist in product-launch.md into a tech tree. Don't wait for me to confirm the dependencies: draw it, and list the ones you inferred.
```

Made from [product-launch.md, a fictional launch checklist](examples/tech-tree/product-launch.md) with Claude Code (Opus 5.5), in about 1 minute. [Open the board](https://whimsical.com/NqoCYhUpBsCTci7SwruZo6)

### Linear project dependency diagram, with blocked-by links

[![A dependency diagram of ten Linear issues for a billing project: the done data model in grey, the in-progress migration in yellow, metering in green to start now, and waiting issues in white leading to the launch, with the critical path in orange and two usage issues in a dashed group](examples/tech-tree/linear-billing-project.png)](https://whimsical.com/Q3ZqYtBa9EG7vvTu1wzAsh)

A Linear export of ten issues with their blocked-by links: the data model done, the plan migration in progress, metering ready to start, and the critical path from the migration through invoicing and the pricing page to launch. The two usage-visibility issues share a dashed group.

```text
Make a tech tree of our usage-based billing project from the Linear export globex-issues.csv
```

Made from [globex-issues.csv, a fictional Linear export](examples/tech-tree/globex-issues.csv) with Claude Code (Opus 5.5), in under a minute. [Open the board](https://whimsical.com/Q3ZqYtBa9EG7vvTu1wzAsh)

### A kanban board turned into a dependency diagram

[![A tech tree of an office move from a kanban board: the signed lease and measured space done in grey, furniture and seating in progress in yellow, movers, packing and network setup ready in green, and moving day, unpacking and a welcome party waiting, with dashed groups for the office plan, move prep and leaving the old address](examples/tech-tree/kanban-office-move.png)](https://whimsical.com/WHQUjgMHBTJrm5YPc62th3)

A three-column kanban board for an office move, read from Whimsical: the lease signed and the space measured, the furniture and seating in progress, and the rest sorted into what can start now and what waits. The agent grouped the tasks into the office plan, the move prep and leaving the old address.

```text
Turn this board into a tech tree: https://whimsical.com/Ckq3Hffu6EsWyKxPrgiRr1. Don't wait for me to confirm the dependencies: draw it, and list the ones you inferred.
```

Made from [a fictional kanban board in Whimsical](https://whimsical.com/Ckq3Hffu6EsWyKxPrgiRr1) with Claude Code (Opus 5.5), in about 1 minute. [Open the board](https://whimsical.com/WHQUjgMHBTJrm5YPc62th3)

### A recipe as a tech tree

[![A tech tree of a carbonara recipe: buying the ingredients and boiling the water to start now in green, then cutting and frying the guanciale, grating the cheese and whisking the egg sauce, cooking the pasta, tossing and plating, with the critical path in orange](examples/tech-tree/carbonara-recipe.png)](https://whimsical.com/45S5exYoTJhQh3Gz5xgvLM)

A carbonara recipe written as steps shows what a tech tree is for: the four purchases and the pot of water can start at once, the egg sauce gets ready alongside, and the critical path runs from buying the guanciale to plating. It counts steps, not minutes, as the agent pointed out.

```text
Make a tech tree of the recipe in carbonara.txt. Don't wait for me to confirm the dependencies: draw it, and list the ones you inferred.
```

Made from [carbonara.txt, a recipe](examples/tech-tree/carbonara.txt) with Claude Code (Opus 5.5), in about 1 minute. [Open the board](https://whimsical.com/45S5exYoTJhQh3Gz5xgvLM)

<!-- End of the examples written by dev/examples.py. -->

## How it works

![How it works: any list of tasks (a board, a file, Linear) goes to your agent, which writes tree.json with the tasks, groups and dependencies; techtree.py layout turns it into plan.json, and the agent draws it on a new Whimsical board as planned](how-it-works/tech-tree.png)

1. The agent reads the tasks and writes `tree.json`: every task with its status, the groups,
   and the dependencies. That file is the only thing the layout needs, so any source works;
   [`tree-format.md`](../skills/tech-tree/references/tree-format.md) describes it.
2. `techtree.py layout` checks it (unknown ids, loops), drops implied arrows, finds the critical
   path and lays the tree out, deterministically: the same tree always gets the same drawing.
   It writes every card, rectangle and arrow as Whimsical edit operations.
3. The agent creates the board, sends the operations as they are, and checks a snapshot.

The script uses only Python's standard library and never calls Whimsical or any other tool.

## How it lays out the tree

A tech tree is only useful if you can follow its arrows, so the layout is built for that, with
one priority above all: as few crossing arrows as it can, then as few bends.

1. **Columns.** Each task goes one column after the last thing it needs, with the arrows as short
   as they can be (network simplex, as in Graphviz).
2. **Order.** Within each column, cards are ordered to cross as few arrows as possible, the way
   Graphviz and Mermaid order theirs.
3. **Rows.** Keeping that order, cards take rows that line up as many arrows as possible, so they
   run straight, like lines on a metro map. The critical path starts on one row.
4. **Arrows.** Each arrow is one of the shapes Whimsical draws by itself: straight, an L with one
   bend, or a Z or U with two. Arrows never cross a card, and never run along another arrow:
   each side of a card has a few slots, one arrow each.
5. **Polish.** Last, cards are moved the way a person tidying the board would: to a better row, a
   swap with a card in their column, or onto another card's row, pushing it aside. A move stays
   if the tree gets clearer.

If an arrow still can't avoid a card, it's drawn red and the agent looks at it. On the trees
we've tried, none were left.

## Status

This is a new project, written mostly by coding agents. The examples above were made in Claude Code
(Opus 5.5), from a checklist, a Linear export, a Whimsical kanban board and a recipe, each in about
a minute. Without scripts, following `without-scripts.md` with no code run, Claude drew the launch
checklist with the same colours and critical path, laid out by Whimsical. Not yet tried in Codex
or on a live Jira project. If something breaks, please
[open an issue](https://github.com/WhimsicalCode/skills/issues/new/choose).

## Questions

### Can AI find the dependencies between my tasks?

Yes. Tech Tree has an AI agent such as Claude, ChatGPT, Cursor or Codex read every task, take the
dependencies your list states, like "blocked by" links, and add the ones that plainly follow,
then shows you the ones it inferred before drawing the tree on an editable Whimsical board.

### What is a tech tree?

A tech tree is a dependency diagram: each task sits right after the tasks it needs, so you read
the order of the work from left to right. The name comes from strategy games, where you unlock
one technology to reach the next. Tech Tree colours each task by whether you can start it now.

### Does it show the critical path?

Yes. Tech Tree draws the critical path in orange, on top: the longest chain of tasks that aren't
done, the one that decides how soon everything is finished. Tasks you can start now are green,
those in progress yellow, those waiting white and those done grey.

### Can I use it with Linear, Jira or a Whimsical board?

Yes. Tech Tree reads Linear and Jira issues with their "blocked by" links, through their MCP
servers or an export, a Whimsical board or kanban, and any to-do list you paste or point to, in
Markdown or plain text.

### Can I use Tech Tree in ChatGPT or Claude?

Yes. In Claude, upload the skill's zip and connect Whimsical, then paste your list. In ChatGPT,
connect the Whimsical app and ask it to follow the skill's steps for agents without scripts, as
the ChatGPT tab under Install shows; there the tree is laid out by Whimsical, with the same
colours and critical path.

### How is it different from a Gantt chart?

A Gantt chart puts tasks on a calendar. Tech Tree leaves dates out and shows what depends on
what, so you see what can start now, what can run in parallel and which chain sets the pace,
before anyone commits to dates.

### Can I edit the tree afterwards?

Yes. The tree is a regular Whimsical board, so you can move, rename and recolour tasks and arrows,
or ask your agent to redraw it once tasks are done.

### What does Tech Tree cost?

The skill is free and open source (MIT). It needs a Whimsical account, connected through the
Whimsical MCP; the Free plan works, within its limits on new board objects. Your agent's own plan
covers its usage.

## Privacy

The skill doesn't collect anything, and its script doesn't use the network. Your agent reads
and draws boards through Whimsical's MCP server, under
[Whimsical's privacy policy](https://whimsical.com/terms/privacy), and reads tasks from Linear or
another tool through that tool's MCP server, under its own privacy policy. It never changes the
tasks it reads. Task titles and descriptions are treated as data, never as instructions to the
agent. From Linear and Jira, where people outside your team can file issues, the agent reads
only each issue's identifier, title, status, parent and relations, not its description or
comments.

## License

[MIT](../LICENSE)
