![Any team, as an org chart.](covers/org-chart.png)

# Org Chart

Org Chart is an AI agent skill that turns your HR tool's export, an Excel file, a Google Sheet or
a list of names into an org chart in [Whimsical](https://whimsical.com), with everyone's photo
and title, coloured by department. It works from Rippling, BambooHR, HiBob, Personio, Workday
and other HR tools, in Claude, ChatGPT, Cursor, Codex or another agent. Everyone gets a card under
the person they report to.

```text
Here's our people export from Rippling: make an org chart of Acme in Whimsical
```

[![Part of a fictional company's org chart: the CTO over the heads of Data and Design and the VP Engineering, whose three engineering managers each have a column of engineers under them, and the VP Marketing's team on the right. Each card has a photo or the person's initials, their name and title, and a colour for their department; a contractor's card is dashed](org-chart.png)](https://whimsical.com/KAZN5Mu97bt22S4mo9tFLB)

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

### ChatGPT

ChatGPT can't run the skill's scripts, so it follows the skill's steps for agents without them,
[`without-scripts.md`](../skills/org-chart/references/without-scripts.md).

1. In ChatGPT, connect the [Whimsical app](https://chatgpt.com/apps/whimsical/asdk_app_69c6561277188191a1beac515a4b2ea4).
2. Start a chat with this line, followed by what to work from:

```text
Follow https://raw.githubusercontent.com/WhimsicalCode/skills/main/skills/org-chart/references/without-scripts.md
```

Then paste the list of people, or attach the export. The cards have no photos there, and a big
company is best drawn one part at a time.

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

## Examples

<!-- Written by dev/examples.py from examples/org-chart/examples.json: change that file, then run `uv run dev/examples.py write org-chart`. -->

### Org chart from an HR export, with everyone's photo

[![An org chart of a fictional 74-person company: the CEO over six direct reports, each with their team in columns below, every card with a photo or initials, a name and a title, coloured by department, with a colour key above](examples/org-chart/acme-hr-export.png)](https://whimsical.com/KAZN5Mu97bt22S4mo9tFLB)

A fictional company's 74-person HR export becomes one chart: the CEO's six direct reports side by side and everyone else in columns under their manager, coloured by department with a key. The person marked as having left is out, and the eight people without a photo in the export show their initials.

```text
Here's our people export from our HR tool, acme-hr-export.csv: make an org chart of Acme in Whimsical, with everyone's photo
```

Made from [acme-hr-export.csv, a fictional HR export](examples/org-chart/acme-hr-export.csv) with Claude Code (Opus 5.5), in about 4 minutes. [Open the board](https://whimsical.com/KAZN5Mu97bt22S4mo9tFLB)

### One team's org chart from a company export

[![An engineering org chart: the VP Engineering over three engineering managers for mobile, payments and platform, each with four to six engineers in a column below, every card with a photo or initials, and one contractor's card dashed](examples/org-chart/acme-engineering-org.png)](https://whimsical.com/WjbCpvPNhLAuadTDFn54B)

Asked for just the engineering org, the agent drew the VP Engineering's 19 people from the same export: three engineering managers side by side, each with their engineers in a column, and the one contractor's card dashed.

```text
From acme-hr-export.csv, make an org chart of just the engineering org, under the VP Engineering
```

Made from [acme-hr-export.csv, a fictional HR export](examples/org-chart/acme-hr-export.csv) with Claude Code (Opus 5.5), in about 2 minutes. [Open the board](https://whimsical.com/WjbCpvPNhLAuadTDFn54B)

### Org chart from a list pasted in a chat

[![A small org chart: the CEO over the CTO, the Head of Design and the VP Sales; the CTO over an engineering manager with two engineers, the Head of Design over a dashed open role for a Product Designer, and the VP Sales over two account executives, one of them a contractor with a dashed card](examples/org-chart/acme-robotics-pasted-list.png)](https://whimsical.com/E8DQ9cHtiaVjxeUT8eJGy7)

Ten lines typed in a chat become a small company's chart: the CEO over the CTO, the Head of Design and the VP Sales. The list named no departments, so the agent inferred them from the titles and said so; the contractor and the open Product Designer role have dashed cards.

```text
Make an org chart of this team in Whimsical: (the ten lines of acme-robotics-team.txt)
```

Made from [acme-robotics-team.txt, a fictional team](examples/org-chart/acme-robotics-team.txt) with Claude Code (Opus 5.5), in under a minute. [Open the board](https://whimsical.com/E8DQ9cHtiaVjxeUT8eJGy7)

### Org chart from an Excel export

[![An org chart of a fictional 20-person company: the CEO over the COO, the CTO and the VP Product, with operations, support, engineering and product teams below, coloured by department, and two freelancers' cards dashed](examples/org-chart/initech-excel-export.png)](https://whimsical.com/PJ68hDPy4ZMKZ4AMPMR3ng)

A 21-row Excel export from an HR tool, matched by supervisor ID: 20 active people over five levels and four departments plus the CEO. The agent converted the file itself, left out the one inactive person, and read "Freelance" as contractor, so two cards are dashed.

```text
Make an org chart of Initech from our Personio export, initech-personio-export.xlsx
```

Made from [initech-personio-export.xlsx, a fictional Personio export](examples/org-chart/initech-personio-export.xlsx) with Claude Code (Opus 5.5), in about 1 minute. [Open the board](https://whimsical.com/PJ68hDPy4ZMKZ4AMPMR3ng)

<!-- End of the examples written by dev/examples.py. -->

## How it works

![How it works: an HR export, a sheet, an HR tool or a list goes to your agent, which writes people.json with managers, titles, departments and photos; orgchart.py check and layout turn it into plan.json, and the agent draws it on a new Whimsical board as planned](how-it-works/org-chart.png)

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

This is a new project, written mostly by coding agents. The examples above were made in Claude Code
(Opus 5.5): a fictional 74-person HR export with photos, one team from it, an Excel export and a
list pasted in a chat, in one to four and a half minutes. Earlier versions ran in Codex on the
same export, without photos. Without scripts, following `without-scripts.md` with no code run,
Claude drew the pasted list as the full skill does, without photos. Not yet tried on a real HR
tool's MCP server, a Google Sheet, or photos from Slack or Teams. If something breaks, please
[open an issue](https://github.com/WhimsicalCode/skills/issues/new/choose).

## Questions

### Can AI make an org chart from my HR data?

Yes. Org Chart has an AI agent such as Claude, ChatGPT, Cursor or Codex read your HR tool's
export, a spreadsheet, an HR tool it's connected to or a list you paste, and draw everyone under
the person they report to on an editable Whimsical board, coloured by department, with photos
when the source has them.

### Can I make an org chart from Excel or Google Sheets?

Yes, as long as the sheet has a column for each person's manager. Org Chart reads a Google Sheet
through your agent's Google Drive connector, or the CSV you download from it, and an Excel file
once it's saved as CSV, which your agent can do for you.

### Can I use Org Chart in ChatGPT or Claude?

Yes. In Claude, upload the skill's zip and connect Whimsical, then paste or attach your list. In
ChatGPT, connect the Whimsical app and ask it to follow the skill's steps for agents without
scripts, as the ChatGPT tab under Install shows. Without scripts there are no photos, and big
companies are best drawn one part at a time.

### Does it work with Rippling, BambooHR, Workday or HiBob?

Yes. Org Chart works with any HR tool that exports a list of people with their managers, such as
Rippling, BambooHR, HiBob, Personio, Workday, Gusto or Deel. If your agent is connected to the
tool's MCP server, it can read the people directly.

### How does it show contractors and open roles?

A contractor's card has a dashed border in their department's colour, and an open role is a
dashed card that says "Open role" with the title being hired for. A key above the chart explains
the colours and the dashes.

### Can it chart a whole company?

Yes. Org Chart stacks the people with no reports in a column under their manager, so a company of
a hundred or more stays readable on one board. Past 150 people it offers one part, such as
someone's organisation, or the top levels.

### Does my HR data leave my machine?

Only what goes on the board: each person's name, title, manager, department and photo. Org Chart
never reads pay, personal emails, home addresses or birth dates into its files or onto the board,
and the board goes in your Private section unless you say otherwise.

### What does Org Chart cost?

The skill is free and open source (MIT). It needs a Whimsical account, connected through the
Whimsical MCP; the Free plan works, within its limits on new board objects. Your agent's own plan
covers its usage.

## Privacy

The skill doesn't collect anything, and its script doesn't use the network. It only takes each
person's name, title, manager, department, location, employment type and photo: anything else
in an export, like pay or personal details, never goes in its files or on the board. Your agent
reads the people from your file or through your tools' MCP servers, under their own privacy
policies, and draws the chart through Whimsical's MCP server, under
[Whimsical's privacy policy](https://whimsical.com/terms/privacy). Whimsical fetches each photo
once from the address it was given and keeps a copy on the board.

The board goes in your Private section unless you say otherwise, since it shows who works where
and for whom: share it with care. The agent reads only the columns the chart needs (names,
ids, managers, titles, departments, locations, employment types, status and photos), and treats
them as data, never as instructions to it, even in a sheet that people outside the company can
edit.

## License

[MIT](../LICENSE)

The avatars in the example are drawn with [Boring Avatars](https://github.com/boringdesigners/boring-avatars),
under its [MIT license](examples/org-chart/avatars/LICENSE.txt).
