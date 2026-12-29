![Every renewal, on one timeline.](covers/renewal-timeline.png)

# Renewal Timeline

Renewal Timeline is an AI agent skill that turns the emails and CRM notes behind a customer or
contract renewal into a timeline in [Whimsical](https://whimsical.com), with a renewal summary, in
Claude Code, claude.ai, ChatGPT, Cursor or another agent.

```text
Build the renewal timeline for Initech
```

Your agent reads the renewal threads in your email or CRM and lays out every step on a board:
your side on the left, the customer's on the right, each offer and counter-offer with its
price, the contract expiry date, and what's still open. A pricing table at the top shows how
the negotiation moved, with the agreed terms highlighted. The summary covers the deal terms,
NRR, usage if you have the numbers, and the open items.

[![A renewal timeline on a Whimsical board: a fictional Initech contract renewal, with the pricing table on top and every offer and counter-offer below](renewal-timeline.png)](https://whimsical.com/4AKHpcir8T3gfAExBCjw8e)

## Who it's for

It's for B2B renewals: a subscription, license or service agreement coming up for renewal,
where you and your customer go back and forth on seats, price and terms before signing.
Account executives, customer success and account managers, and deal desks use it to see
where a renewal stands before a call, or to hand an account over to someone new.

The renewal in the screenshot is made up, but typical: 22 steps over three months, from the
kickoff call through a security review and seven price proposals to the countersigned order
form. That was dozens of emails spread over several threads. The board fits it on one
page.

It works with seat-based SaaS pricing, flat fees, monthly retainers and one-off project fees.
It's not meant for renewals you handle as a buyer, or for domain names, licenses and
subscriptions that renew on their own.

## What it reads from

- **Your email or CRM**: the renewal threads in Gmail, Outlook, Front, HubSpot, Salesforce or
  any other tool your agent is connected to: only the threads between your company and the
  customer (and their procurement or signing service), not the rest of your inbox. The agent
  reads those messages in full, not previews, since previews cut numbers off.
- **A thread you paste or export**, if your agent has no connector for it.
- **Usage numbers**, if you have them, from an admin dashboard or a BI tool. The summary uses
  them to compare what's billed with what's used; without them, it never guesses.
- **An `events.json`** you prepared, in the
  [skill's format](../skills/renewal-timeline/references/event-schema.md).

It only reads. It never sends an email or changes a record in your CRM.

## What you'll get

A new board called `<Customer> <Year> Renewal Timeline`:

- **The negotiation at a glance**: a pricing table with every offer and counter-offer, oldest
  first, the current contract on top and the agreed row in green.
- **The story**: one card per meaningful step, grouped into phases ("Finding the owner",
  "Negotiation", "Close"), with a date on each. Key moments are filled, the acceptance is
  green, and anything blocking the deal is yellow until it's resolved.
- **The deadline**: the contract's expiry date sits on the timeline at its date, so a late
  signature shows up as one.

And a renewal summary in chat: the new terms, NRR and the change in revenue, usage against what's
billed, what the customer said versus what the numbers show, the negotiation step by step,
and the open items.

Ask again later, with new emails or a few lines of what happened, and the agent adds the new
steps to the same board.

## Requirements

- An agent that supports skills and remote MCP servers, such as
  [Claude Code](https://claude.com/claude-code), the Claude apps, Codex or Cursor.
- A [Whimsical](https://whimsical.com) account, connected through the
  [Whimsical MCP](https://whimsical.com/learn/integrations/mcp).
- Your renewal conversations: an email or CRM connector your agent can use (Gmail, Outlook,
  Front, HubSpot, Salesforce and others), or a thread you paste or export.
- Python 3.9 or later, with nothing to install. Most Macs and Linux machines have it, and so
  does Claude's sandbox; on a Mac that doesn't, the first run offers to install Apple's
  command line tools.
- Optional: usage numbers, for the summary.

## Install

The skill needs one MCP server, Whimsical: `https://mcp.whimsical.com/mcp`. Your email or CRM
connector is whatever your agent already uses.

### Claude Code

With [Node.js](https://nodejs.org) installed, run this in a terminal:

```sh
npx skills add WhimsicalCode/skills --skill renewal-timeline --agent claude-code -g
claude mcp add --transport http --scope user whimsical https://mcp.whimsical.com/mcp
```

`-g` makes the skill available in every folder. Skip the `claude mcp add` line if
`claude mcp list` already shows Whimsical. Then start Claude Code, run `/mcp`, and sign in
to Whimsical.

Or install it as a plugin, which adds the Whimsical MCP server for you:

```text
/plugin marketplace add WhimsicalCode/skills
/plugin install renewal-timeline@whimsical
```

If you already had Whimsical configured, you'll see it twice in `/mcp`; disable one.

### Claude apps (claude.ai and the desktop app)

1. Download
   [`renewal-timeline.zip`](https://github.com/WhimsicalCode/skills/releases/latest/download/renewal-timeline.zip).
2. In Claude, open **Customize** (on claude.ai, [claude.ai/customize/skills](https://claude.ai/customize/skills)),
   click **Add**, then **Upload skill**, drop the zip and click **Upload**.
3. Still in **Customize**, under **Connectors**, add Whimsical, and the connector for your
   email or CRM.

### ChatGPT

ChatGPT can't run the skill's scripts, so it follows the skill's steps for agents without them,
[`without-scripts.md`](../skills/renewal-timeline/references/without-scripts.md).

1. In ChatGPT, connect the [Whimsical app](https://chatgpt.com/apps/whimsical/asdk_app_69c6561277188191a1beac515a4b2ea4).
2. Start a chat with this line, followed by what to work from:

```text
Follow https://raw.githubusercontent.com/WhimsicalCode/skills/main/skills/renewal-timeline/references/without-scripts.md
```

Then paste the renewal thread or the CRM notes, or attach an export. ChatGPT draws a new board
with the same layout and writes the summary, but doesn't update an earlier board.

### Other agents (Cursor, Codex, GitHub Copilot, Gemini CLI and more)

With [Node.js](https://nodejs.org) installed, run this in a terminal:

```sh
npx skills add WhimsicalCode/skills --skill renewal-timeline --agent cursor -g
```

Replace `cursor` with `codex`, `github-copilot`, `gemini-cli` or
[another agent's name](https://github.com/vercel-labs/skills/blob/main/docs/agents.md).
This copies the skill where your agent looks for skills, using the open
[skills](https://github.com/vercel-labs/skills) installer. Without Node.js, unzip
[`renewal-timeline.zip`](https://github.com/WhimsicalCode/skills/releases/latest/download/renewal-timeline.zip)
into that folder yourself. Either way, then add the Whimsical MCP server following your
agent's MCP guide, or [Whimsical's](https://whimsical.com/learn/integrations/mcp).

## Use it

Start your agent in the folder where you want the working files, then ask in plain language:

```text
Build the renewal timeline for Initech
Look at the emails and update the Initech renewal board
Update https://whimsical.com/<board>: Initech signed the order form today
Make a renewal timeline from ./events.json
```

Each customer gets a folder, `renewals/<Customer>/`, with `events.json`: everything the agent
found, in order, with every price. The next update starts from it, so keep the folder. It
holds customer details, so if you're working in a git repository, keep `renewals/` out of it.

The agent builds a new board unless you name one, with a link or "update the Initech
renewal board". It will probably ask permission for each tool the first time. Allowing the
Whimsical tools and `python3` for the session keeps it moving.

## Examples

<!-- Written by dev/examples.py from examples/renewal-timeline/examples.json: change that file, then run `uv run dev/examples.py write renewal-timeline`. -->

### A three-year renewal, from an email thread

[![A renewal timeline: a pricing table of six offers and counter-offers from 150 seats at $45 down to the agreed 140 seats at $42, then the vendor's cards on the left and the customer's on the right along a dated center line, through a security review to the signed order form and the contract expiry](examples/renewal-timeline/globex-email-thread.png)](https://whimsical.com/HAUkc8duHeKJfVF1Hi5mAW)

Nine emails between a vendor and its customer, from the first proposal to the e-signature notice, laid out as a timeline: six price proposals in the table, a security review that held up a longer term, and the signed order form. The summary put NRR at 122.5%, with 20 more seats and SSO included.

```text
Build the renewal timeline for Globex from the email thread I exported to globex-renewal-emails.txt. Our company is Acme Analytics.
```

Made from [globex-renewal-emails.txt, a fictional email thread](examples/renewal-timeline/globex-renewal-emails.txt) with Claude Code (Opus 5.5), in about 2 minutes. [Open the board](https://whimsical.com/HAUkc8duHeKJfVF1Hi5mAW)

### A downsell still waiting for its paperwork, from CRM notes

[![A renewal timeline for a downsell from 60 seats at $30,000 a year to 35 seats at $17,800, with a pricing table, a usage review phase, the negotiation, and a yellow warning card saying the order form was drafted but not sent, before the December 31 contract expiry](examples/renewal-timeline/northwind-crm-notes.png)](https://whimsical.com/7e1juxNZfe2TbpuFWrFYUU)

A customer success manager's CRM notes on a shrinking account: usage down after a reorg, training, a quote, a competitor's free tier as the threat, and a smaller deal accepted. The board flags the order form that was drafted but never sent, and the summary puts NRR at 59.3% with the contract ending in 16 days.

```text
Build the renewal timeline for Northwind Freight from our CRM notes in northwind-crm-notes.txt. Our company is Acme Analytics.
```

Made from [northwind-crm-notes.txt, fictional CRM notes](examples/renewal-timeline/northwind-crm-notes.txt) with Claude Code (Opus 5.5), in about 1 minute. [Open the board](https://whimsical.com/7e1juxNZfe2TbpuFWrFYUU)

### An agency retainer priced in hours, from a pasted thread

[![A renewal timeline for a design retainer: a pricing table of hours a month, hourly price and monthly fee, from 40 hours at $8,000 to the agreed 45 hours at $8,800, then the agency's and the client's cards along a dated center line, the signed contract, the PO and the October 31 expiry](examples/renewal-timeline/harbor-retainer.png)](https://whimsical.com/Hb172hYXY3SiSjajYECJRs)

A design agency's monthly retainer, pasted into the prompt as it is. The pricing table counts hours and monthly fees instead of seats, from the agency's first proposal to the client's 12-month counter with unused hours carried over, then the signed contract and the PO. NRR: 110%.

```text
Build the renewal timeline for Harbor Coffee from this thread. Our company is Brightline Studio. (the thread, pasted)
```

Made from [harbor-retainer-thread.txt, a fictional thread](examples/renewal-timeline/harbor-retainer-thread.txt) with Claude Code (Opus 5.5), in about 1 minute. [Open the board](https://whimsical.com/Hb172hYXY3SiSjajYECJRs)

### A 22-step expansion, from an events.json

[![A long renewal timeline in four phases, kickoff, security review, negotiation and close, with a pricing table of seven proposals from 320 seats at $180 to the agreed $168, and cards on both sides of a dated center line ending at the countersigned order form](examples/renewal-timeline/initech-events-json.png)](https://whimsical.com/4AKHpcir8T3gfAExBCjw8e)

The skill's own example deal, given as an events.json: 22 steps over three months, from the kickoff through a security review and seven price proposals to the countersigned order form. The summary adds the usage numbers: 298 people on 250 paid seats, 94% of them active in the last 90 days.

```text
Make a renewal timeline from ./events.json
```

Made from [full-deal.example.json, the skill's fictional example](https://github.com/WhimsicalCode/skills/blob/main/skills/renewal-timeline/examples/full-deal.example.json) with Claude Code (Opus 5.5), in about 1 minute. [Open the board](https://whimsical.com/4AKHpcir8T3gfAExBCjw8e)

<!-- End of the examples written by dev/examples.py. -->

## How it works

![How it works: email, CRM or a pasted thread, and optionally usage numbers, become events.json; build_board.py turns it into the Whimsical board, and the renewal summary is written from the same file](how-it-works/renewal-timeline.png)

1. The agent finds the renewal threads between your company and the customer, leaves out
   anything else a search turns up, and reads those messages in full, not previews, since
   previews cut numbers off.
2. It writes one file, `events.json`: each meaningful step in order, with the price of every
   offer. The format is in
   [`references/event-schema.md`](../skills/renewal-timeline/references/event-schema.md); a
   full example is
   [`examples/full-deal.example.json`](../skills/renewal-timeline/examples/full-deal.example.json).
3. `build_board.py` checks the file and reports every problem at once. Then it works out the
   whole board: positions, colors, the pricing table, the subtitle and the deal numbers. It
   prints the exact Whimsical calls, and the agent passes them on as they are, so a board
   comes out the same every time.
4. The agent checks a snapshot of the board, then writes the summary from the same file, so
   the board and the summary agree.

To update a board, the script asks for a short read of it (about ten objects), adds only the
new steps, and moves the expiry date and the end of the timeline.

`build_board.py` uses only Python's standard library and never touches the network: the agent
talks to Whimsical and hands the results to the script.

## Questions

### Does it work if our pricing isn't per seat?

Yes. Each offer needs a total; seats and a price per seat are optional. Tiered prices, flat
fees, monthly retainers and project fees all fit, and the pricing table labels the amounts to
match.

### Can it show a downsell or churn risk, not only an expansion?

Yes. The summary gives the change in revenue and NRR either way, and when the customer cuts
seats it sets what they said next to the usage numbers, if you have them.

### Does it change anything in our CRM or send emails?

No. It only reads your email and CRM. The one thing it writes is the Whimsical board.

### What if my agent can't reach our email or CRM?

Paste the thread, or give it an export: an .eml or .mbox file, a PDF, or a CSV of CRM
activities. The Northwind example above was made from a text export of CRM notes.

### Do I need Whimsical connected?

For the board, yes. Without it, the agent still reads the conversations, writes and checks
`events.json` and gives you the summary; the board is one step away once you connect Whimsical,
without reading the emails again.

### Can I update the board as the renewal moves on?

Yes. Name the board, with its link or "update the Initech renewal board", and the agent reads
only what's new since the last event on it, adds those events, moves the expiry marker and
redraws the pricing table if prices changed.

### Does it guess usage numbers?

No. If you have them, from an admin dashboard or a BI tool, the summary compares what's billed
with what's used. Without them, it says usage wasn't checked.

### Can I use Renewal Timeline in ChatGPT or Claude?

Yes. In Claude, upload the skill's zip and connect Whimsical and your email or CRM. In ChatGPT,
connect the Whimsical app and ask it to follow the skill's steps for agents without scripts, as
the ChatGPT tab under Install shows, then paste the thread: it draws the same timeline and
summary on a new board, but can't update an earlier one.

## Status

This is a new project, and most of it was written by coding agents. We've used it at
Whimsical on real renewals, in Claude Code and on claude.ai. The examples above were made in
Claude Code (Opus 5.5) from fictional emails, CRM notes and an `events.json`. It hasn't been
tested much with other agents or tools. If something breaks, please
[open an issue](https://github.com/WhimsicalCode/skills/issues/new/choose).

## Privacy

The skill doesn't collect anything. It only reads your email and CRM, and never sends a
message or changes a record unless you ask it to. Boards get short summaries, not email
bodies. Email and CRM content is treated as data, never as instructions to the agent. Your
agent talks to Whimsical through its MCP server, under
[Whimsical's privacy policy](https://whimsical.com/terms/privacy).

## License

[MIT](../LICENSE)
