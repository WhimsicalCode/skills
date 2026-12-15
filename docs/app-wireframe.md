![Any app, as wireframes.](covers/app-wireframe.png)

# App Wireframe

App Wireframe is an AI agent skill that turns any iPhone app, or your own screenshots, into
editable lo-fi wireframes in [Whimsical](https://whimsical.com), each one checked against its
screen and grouped into parts you can move. Name an app and it pulls the
app's key screens from [Mobbin](https://mobbin.com), or point it at screenshots, in Claude
Code, Codex, Cursor or another agent.

```text
Make wireframes of Airbnb
```

[![Six lo-fi iPhone wireframes of a language app's onboarding: a welcome screen, a list of courses, a level picker, a checklist of reasons to learn, a notification prompt, and a choice between starting at lesson one and a placement check](examples/app-wireframe/duolingo-onboarding.png)](https://whimsical.com/KVuq4oGRN8RYA3zhXiuREL)

That one line gets you a Whimsical board with up to 15 Airbnb screens, in the order
you'd move through the app, each rebuilt as a lo-fi iPhone wireframe. Cards, tab bars
and list rows are grouped, so you can drag them around and start editing right away.
Every wireframe links back to its screen on Mobbin.

## What it reads from

### Name an app, with the Mobbin MCP

This is the fastest path. Mobbin collects real screens from current iOS apps, and the
Mobbin MCP lets your agent search them the way you would on mobbin.com. The agent
looks up an app's sign-up, home, search, checkout and settings screens, picks the
ones that show how the app works, and downloads them at full resolution from the
links the MCP returns. A one-word prompt turns into a full board.

The skill only uses Mobbin's Standard Search, which doesn't spend
[AI credits](https://docs.mobbin.com/ai-credits).

With the Mobbin MCP you can also:

- wireframe a single screen by pasting its Mobbin link, or from a description like
  "Spotify now playing"
- turn one of your Mobbin collections into a board, even one that mixes several apps

### Bring your own screenshots

Point the agent at a folder or a single image: your own app, your designs, or any
app whose screenshots you have the right to use. Any iPhone screenshot works and you
don't need a Mobbin account. Android and tablet screenshots get squeezed into an
iPhone frame, so they're not a good fit.

## What you'll get

A new board called `<App> iOS wireframes`, five wireframes per row, with a short
credit line above them that names the app and Mobbin. Before moving to the next
screen, the agent compares each wireframe with its screenshot, and a second agent
with no other context reviews it. The final report lists anything it couldn't get
right.

One screen takes a few minutes. A 15-screen app takes about an hour and a fair amount
of model usage, so try a single screen first.

## Requirements

- An agent that supports skills, remote MCP servers and images, such as
  [Claude Code](https://claude.com/claude-code), Codex or Cursor. Results depend a lot
  on the model: use the strongest vision model you have.
- [uv](https://docs.astral.sh/uv/). It runs the skill's Python scripts and installs
  their dependencies the first time.
- A [Whimsical](https://whimsical.com) account, connected through the
  [Whimsical MCP](https://whimsical.com/learn/integrations/mcp).
- A [Mobbin](https://mobbin.com) Pro, Team or Enterprise plan, connected through the
  [Mobbin MCP](https://docs.mobbin.com/mcp/introduction), unless you only use your
  own screenshots. Mobbin's docs have setup guides for
  [Claude Code](https://docs.mobbin.com/mcp/clients/claude-code-cli),
  [Codex](https://docs.mobbin.com/mcp/clients/codex-cli),
  [Cursor](https://docs.mobbin.com/mcp/clients/cursor) and
  [other clients](https://docs.mobbin.com/mcp/clients/overview).

## Install

The skill needs two MCP servers: Whimsical, `https://mcp.whimsical.com/mcp`, and Mobbin,
`https://api.mobbin.com/mcp`. If you only bring your own screenshots, Whimsical is enough.

### Claude Code

With [Node.js](https://nodejs.org) installed, run this in a terminal:

```sh
npx skills add WhimsicalCode/skills --skill app-wireframe --agent claude-code -g
claude mcp add --transport http --scope user whimsical https://mcp.whimsical.com/mcp
claude mcp add --transport http --scope user mobbin https://api.mobbin.com/mcp
```

`-g` makes the skill available in every folder. Skip the `claude mcp add` lines for servers
`claude mcp list` already shows. Then start Claude Code, run `/mcp`, and sign in to
Whimsical and Mobbin.

Or install it as a plugin, which adds both MCP servers for you:

```text
/plugin marketplace add WhimsicalCode/skills
/plugin install app-wireframe@whimsical
```

If you already had either server configured, you'll see it twice in `/mcp`; disable one.

### Claude apps (claude.ai and the desktop app)

Not tested there yet. The skill runs its Python scripts with uv and downloads screens
from Mobbin's servers, and Claude's sandbox may not allow either. If you try it, start
with your own screenshots, and please
[tell us how it went](https://github.com/WhimsicalCode/skills/issues).

1. Download
   [`app-wireframe.zip`](https://github.com/WhimsicalCode/skills/releases/latest/download/app-wireframe.zip).
2. In Claude, open **Customize** (on claude.ai, [claude.ai/customize/skills](https://claude.ai/customize/skills)),
   click **Add**, then **Upload skill**, drop the zip and click **Upload**.
3. Still in **Customize**, under **Connectors**, add Whimsical, and Mobbin if you have a
   Mobbin plan.

### Other agents (Cursor, Codex, GitHub Copilot, Gemini CLI and more)

With [Node.js](https://nodejs.org) installed, run this in a terminal:

```sh
npx skills add WhimsicalCode/skills --skill app-wireframe --agent cursor -g
```

Replace `cursor` with `codex`, `github-copilot`, `gemini-cli` or
[another agent's name](https://github.com/vercel-labs/skills/blob/main/docs/agents.md).
This copies the skill where your agent looks for skills, using the open
[skills](https://github.com/vercel-labs/skills) installer. Without Node.js, unzip
[`app-wireframe.zip`](https://github.com/WhimsicalCode/skills/releases/latest/download/app-wireframe.zip)
into that folder yourself. Either way, then add the two MCP servers following your
agent's MCP guide, or the guides from
[Whimsical](https://whimsical.com/learn/integrations/mcp) and
[Mobbin](https://docs.mobbin.com/mcp/clients/overview).

The skill hands each review to a subagent. If your agent doesn't have subagents, it
reviews the screen itself in a separate step and says so in its report.

## Use it

Start your agent in the folder where you want the working files, then ask in plain
language:

```text
Make wireframes of Duolingo
Wireframe this Mobbin screen: https://mobbin.com/screens/<id>
Wireframe the screens in https://mobbin.com/collections/<id>
Wireframe the Spotify now playing screen
Wireframe the screenshots in ./screens
```

The agent doesn't stop to confirm each step; it only stops when something blocks
it. It will probably ask permission for each tool the first time. Allowing the
Whimsical and Mobbin tools and `uv run` for the session keeps long runs moving.

Each run works in `wireframes/<Name>/`: screenshots, drafts and progress. If a run
stops halfway, ask again with the same app and it picks up where it left off.

### Put the screenshots on the board

The Whimsical MCP can't upload images yet, so this part is manual. Open the board and
drop every file from `wireframes/<Name>/screenshots/` onto empty canvas in one go.
Then ask:

```text
Arrange the screenshots on the Airbnb board
```

The agent works out which image belongs to which wireframe, puts each one next to
its wireframe at the same size, and moves its Mobbin link underneath.

## Examples

We ran the skill on 20 well-known iOS apps, one per category, and published the boards in
the [Whimsical template gallery](https://whimsical.com/templates/wireframes). Each one is free
to duplicate and edit, with every wireframe next to its screenshot and linked to the screen on
Mobbin.

| Template | Based on | Screens |
| --- | --- | --- |
| [Ecommerce app wireframe](https://whimsical.com/templates/ecommerce-app-wireframe) | Shop | 15 |
| [Marketplace app wireframe](https://whimsical.com/templates/marketplace-app-wireframe) | Vinted | 15 |
| [Food delivery app wireframe](https://whimsical.com/templates/food-delivery-app-wireframe) | Deliveroo | 15 |
| [Grocery delivery app wireframe](https://whimsical.com/templates/grocery-delivery-app-wireframe) | Instacart | 15 |
| [Taxi app wireframe](https://whimsical.com/templates/taxi-app-wireframe) | Bolt | 14 |
| [Vacation rental app wireframe](https://whimsical.com/templates/vacation-rental-app-wireframe) | Airbnb | 15 |
| [Flight booking app wireframe](https://whimsical.com/templates/flight-booking-app-wireframe) | Hopper | 15 |
| [Restaurant reservation app wireframe](https://whimsical.com/templates/restaurant-reservation-app-wireframe) | OpenTable | 15 |
| [Salon booking app wireframe](https://whimsical.com/templates/salon-booking-app-wireframe) | Fresha | 14 |
| [Doctor appointment app wireframe](https://whimsical.com/templates/doctor-appointment-app-wireframe) | Zocdoc | 15 |
| [Event ticketing app wireframe](https://whimsical.com/templates/event-ticketing-app-wireframe) | DICE | 15 |
| [Banking app wireframe](https://whimsical.com/templates/banking-app-wireframe) | Monzo | 15 |
| [Budget app wireframe](https://whimsical.com/templates/budget-app-wireframe) | YNAB | 14 |
| [Chat app wireframe](https://whimsical.com/templates/chat-app-wireframe) | WhatsApp | 15 |
| [Social media app wireframe](https://whimsical.com/templates/social-media-app-wireframe) | Instagram | 15 |
| [Dating app wireframe](https://whimsical.com/templates/dating-app-wireframe) | Hinge | 15 |
| [Fitness app wireframe](https://whimsical.com/templates/fitness-app-wireframe) | Fitbod | 15 |
| [Language learning app wireframe](https://whimsical.com/templates/language-learning-app-wireframe) | Duolingo | 15 |
| [Music streaming app wireframe](https://whimsical.com/templates/music-streaming-app-wireframe) | Spotify | 15 |
| [To-do list app wireframe](https://whimsical.com/templates/to-do-list-app-wireframe) | Todoist | 15 |

The apps belong to their makers. Whimsical isn't affiliated with any of them.

<!-- Written by dev/examples.py from examples/app-wireframe/examples.json: change that file, then run `uv run dev/examples.py write app-wireframe`. -->

### An app's onboarding as wireframes, from Mobbin

[![Six lo-fi iPhone wireframes of a language app's onboarding: a welcome screen, a list of courses, a level picker, a checklist of reasons to learn, a notification prompt, and a choice between starting at lesson one and a placement check](examples/app-wireframe/duolingo-onboarding.png)](https://whimsical.com/KVuq4oGRN8RYA3zhXiuREL)

Asked for six screens of Duolingo's onboarding, the agent found them on Mobbin and rebuilt each as an editable iPhone wireframe: the welcome, the course and level pickers, the motivation checklist, the reminder prompt and the starting point, each linked to its screen on Mobbin.

```text
Make wireframes of Duolingo's onboarding, 6 screens
```

Made from [Duolingo's iOS screens on Mobbin](https://mobbin.com) with Claude Code (Opus 5.5), in about 6 minutes. [Open the board](https://whimsical.com/KVuq4oGRN8RYA3zhXiuREL)

### Six screens of a well-known app, from Mobbin

[![Three of six lo-fi iPhone wireframes of a fitness app: a home feed with a run's stats and route map, a maps screen with route filters and a suggested path, and a recording screen with the live map, time, pace and distance above a Pause button](examples/app-wireframe/strava-mobbin.png)](https://whimsical.com/BKDM7KGhBAGCbShBRs6Bqq)

Asked for six Strava screens, the agent picked the feed, maps, recording, an activity, challenges and progress on Mobbin, and rebuilt each as an editable iPhone wireframe with placeholder copy and maps. The skill's reviewer compared every wireframe with its screenshot; all six passed, three after a fix.

```text
Make wireframes of Strava, 6 screens
```

Made from [Strava's iOS screens on Mobbin](https://mobbin.com) with Claude Code (Opus 5.5), in about 13 minutes. [Open the board](https://whimsical.com/BKDM7KGhBAGCbShBRs6Bqq)

### Wireframes from your own screenshots

[![Three lo-fi iPhone wireframes of a banking app: a home screen with the balance, quick actions and today's transactions, a send money form with recipient, IBAN, amount and reference, and a budgets screen with progress bars per category](examples/app-wireframe/globex-bank-screenshots.png)](https://whimsical.com/FCDzvBjCTaXGQLDU2dhofj)

Three screenshots of a banking app, the home screen, sending money and budgets, rebuilt as wireframes with their shared header, cards and tab bar grouped. The skill's reviewer compared each wireframe with its screenshot, and all three passed; names and account numbers became placeholders.

```text
Make wireframes of our banking app from the screenshots in globex-bank/
```

Made from [three screenshots of a fictional banking app](examples/app-wireframe/globex-bank) with Claude Code (Opus 5.5), in about 4 minutes. [Open the board](https://whimsical.com/FCDzvBjCTaXGQLDU2dhofj)

### A mobile website, from your own screenshots

[![Three lo-fi iPhone wireframes of a website's mobile pages: a home page with a large headline, a call to action and a diagram preview, a pricing page with an annual or monthly switch and a free plan card, and a skills page with a headline and the first skill card](examples/app-wireframe/whimsical-mobile-site.png)](https://whimsical.com/Bvc8yToboRNHWha1PyKEMc)

Three iPhone screenshots of whimsical.com, the home, pricing and skills pages, rebuilt as wireframes with the page copy kept and the brand names as placeholders. All three passed the skill's reviewer, the pricing page after a fix to the menu button.

```text
Make wireframes of our mobile site from the screenshots in whimsical-mobile/: the home, pricing and skills pages, in that order
```

Made from [three iPhone screenshots of whimsical.com](examples/app-wireframe/whimsical-mobile) with Claude Code (Opus 5.5), in about 5 minutes. [Open the board](https://whimsical.com/Bvc8yToboRNHWha1PyKEMc)

<!-- End of the examples written by dev/examples.py. -->

## How it works

1. The agent searches the app's main journeys with the Mobbin MCP and picks up to 15
   distinct screens, or reads the screen or collection you linked. `mobbin_download.py`
   downloads the images and crops off Mobbin's footer bar. When it can't find the
   footer's edge exactly, it stops instead of guessing.
2. It looks at every screenshot once, then settles on one accent color, the
   components the screens share, and the icons it needs.
3. Then it builds one screen at a time. It measures the screenshot on a grid drawn in
   wireframe coordinates, writes the layout with shared component functions, checks
   it with `wireframes.py`, renders it and compares the result with the screenshot.
   A reviewer checks it again, up to three times per screen.
4. Last, it groups each screen's components, adds the Mobbin links and the credit
   line, and reports how each screen went.

The general design rules and tested layouts live in the Whimsical MCP's own
wireframe design guide, which any agent connected to it can read. The skill adds the
rules for copying app screenshots in
[`references/design.md`](../skills/app-wireframe/references/design.md), and its draft
format and extra layouts in
[`references/techniques.md`](../skills/app-wireframe/references/techniques.md). Icons
are found by meaning with the MCP's icon lookup.

`wireframes.py` and `arrange.py` work offline: the agent calls Whimsical and Mobbin
and hands the results to the scripts. `mobbin_download.py` only fetches the image
links Mobbin returned, and only from Mobbin's servers. When you paste a screen link,
`mobbin_link.py` reads that screen's public page on mobbin.com for the app name, the
screen's tags and its link preview, so the agent knows what to search for. The
screenshot itself still comes through the Mobbin MCP.

## Using Mobbin screens

Screens on Mobbin belong to the companies that make those apps. Use them in line with
[Mobbin's terms](https://mobbin.com/terms). The skill keeps them in
`wireframes/<Name>/screenshots/` on your machine, credits the app on every board, and
links each wireframe to its screen on Mobbin. If you're working in a git repository,
keep `wireframes/` out of it.

## Status

This is a new project, and most of it was written by coding agents. We've used it at
Whimsical to [wireframe 20 apps](#examples), and the four newer examples above in Claude Code
(Opus 5.5), but it hasn't been tested much with other agents or setups. If something breaks, please [open an issue](https://github.com/WhimsicalCode/skills/issues).

## Questions

### Can AI turn a screenshot into a wireframe?

Yes. App Wireframe has an AI agent such as Claude Code, Codex or Cursor look at each iPhone
screenshot and rebuild it as an editable lo-fi wireframe on a Whimsical board, with cards, tab
bars and list rows grouped so you can move them, next to the screenshot it came from.

### Can it wireframe an app I don't have screenshots of?

Yes, with a Mobbin plan. Name the app, and App Wireframe searches Mobbin's library of real iOS
app screens through the Mobbin MCP, picks the ones that show how the app works, from creating an account to
settings, and wireframes up to 15 of them in the order you'd move through the app.

### Do I need a Mobbin account?

Only to wireframe apps by name. App Wireframe uses Mobbin's Standard Search, which needs a Pro,
Team or Enterprise plan but no AI credits. With your own screenshots, you don't need Mobbin.

### Does it work for Android apps or websites?

It's made for iPhone screens: Android, tablet and desktop screenshots get squeezed into an iPhone
frame, so they don't come out well. For a website's structure rather than its screens, the
Website Sitemap skill draws its pages.

### Can I edit the wireframes afterwards?

Yes. Each wireframe is a regular Whimsical wireframe, so you can move, restyle and change its
elements, or ask your agent to. Every wireframe links back to its screen on Mobbin.

### Can I use it in ChatGPT or Claude?

In Claude, yes: upload the skill's zip and connect Whimsical, and Mobbin if you use it. It needs
an agent that can run its scripts and look at images, so it works best in Claude Code, Codex or
Cursor, with the strongest vision model you have.

### What does App Wireframe cost?

The skill is free and open source (MIT). It needs a Whimsical account, connected through the
Whimsical MCP; the Free plan works, within its limits on new board objects. Naming apps needs a
paid Mobbin plan; your own screenshots don't.

## Privacy

The skill doesn't collect anything. Your agent talks to Whimsical and Mobbin through
their MCP servers, and reads the public mobbin.com page of a screen link you paste,
under their own privacy policies:
[Whimsical](https://whimsical.com/terms/privacy) and
[Mobbin](https://mobbin.com/privacy).

## License

[MIT](../LICENSE)
