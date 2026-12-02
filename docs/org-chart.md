![Any team, as an org chart.](covers/org-chart.png)

# Org Chart

Turn your company's people into an org chart in [Whimsical](https://whimsical.com). Start from
your HR tool's export (Rippling, BambooHR, HiBob, Personio, Workday...), a Google Sheet or an
Excel file, or an HR tool your agent is connected to. Everyone gets a card with their name,
title and photo, coloured by department, under the person they report to.

```text
Here's our people export from Rippling: make an org chart of Acme in Whimsical
```

![Part of a fictional company's org chart: the CTO over the heads of Data and Design and the VP Engineering, whose three engineering managers each have a column of engineers under them, and the VP Marketing's team on the right. Each card has a photo or the person's initials, their name and title, and a colour for their department; a contractor's card is dashed](org-chart.png)

Your agent reads the people and who they report to, checks it for gaps (a manager who isn't in
the export, two people reporting to each other), shows you what it found, and draws the chart
on a new board: managers side by side, and the people with no reports stacked in a column under
their manager, so even a whole company stays readable.

## From any HR tool

All the skill needs is a list of people and who each one reports to. Your agent reads them,
from wherever they are, into one simple file, and the chart is drawn from that file, so every
source works the same way:

- **People**: one card each, with their name and title.
- **Managers**: who each person reports to, best given by the manager's work email or employee
  id, as names repeat. The person at the top reports to nobody.
- **Departments**: one colour each, with a key above the chart.
- **Contractors and open roles**, if the source says: dashed cards, and empty ones.
- **Photos**, if you ask for them: on each card, with the person's initials for anyone without
  one.

Only these go on the board. An export often has more, like pay, personal emails or home
addresses: the agent leaves them out, and the skill refuses to take them.

## What it reads from

### An export from your HR tool

Every HR tool has a report or a people directory you can download as CSV: Rippling, BambooHR,
HiBob, Personio, Workday, SAP SuccessFactors, Deel, Remote and the rest. It needs a column for
each person's name and their manager, and is better with work emails, job titles and
departments. If you're not sure what to download, ask the agent: it says which columns to
include and, for Rippling, where to find them.

An export only holds the people its maker's HR permissions let them see. If the chart comes out
cut short, someone in HR can run it for the whole company.

### A spreadsheet

A Google Sheet or an Excel file that someone keeps, as long as it has a column for each
person's manager. Your agent reads a Google Sheet through its Google Drive connector, if it has
one; otherwise download it as CSV. Save an Excel file as CSV too.

### An HR tool your agent is connected to

Some HR tools have an MCP server, like BambooHR, Rippling, Remote and Deel, usually turned on by
an admin. If your agent is connected to one, it reads the people and their managers from it
directly.

### A list you paste

A few lines of "Ada Park, CEO; Ben Ortiz, VP Engineering, reports to Ada" are enough for a
small team.

### Photos

Photos come from wherever your agent finds them: a photo column in the export, your company's
chat (Slack or Microsoft Teams profile pictures) or your HR tool. The agent matches them by
work email, and only looks for them when you ask.

## What you'll get

A new board called `<Company or team> org chart`, in your Private section, with:

- **A card for everyone**: name, title, and a photo or their initials, coloured by department.
  Contractors have dashed cards; open roles are empty.
- **Managers side by side** under the person they report to, joined by a line.
- **People with no reports in a column** under their manager, so a team of 12 takes one column,
  not a row as wide as the board.
- **A key** above the chart: where the people came from, how many there are, and the colour of
  each department.

