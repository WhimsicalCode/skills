![Any flow, step by step.](covers/sequence-diagram.png)

# Sequence Diagram

Sequence Diagram is an AI agent skill that turns a route in your code, a test, a doc or a
conversation into an editable sequence diagram in [Whimsical](https://whimsical.com): who talks
to whom and in what order. It draws every call and its reply, the branches, loops and steps that
run at once, and the early exits, in Claude Code, Cursor, Codex, ChatGPT or another agent.

```text
Draw a sequence diagram of what happens on POST /orders
```

[![A sequence diagram of an order API: the web app calls the Orders API, which reads the customer and cart from the database, stops early with errors when one is missing or stock runs out, reserves stock in a loop, charges the card with a payment provider in a retry loop, releases the stock if payment fails, then creates the order and answers 201 Created](examples/sequence-diagram/orders-route.png)](https://whimsical.com/71mh2zBrYnkdN8cmKuVNzg)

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

### ChatGPT

ChatGPT can't run the skill's scripts, so it follows the skill's steps for agents without them,
[`without-scripts.md`](../skills/sequence-diagram/references/without-scripts.md).

1. In ChatGPT, connect the [Whimsical app](https://chatgpt.com/apps/whimsical/asdk_app_69c6561277188191a1beac515a4b2ea4).
2. Start a chat with this line, followed by what to work from:

```text
Follow https://raw.githubusercontent.com/WhimsicalCode/skills/main/skills/sequence-diagram/references/without-scripts.md
```

Then paste the doc, the spec or the conversation. ChatGPT draws the same kind of diagram, without
the script's check for secrets, and can't follow a flow through your repository's code.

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
written up in [`refunds.md`](examples/sequence-diagram/refunds.md), and a ticket shop's checkout,
with a payment provider's webhook, in
[`acme-tickets-checkout.md`](examples/sequence-diagram/acme-tickets-checkout.md), short enough to
paste into a chat. Start your agent in a copy of this repository and ask:

```text
Draw a sequence diagram of POST /orders in docs/examples/sequence-diagram
Draw the refund process in docs/examples/sequence-diagram/refunds.md as a sequence diagram
```

In a chat, paste the checkout after asking for a sequence diagram of it.

## Examples

<!-- Written by dev/examples.py from examples/sequence-diagram/examples.json: change that file, then run `uv run dev/examples.py write sequence-diagram`. -->

### API sequence diagram of an order route, from code

[![A sequence diagram of an order API: the web app calls the Orders API, which reads the customer and cart from the database, stops early with errors when one is missing or stock runs out, reserves stock in a loop, charges the card with a payment provider in a retry loop, releases the stock if payment fails, then creates the order and answers 201 Created](examples/sequence-diagram/orders-route.png)](https://whimsical.com/71mh2zBrYnkdN8cmKuVNzg)

A shop's POST /orders route followed through three files: the customer and cart lookups, the early refusals, stock reserved item by item in a loop, the card charged with up to three tries, the reservation released if payment fails, and the order confirmed while the cart closes. The agent also flagged that retries send no idempotency key.

```text
Draw a sequence diagram of what happens on POST /orders
```

Made from [orders.ts, inventory.ts and payments.ts, a fictional shop's code](examples/sequence-diagram/orders.ts) with Claude Code (Opus 5.5), in under a minute. [Open the board](https://whimsical.com/71mh2zBrYnkdN8cmKuVNzg)

### OAuth 2.0 authorization code flow, from the RFC

[![A sequence diagram of the OAuth 2.0 authorization code flow between the resource owner, the browser, the client and the authorization server: the redirect to the authorization endpoint, the owner signing in and granting access, the redirect back with a code, the client posting the code to the token endpoint and receiving an access token, with break frames for each error](examples/sequence-diagram/oauth-rfc.png)](https://whimsical.com/9q1NENiAyuQ6MNGHaWR1jS)

Section 4.1 of RFC 6749 drawn as the spec lays it out, steps A to E: the browser sent to the authorization server, the owner granting access, the code coming back, and the client exchanging it for a token. Every error the spec defines is an early exit, and notes carry its advice on state and the code's lifetime.

```text
Draw a sequence diagram of the OAuth 2.0 authorization code flow, from section 4.1 of RFC 6749: https://datatracker.ietf.org/doc/html/rfc6749#section-4.1
```

Made from [RFC 6749, section 4.1](https://datatracker.ietf.org/doc/html/rfc6749#section-4.1) with Claude Code (Opus 5.5), in about 2 minutes. [Open the board](https://whimsical.com/9q1NENiAyuQ6MNGHaWR1jS)

### Stripe webhook handler in an open-source Next.js app

[![A sequence diagram of a Stripe webhook in a Next.js app: Stripe posts to the webhook route, which verifies the signature and stops on errors, then in alternative frames per event type finds the user in Supabase, retrieves the subscription from the Stripe API, saves it, updates billing details, upserts products and prices with a retry loop, or deletes them, and answers 200](examples/sequence-diagram/stripe-webhook.png)](https://whimsical.com/QXjJLm8yUoEbbFwaJviYS8)

Vercel's subscription starter, followed from its webhook route: the signature check, then a branch per Stripe event, saving subscriptions and billing details to Supabase, calling the Stripe API back, and retrying a price that arrives before its product, up to three times.

```text
Draw a sequence diagram of what happens when Stripe sends a webhook to the app in nextjs-subscription-payments/
```

Made from [vercel/nextjs-subscription-payments](https://github.com/vercel/nextjs-subscription-payments/tree/bdd0813206e47e6b218d42f15a7976c8a0d3c3eb) at commit `bdd0813` with Claude Code (Opus 5.5), in about 1 minute. [Open the board](https://whimsical.com/QXjJLm8yUoEbbFwaJviYS8)

### A process between teams, from a written doc

[![A sequence diagram of a refund process between the customer, support, a billing tool, the billing team and a payment provider: the customer asks for a refund, support looks up the order, then within 30 days billing sends the refund and support emails the customer, and after 30 days support offers store credit, which billing adds if the customer accepts](examples/sequence-diagram/refund-doc.png)](https://whimsical.com/8QboG1HUZPsZx132pRPk8A)

A one-page refund policy becomes the messages between the customer, support, the billing team, its tool and the payment provider: a refund within 30 days, store credit after. The agent named what the doc leaves open, like who tells billing to add the credit.

```text
Draw a sequence diagram of the refund process described in refunds.md
```

Made from [refunds.md, a fictional process doc](examples/sequence-diagram/refunds.md) with Claude Code (Opus 5.5), in under a minute. [Open the board](https://whimsical.com/8QboG1HUZPsZx132pRPk8A)

<!-- End of the examples written by dev/examples.py. -->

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

This is a new project, written mostly by coding agents. The examples above were made in Claude Code
(Opus 5.5), from code, an open-source app, an RFC and a written process, each in one to two and a
half minutes. Not yet tried in Codex or other agents. If something breaks, please
[open an issue](https://github.com/WhimsicalCode/skills/issues/new/choose).

## Questions

### Can AI generate a sequence diagram from code?

Yes. Sequence Diagram has an AI agent such as Claude Code, Cursor or Codex follow a route, a
handler or a job through the files it touches, across services, databases, queues and outside
APIs, and draw every call and reply in order on an editable Whimsical board.

### Can it draw a sequence diagram from documentation or an RFC?

Yes. Give Sequence Diagram a design doc, a README, an API's docs or a spec like an OAuth RFC, and
it draws the flow the text describes, with each message from the part of the document it comes
from. A Mermaid sequence diagram goes on the board as it is, as an editable diagram.

### Does it show branches, loops and retries?

Yes. Sequence Diagram draws what happens only sometimes, again and again, at the same time or
stops the flow early as frames around the messages (`alt`, `opt`, `loop`, `par`, `break`), so a
retry, a refusal or a parallel step reads at a glance.

### Can I use it in ChatGPT or Claude?

Yes. In Claude, upload the skill's zip and connect Whimsical, then paste the code, the doc or the
conversation. In ChatGPT, connect the Whimsical app and ask it to follow the skill's steps for
agents without scripts, as the ChatGPT tab under Install shows, then paste a doc or a
conversation. To follow a flow through your code, use an agent that can read your repository,
such as Claude Code, Cursor or Codex.

### Will my tokens or keys end up on the board?

No. Sequence Diagram writes what a value is (`Bearer <token>`, "the customer's email"), never the
value, and its script refuses a diagram that holds anything that looks like a token, a key, a
password or a card number before it reaches Whimsical.

### How is it different from a flowchart?

A sequence diagram shows the messages between people or systems in the order they're sent, with
a column per participant. Code to Flowchart charts the logic inside one function, and Process Map
charts who does what in a process people follow. Sequence Diagram is the one for requests, API
calls and protocols.

### Can I edit the diagram afterwards?

Yes. The diagram is a regular Whimsical sequence diagram, so you can rename participants, move
and reword messages, or ask your agent to change it. Run the skill again after the code changes
to draw a new version.

### What does Sequence Diagram cost?

The skill is free and open source (MIT). It needs a Whimsical account, connected through the
Whimsical MCP; the Free plan works, within its limits on new board objects. Your agent's own plan
covers its usage.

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
