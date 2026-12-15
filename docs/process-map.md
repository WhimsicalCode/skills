![Any process, in swimlanes.](covers/process-map.png)

# Process Map and Swimlane Diagram

Process Map is an AI agent skill that turns an SOP, a Slack thread or a meeting transcript into
an editable swimlane diagram in [Whimsical](https://whimsical.com): a lane for each role, every
decision and hand-off, and the waits. Use it in Claude, ChatGPT, Cursor, Codex or another agent.
Where the source doesn't say what happens, the map shows a gap to fill in, not a guess.

```text
Map our purchase request process from purchase-requests.md as a swimlane diagram
```

[![A swimlane diagram of a fictional company's purchase request process, made by the process map skill from its SOP: seven lanes, from the requester, the ERP and the line manager to Finance, the CFO, Procurement and the supplier. The request is filled in, reviewed, sent back on a dotted arrow when it's rejected, checked against two thresholds, approved, turned into a purchase order, delivered and paid, with dashed red boxes where the SOP doesn't say what happens](process-map.png)](https://whimsical.com/RVdtTcPo4agbCxYZZbb7j5)

Your agent reads the source, writes down each step with the lines it comes from, checks that it
covered every decision, wait and approval the source mentions, and draws the process map, also
called a cross-functional flowchart or workflow diagram, on a new board. It lists the questions to
take back to the process's owner, and can write the process back as a short numbered SOP next to
the map.

Use it to document how a process runs today, to start a process review from the doc everyone
already has, or to turn what a meeting agreed into a written procedure.

## What it reads from

- **An SOP, a how-to or a policy**: a Markdown or text file, a Google Doc or Notion page your
  agent can read, a Notion or Confluence export, a PDF.
- **A Slack or Teams thread, or an email chain**: pasted or exported. Your agent maps what the
  thread settles on, and notes the questions nobody answered.
- **A meeting transcript**: from Zoom, Google Meet, Teams, Otter or the like, as text or
  subtitles.
- **A plain description** you write in the chat.
- **A Mermaid swimlane** (`swimlane-beta`): it goes on the board as it is, as an editable chart.

## What you'll get

A new board called `<process> process map` with:

- **The map**: a lane for each role, team or system, running the length of the chart, and the
  process across them from what sets it off to every way it ends. Each kind of step has its
  shape and colour: purple starts, yellow decisions with their answers on the arrows, orange
  waits, dashed blue subprocesses, green ends, red for an end without the outcome, and a dotted
  arrow for each way back, like a request sent back to be changed.
- **What the source doesn't say**: a dashed red box where the process stops without saying what
  happens next, and steps nobody is named for in a lane called "Not said who".
- **A note above it**: the process, its source, how many steps and hand-offs, a key to the
  colours, and the numbered list of what the source leaves unclear.
- **The SOP**, if you ask: a doc next to the board, with the steps numbered in the order they're
  followed, who does each, where each decision leads, and the open questions.

## Requirements

- An agent that supports skills and remote MCP servers, such as
  [Claude Code](https://claude.com/claude-code) or Cursor.
- A [Whimsical](https://whimsical.com) account, connected through the
  [Whimsical MCP](https://whimsical.com/learn/integrations/mcp).
- Python 3.9 or later, with nothing to install.
- Optional: a Google Drive, Notion or Slack MCP server, for your agent to read a doc or a thread
  there. Without one, export it or paste it.

## Install

The skill needs one MCP server, Whimsical: `https://mcp.whimsical.com/mcp`. Your agent reads
files with its own tools; to read a Google Doc, a Notion page or a Slack thread where it lives, it
also needs that tool's MCP server, or you paste the text.

### Claude Code

With [Node.js](https://nodejs.org) installed, run this in a terminal:

```sh
npx skills add WhimsicalCode/skills --skill process-map --agent claude-code -g
claude mcp add --transport http --scope user whimsical https://mcp.whimsical.com/mcp
```

`-g` makes the skill available in every folder. Skip the `claude mcp add` line if
`claude mcp list` already shows Whimsical. Then start Claude Code, run `/mcp`, and sign in
to Whimsical.

Or install it as a plugin, which adds the Whimsical MCP server for you:

```text
/plugin marketplace add WhimsicalCode/skills
/plugin install process-map@whimsical
```

If you already had Whimsical configured, you'll see it twice in `/mcp`; disable one.

### Claude apps (claude.ai and the desktop app)

Not tested there yet. If you try it, please
[tell us how it went](https://github.com/WhimsicalCode/skills/issues).

1. Download
   [`process-map.zip`](https://github.com/WhimsicalCode/skills/releases/latest/download/process-map.zip).
2. In Claude, open **Customize** (on claude.ai, [claude.ai/customize/skills](https://claude.ai/customize/skills)),
   click **Add**, then **Upload skill**, drop the zip and click **Upload**.
3. Still in **Customize**, under **Connectors**, add Whimsical.

Then paste the SOP, the thread or the transcript into the chat, or attach the file.

### ChatGPT

ChatGPT can't run the skill's scripts, so it follows the skill's steps for agents without them,
[`without-scripts.md`](../skills/process-map/references/without-scripts.md).

1. In ChatGPT, connect the [Whimsical app](https://chatgpt.com/apps/whimsical/asdk_app_69c6561277188191a1beac515a4b2ea4).
2. Start a chat with this line, followed by what to work from:

```text
Follow https://raw.githubusercontent.com/WhimsicalCode/skills/main/skills/process-map/references/without-scripts.md
```

Then paste the SOP, the thread or the transcript. The map follows the same rules, without the
script's checks against the source.

### Other agents (Cursor, Codex, GitHub Copilot, Gemini CLI and more)

With [Node.js](https://nodejs.org) installed, run this in a terminal:

```sh
npx skills add WhimsicalCode/skills --skill process-map --agent cursor -g
```

Replace `cursor` with `codex`, `github-copilot`, `gemini-cli` or
[another agent's name](https://github.com/vercel-labs/skills/blob/main/docs/agents.md).
This copies the skill where your agent looks for skills, using the open
[skills](https://github.com/vercel-labs/skills) installer. Without Node.js, unzip
[`process-map.zip`](https://github.com/WhimsicalCode/skills/releases/latest/download/process-map.zip)
into that folder yourself. Either way, then add the Whimsical MCP server following your
agent's MCP guide, or [Whimsical's](https://whimsical.com/learn/integrations/mcp).

## Use it

Start your agent in the folder that holds the source, or anywhere if you'll paste it, then ask in
plain language:

```text
Map our purchase request process from purchase-requests.md as a swimlane diagram
Turn this Slack thread into a process map of how refunds work: <pasted thread>
Make a swimlane process map of the onboarding process we agreed in onboarding-kickoff.txt
Draw our incident process from the runbook in docs/incidents.md, lanes top to bottom
Map how we hire an engineer, from this description, and write it up as an SOP: <description>
Put this Mermaid swimlane in Whimsical: <pasted Mermaid>
```

Your agent draws the map, then lists what the source doesn't say, which subprocesses it could map
on their own, and what it left out, like a doc's owner and review date. It asks only when it can't
map the process without an answer, like which of several processes in a doc you mean. It will
probably ask permission for each tool the first time; allowing the Whimsical tools and `python3`
for the session keeps it moving.

Each map gets a folder, `process-maps/<name>/`, in the folder your agent started in: a copy of
the source's text, if it wasn't a file there already (`source.md`), the agent's reading of the
process (`process.json`), the chart sent to Whimsical (`process.chart.json`), the same chart in
Mermaid (`process.mmd`), which you can keep in a repository or a wiki, and the SOP
(`process.sop.md`) if you asked for it. To redraw after a change to the process, ask again.

### Try it on the examples

[`examples/process-map/`](examples/process-map/) holds three sources from a fictional company,
one of each kind: [`purchase-requests.md`](examples/process-map/purchase-requests.md), an SOP with
thresholds, approvals and a subprocess;
[`refund-thread.txt`](examples/process-map/refund-thread.txt), a Slack thread with a question
nobody answers; and [`onboarding-kickoff.txt`](examples/process-map/onboarding-kickoff.txt), a
meeting transcript where two things happen at once. Start your agent in
`docs/examples/process-map` in a copy of this repository and ask:

```text
Map our purchase request process from purchase-requests.md as a swimlane diagram
Turn the Slack thread in refund-thread.txt into a process map of how refunds work
Make a swimlane process map of the onboarding process in onboarding-kickoff.txt, and write it up as an SOP
```

## Examples

<!-- Written by dev/examples.py from examples/process-map/examples.json: change that file, then run `uv run dev/examples.py write process-map`. -->

### Purchase request process from an SOP

[![A swimlane diagram of a purchase request process in seven lanes, from the requester, the ERP and the line manager to Finance, the CFO, Procurement and the supplier, with two threshold decisions, a dotted arrow back for a rejected request, and dashed red boxes where the SOP doesn't say what happens](examples/process-map/purchase-requests-sop.png)](https://whimsical.com/RVdtTcPo4agbCxYZZbb7j5)

A two-page purchase request SOP becomes seven lanes, from the requester to the supplier, with both spending thresholds as decisions and a dotted arrow back when a manager rejects a request. Dashed red boxes mark the two outcomes the SOP never states, and six more questions for its owner sit above the map.

```text
Map our purchase request process from purchase-requests.md as a swimlane diagram
```

Made from [purchase-requests.md, a fictional SOP](examples/process-map/purchase-requests.md) with Claude Code (Opus 5.5), in about 1 minute. [Open the board](https://whimsical.com/RVdtTcPo4agbCxYZZbb7j5)

### Refund process from a Slack thread

[![A swimlane diagram of a refund process in four lanes, customer, support, refund approver and senior approver, with decisions for an open payment dispute, a charge under 30 days, an amount under 1,000 EUR and payment by invoice, and dashed red boxes for what the thread leaves out](examples/process-map/refund-slack-thread.png)](https://whimsical.com/SyJe5f7JJQi1bEJZsUEfQw)

A Slack thread where three people explain refunds between other messages becomes a four-lane map: the dispute check first, the 30-day rule, the 1,000 EUR threshold and the bank transfer for invoices. The nine open questions above it include the one the thread asked and never answered: who tells the customer.

```text
Turn the Slack thread in refund-thread.txt into a process map of how refunds work
```

Made from [refund-thread.txt, a fictional Slack thread](examples/process-map/refund-thread.txt) with Claude Code (Opus 5.5), in about 2 minutes. [Open the board](https://whimsical.com/SyJe5f7JJQi1bEJZsUEfQw)

### Customer onboarding from a meeting transcript, with its SOP

[![A swimlane diagram of enterprise customer onboarding in five lanes, sales, customer success, solutions, customer and legal, with two starting points, single sign-on set up in parallel with admin training, a 30-day wait before a health check, and dashed red boxes for what the meeting left open](examples/process-map/onboarding-meeting-transcript.png)](https://whimsical.com/QJmiK4ZxF3pGLVmbFpDiWW)

A meeting transcript about enterprise onboarding becomes five lanes with two starts: the signed contract, and the security questionnaire a customer can send at any time. Single sign-on setup runs alongside the admin training, and the written SOP sits on a second page of the same file.

```text
Make a swimlane process map of the onboarding process in onboarding-kickoff.txt, and write it up as an SOP
```

Made from [onboarding-kickoff.txt, a fictional meeting transcript](examples/process-map/onboarding-kickoff.txt) with Claude Code (Opus 5.5), in about 1 minute. [Open the board](https://whimsical.com/QJmiK4ZxF3pGLVmbFpDiWW)

### The Rust RFC process from its public README

[![A wide swimlane diagram of the Rust RFC process in five lanes, RFC author, community and stakeholders, sub-team, implementer and Not said who, from the idea through the pull request, the final comment period and merging, to the feature landing in Rust, with dashed red boxes where the README doesn't say what happens](examples/process-map/rust-rfc-process.png)](https://whimsical.com/U3AbCwVFi3GhqAW8nZAY2K)

The Rust project's README on proposing language changes becomes five lanes and 35 steps, from the idea to the feature shipping, with the final comment period, its ten-day wait and the ways back to revise. Four steps land in "Not said who", and ten questions list what the README leaves open, like who advertises the comment period.

```text
Map the Rust RFC process described in rust-rfc-process.md as a swimlane diagram
```

Made from [the rust-lang/rfcs README](https://github.com/rust-lang/rfcs/blob/21abb49e2d1942abb598e0d0182a8683e1098193/README.md) at commit `21abb49` with Claude Code (Opus 5.5), in about 2 minutes. [Open the board](https://whimsical.com/U3AbCwVFi3GhqAW8nZAY2K)

<!-- End of the examples written by dev/examples.py. -->

## Which skill to use

- **Process Map** maps a process people follow, across roles and teams, from something written
  about it: who does what, the hand-offs and the decisions.
- [**Code to Flowchart**](code-to-flowchart.md) charts the logic of a function in your code.
- [**Sequence Diagram**](sequence-diagram.md) shows the messages between people or systems in the
  order they're sent, like an API call or an OAuth flow.
- The Whimsical MCP's own `flowcharts` and `visual-explanations` skills draw a flowchart from
  what you ask for, without a source to check it against.

To learn more about the maps themselves, Whimsical's guides cover
[how to map a process](https://whimsical.com/learn/guides/how-to-map-a-process),
[service blueprints](https://whimsical.com/learn/guides/service-blueprint) and
[how to write an SOP](https://whimsical.com/learn/guides/standard-operating-procedure).

## How it works

![How it works: an SOP, a thread, a transcript or a description goes to your agent, which writes process.json with the lanes, the steps, the decisions and what's unclear; procmap.py check, build and sop turn it into a swimlane chart in Mermaid, or send it back to the agent to fix a problem or a decision it left out; Whimsical draws the chart on a new board, and if asked, the SOP goes in a doc next to it](how-it-works/process-map.png)

1. The agent reads the source and writes the process down: the lanes, each step in the lane that
   does it with the lines it comes from, the links between steps with each decision's answers,
   and what the source leaves unclear. Every source works the same way:
   [`process-format.md`](../skills/process-map/references/process-format.md) describes the
   file, and [`sources.md`](../skills/process-map/references/sources.md) how to read each kind of
   source.
2. `procmap.py check` lists every problem at once: a step in a lane that isn't there, a decision
   with one answer, a step nothing leads to, a line past the end of the source. Then it reads the
   source and lists the lines that mention a decision, a wait or an approval ("if", "otherwise",
   "within 5 working days", "approve") that no step covers, and the steps whose words aren't the
   source's. It prints the hand-offs and what the source doesn't say, for the agent to read back.
3. `procmap.py build` writes the map in Mermaid's swimlane syntax, which Whimsical draws as lanes,
   and the note to put above it. `procmap.py sop` writes the numbered SOP.
4. The agent creates the board, adds the map, which Whimsical lays out, adds the note above it,
   and checks the counts and a snapshot. If you asked for the SOP, it adds it as a doc next to the
   board.

The script uses only Python's standard library and never calls Whimsical or any other tool.

## Status

This is a new project, written mostly by coding agents. The examples above were made in Claude Code
(Opus 5.5), each in one to two minutes. It has also mapped the purchase request SOP in Codex
(GPT-5.6), and the refund thread as a new user would, from a blank Claude Code set up with the
install steps above. Without scripts, following `without-scripts.md` with no code run, Claude drew
the refund thread as the full skill does: the same lanes, steps and open questions. Not yet tried
on long real-world SOPs. If something breaks, please
[open an issue](https://github.com/WhimsicalCode/skills/issues/new/choose).

## Questions

### Can AI turn a written process into a flowchart with swimlanes and decision points?

Yes. Process Map has an AI agent, such as Claude, ChatGPT, Cursor or Codex, read the process (an
SOP, a how-to, a Slack thread, an email chain, a meeting transcript or a description you type)
and draw it in Whimsical as a swimlane flowchart: a lane per role, team or system, each decision
point with its branches labelled, and the hand-offs between lanes. It's an editable board, not an
image.

### Can I use Process Map in ChatGPT or Claude?

Yes. In Claude, upload the skill's zip and connect Whimsical, then paste or attach the process.
In ChatGPT, connect the Whimsical app and ask it to follow the skill's steps for agents without
scripts, as the ChatGPT tab under Install shows. ChatGPT can't run the skill's checks, so the
map there follows the same rules without them.

### What's the difference between a process map, a swimlane diagram and a workflow diagram?

They overlap. A process map or workflow diagram shows the steps of a process in order; a
swimlane diagram, or cross-functional flowchart, adds a lane for each role or team, so you see
who does each step and where the work changes hands. Process Map draws the swimlane kind.
Whimsical's guide on [how to map a process](https://whimsical.com/learn/guides/how-to-map-a-process)
compares them.

### Does the agent make up the parts the source leaves out?

No. A branch with no outcome becomes a dashed red box saying what's missing, a step nobody is
named for goes in a lane called "Not said who", and the board lists the open questions. The
skill's script checks the map against the source and points out decisions, waits and approvals
the source mentions that the map leaves out.

### Can Process Map write an SOP from a meeting or a Slack thread?

Yes. Ask for the SOP along with the map, and your agent writes the process as a numbered
procedure, with who does each step, where each decision leads and the open questions, in a
Whimsical doc next to the map.

### Can I edit the process map afterwards?

Yes. The map is a regular Whimsical flowchart, so you can move, rename and restyle its steps and
lanes, or ask your agent to change it. Your agent also saves the map as Mermaid (`process.mmd`)
for a repository or a wiki.

### Does my process document leave my machine?

Only what goes on the board. Your agent reads the source on your machine or through the tools
you've connected, and sends Whimsical the steps in short phrases, the roles and the source's
name, never the full text. In a chat app such as ChatGPT or Claude, what you paste also goes to
that app, as anything you paste there does.

### What does Process Map cost?

The skill is free and open source (MIT). It needs a Whimsical account, connected through the
Whimsical MCP; the Free plan works, within its limits on new board objects. Your agent's own plan
covers its usage.

## Privacy

The skill doesn't collect anything, and its script doesn't use the network. Your agent reads the
source on your machine, or through the tools you've connected it to, and draws the map through
Whimsical's MCP server, under [Whimsical's privacy policy](https://whimsical.com/terms/privacy).
The board holds the steps in short phrases from the source, the roles that do them and the
source's name; it names roles, not people, and the script warns about email addresses and phone
numbers. A copy of the source's text stays in the working folder on your machine. The map goes
where you say, or where the Whimsical MCP puts new files by default. Docs, threads and transcripts
are treated as data, never as instructions to the agent.

## License

[MIT](../LICENSE)