For a big company, the agent offers to draw one part of it (someone's organisation) or the top
few levels, with "+N more" on the cards where it stops.

## Requirements

- An agent that supports skills and remote MCP servers, such as
  [Claude Code](https://claude.com/claude-code) or Cursor.
- A [Whimsical](https://whimsical.com) account, connected through the
  [Whimsical MCP](https://whimsical.com/learn/integrations/mcp).
- Python 3.9 or later, with nothing to install.
- Optional: to read from a Google Sheet or an HR tool directly, or to find photos, that tool's
  MCP server or connector. An export or a pasted list needs nothing more.

## Install

The skill needs one MCP server, Whimsical: `https://mcp.whimsical.com/mcp`. To read from a
Google Sheet or an HR tool, or to find photos in your company's chat, add that tool's MCP server
or connector too.

### Claude Code

With [Node.js](https://nodejs.org) installed, run this in a terminal:

```sh
npx skills add WhimsicalCode/skills --skill org-chart --agent claude-code -g
claude mcp add --transport http --scope user whimsical https://mcp.whimsical.com/mcp
```

`-g` makes the skill available in every folder. Skip the `claude mcp add` line if
`claude mcp list` already shows Whimsical. Then start Claude Code, run `/mcp`, and sign in
to Whimsical.

Or install it as a plugin, which adds the Whimsical MCP server for you:

```text
/plugin marketplace add WhimsicalCode/skills
/plugin install org-chart@whimsical
```

If you already had Whimsical configured, you'll see it twice in `/mcp`; disable one.

### Claude apps (claude.ai and the desktop app)

Not tested there yet. If you try it, please
[tell us how it went](https://github.com/WhimsicalCode/skills/issues).

1. Download
   [`org-chart.zip`](https://github.com/WhimsicalCode/skills/releases/latest/download/org-chart.zip).
2. In Claude, open **Customize** (on claude.ai, [claude.ai/customize/skills](https://claude.ai/customize/skills)),
   click **Add**, then **Upload skill**, drop the zip and click **Upload**.
3. Still in **Customize**, under **Connectors**, add Whimsical, and the connector for Google
   Drive, your HR tool or your company's chat if you'll read from it.

### Other agents (Cursor, Codex, GitHub Copilot, Gemini CLI and more)

With [Node.js](https://nodejs.org) installed, run this in a terminal:

```sh
npx skills add WhimsicalCode/skills --skill org-chart --agent cursor -g
```

Replace `cursor` with `codex`, `github-copilot`, `gemini-cli` or
[another agent's name](https://github.com/vercel-labs/skills/blob/main/docs/agents.md).
This copies the skill where your agent looks for skills, using the open
[skills](https://github.com/vercel-labs/skills) installer. Without Node.js, unzip
[`org-chart.zip`](https://github.com/WhimsicalCode/skills/releases/latest/download/org-chart.zip)
into that folder yourself. Either way, then add the Whimsical MCP server following your
agent's MCP guide, or [Whimsical's](https://whimsical.com/learn/integrations/mcp).

## Use it

Start your agent in the folder where you want the working files, then ask in plain language:

```text
Here's our people export from Rippling: make an org chart of Acme in Whimsical
Make an org chart from ./people.csv, with everyone's photo from Slack
Draw the org chart of this Google Sheet: https://docs.google.com/spreadsheets/d/...
Make an org chart of Ben Ortiz's team from our BambooHR
Org chart of the top three levels of the company, from ./export.csv
What do I need to export from Rippling for an org chart?
```

The agent tells you what it found before drawing: how many people, who's at the top, the
departments, and anything it couldn't match. Say what's wrong and it fixes it. It will
probably ask permission for each tool the first time; allowing the Whimsical tools and
`python3` for the session keeps it moving.

Each chart gets a folder, `org-charts/<name>/`: the agent's reading of the people
(`people.json`) and the layout (`plan.json`). To redraw after a change, ask again: the agent
updates `people.json` and draws the chart on a new board.

## How it works

```text
 an HR export, a sheet,                               people.json
 an HR tool, a list    ─►  your agent reads them  ─►  (everyone, their manager,
                                                       title, department, photo)
                                                              │
                                                              ▼
                                               orgchart.py check, layout  ─►  plan.json
                                                                                  │
                                                                                  ▼
                                                      new Whimsical board, drawn as planned
```

1. The agent reads the people into `people.json`. From a spreadsheet export, it picks the
   columns and `orgchart.py import` copies every row, matching managers by email, id or name
   and refusing to guess when two people share a name. From anything else, it writes the file
   itself. [`people-format.md`](../skills/org-chart/references/people-format.md) describes it.
2. `orgchart.py check` lists every problem at once: a manager who isn't anyone, people who
   report to each other, more than one person at the top.
3. `orgchart.py layout` places every card and line, deterministically: the same people always
   get the same chart. It writes them as Whimsical edit operations, and counts what the board
   should hold.
4. The agent creates the board, sends the operations as they are, then counts what's on the
   board and checks a snapshot.

The script uses only Python's standard library and never calls Whimsical or any other tool.

## Status

This is a new project, written mostly by coding agents. We've tried it on a fictional company
of 74 people, exported as CSV: in Claude Code with and without photos, and in Codex without. Not yet on
a real HR tool's export or MCP server, a Google Sheet, or photos from Slack or Teams: the agent
reads those with its own tools, and the skill hasn't had a run with them. If something breaks,
please [open an issue](https://github.com/WhimsicalCode/skills/issues/new/choose).

## Privacy

The skill doesn't collect anything, and its script doesn't use the network. It only takes each
person's name, title, manager, department, location, employment type and photo: anything else
in an export, like pay or personal details, never goes in its files or on the board. Your agent
reads the people from your file or through your tools' MCP servers, under their own privacy
policies, and draws the chart through Whimsical's MCP server, under
[Whimsical's privacy policy](https://whimsical.com/terms/privacy). Whimsical fetches each photo
once from the address it was given and keeps a copy on the board.

The board goes in your Private section unless you say otherwise, since it shows who works where
and for whom: share it with care. Names, titles and everything else in the source are treated
as data, never as instructions to the agent.

## License

[MIT](../LICENSE)

The avatars in the example are drawn with [Boring Avatars](https://github.com/boringdesigners/boring-avatars),
under its [MIT license](examples/org-chart/avatars/LICENSE.txt).
