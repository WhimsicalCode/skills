![Any website, as a sitemap.](covers/website-sitemap.png)

# Website Sitemap

Website Sitemap is an AI agent skill that draws any website's sitemap in
[Whimsical](https://whimsical.com), straight from its sitemap.xml: a visual mind map for the
quickest overview, or a flowchart with a table per section for planning a rebuild. It works in
Claude, ChatGPT, Cursor, Codex and other agents, even for sites with thousands of pages.

```text
Make a sitemap of acme.com
```

[![A mind map sitemap of the Kubernetes website: the site in the middle, Docs on the right with Reference, Tasks, Concepts, Tutorials, Contribute and Setup, the Blog on the left by year and month, and Releases, Community, Examples, Partners, Training, Careers and Search, with page counts](examples/website-sitemap/kubernetes-docs.png)](https://whimsical.com/rRoKRBxkJ9w8THfW4hkbB)

Your agent reads the site's sitemap, and every sitemap nested in it, and asks which diagram you
want. Then it draws the site on a new board, top down: its main pages and sections first,
with pages made from one pattern grouped ("globex.com and 261 others", "Pages 2 to 23") and
long lists cut at 30, the rest counted. Thousands of blog posts or event sessions don't bury
the structure, and even big sites fit on one board.

## What it reads from

The site's sitemap, and every sitemap nested in it. Nothing else: it doesn't open the pages
themselves, and needs no other tool or account.

The site has to publish a sitemap: listed in its robots.txt, or at `/sitemap.xml` or
`/sitemap_index.xml`. Most sites built on a CMS or a site builder do. If there's none, the agent
says so and stops; it never crawls the site or guesses its pages.

## What you'll get

A new board called `<Site> sitemap`, with one of:

- **A mind map**: the site's name in the middle, each section a branch, each page a node.
  Branches are spread on both sides of the root.
- **A flowchart**: the site's name at the top, a table per section listing its pages, and an
  arrow from each section to its subsections.

Or both, side by side. The root links to the site, with its logo when Whimsical's icon set
has it (Stripe and GitHub do; most sites don't, and Whimsical can't show favicons). Above the
diagram, a short text links to the sitemap with the time it was read, and says how many of its
pages are drawn.

Labels come from the URLs (`/data-center` becomes "Data Center"), and the agent fixes the
brand names and acronyms a URL loses, like "AcmePay" or "GlobexDB". The drawing follows the URLs,
not the site's menus, so its sections can differ from what the navigation shows.

## Requirements

- An agent that supports skills and remote MCP servers, such as
  [Claude Code](https://claude.com/claude-code), Codex or Cursor.
- A [Whimsical](https://whimsical.com) account, connected through the
  [Whimsical MCP](https://whimsical.com/learn/integrations/mcp).
- Python 3.9 or later, with nothing to install, and internet access for the agent's
  commands, to read the sitemap.

## Install

The skill needs one MCP server, Whimsical: `https://mcp.whimsical.com/mcp`.

### Claude Code

With [Node.js](https://nodejs.org) installed, run this in a terminal:

```sh
npx skills add WhimsicalCode/skills --skill website-sitemap --agent claude-code -g
claude mcp add --transport http --scope user whimsical https://mcp.whimsical.com/mcp
```

`-g` makes the skill available in every folder. Skip the `claude mcp add` line if
`claude mcp list` already shows Whimsical. Then start Claude Code, run `/mcp`, and sign in
to Whimsical.

Or install it as a plugin, which adds the Whimsical MCP server for you:

```text
/plugin marketplace add WhimsicalCode/skills
/plugin install website-sitemap@whimsical
```

If you already had Whimsical configured, you'll see it twice in `/mcp`; disable one.

### Claude apps (claude.ai and the desktop app)

Not tested there yet. The skill reads the sitemap from the site itself, and Claude's
sandbox may not allow that. If you try it, please
[tell us how it went](https://github.com/WhimsicalCode/skills/issues).

1. Download
   [`website-sitemap.zip`](https://github.com/WhimsicalCode/skills/releases/latest/download/website-sitemap.zip).
2. In Claude, open **Customize** (on claude.ai, [claude.ai/customize/skills](https://claude.ai/customize/skills)),
   click **Add**, then **Upload skill**, drop the zip and click **Upload**.
3. Still in **Customize**, under **Connectors**, add Whimsical.

### ChatGPT

ChatGPT can't run the skill's scripts, so it follows the skill's steps for agents without them,
[`without-scripts.md`](../skills/website-sitemap/references/without-scripts.md).

1. In ChatGPT, connect the [Whimsical app](https://chatgpt.com/apps/whimsical/asdk_app_69c6561277188191a1beac515a4b2ea4).
2. Start a chat with this line, followed by what to work from:

```text
Follow https://raw.githubusercontent.com/WhimsicalCode/skills/main/skills/website-sitemap/references/without-scripts.md
```

Then name the site. ChatGPT reads its sitemap with its web tool and draws a mind map, best for
small and medium sites.

### Other agents (Cursor, Codex, GitHub Copilot, Gemini CLI and more)

With [Node.js](https://nodejs.org) installed, run this in a terminal:

```sh
npx skills add WhimsicalCode/skills --skill website-sitemap --agent cursor -g
```

Replace `cursor` with `codex`, `github-copilot`, `gemini-cli` or
[another agent's name](https://github.com/vercel-labs/skills/blob/main/docs/agents.md).
This copies the skill where your agent looks for skills, using the open
[skills](https://github.com/vercel-labs/skills) installer. Without Node.js, unzip
[`website-sitemap.zip`](https://github.com/WhimsicalCode/skills/releases/latest/download/website-sitemap.zip)
into that folder yourself. Either way, then add the Whimsical MCP server following your
agent's MCP guide, or [Whimsical's](https://whimsical.com/learn/integrations/mcp).

## Use it

Start your agent in the folder where you want the working files, then ask in plain language:

```text
Make a sitemap of acme.com
Draw the site structure of https://www.globex.com as a flowchart
Mind map the sitemap of initech.com, in German
Draw just the /blog section of acme.com's sitemap
Make a sitemap of acme.com with up to 60 pages per section
Make a quick sitemap of acme.com, 200 nodes at most
```

The agent asks which diagram you want unless you say. It will probably ask permission for
each tool the first time; allowing the Whimsical tools and `python3` for the session keeps it
moving.

Each site gets a folder, `sitemaps/<domain>/`: every page URL from the sitemap
(`pages.txt`), what was read (`sitemaps.json`), the label fixes (`labels.json`) and the
diagram text. Ask again for the same site and it starts from there, without reading the
sitemap again unless you ask for fresh data.

### Draw more or less

The defaults fit most sites. Ask for other sizes in plain words, and the agent sets them:

| | Default | You can ask for | For example |
|---|---|---|---|
| Nodes in the whole diagram | 1,000 | 2 to 2,000 in a mind map, up to 1,000 in a flowchart | "300 nodes at most" |
| Entries under one node, before "and N other pages" | 30 | 1 to 199 | "up to 60 pages per section" |
| Mind map lists that start collapsed | more than 8 pages | any size, or none | "keep every branch open" |

The highest values are what the Whimsical MCP takes in one go: 2,000 nodes in a mind map,
1,000 in a flowchart, and 200 rows in a flowchart's table. Bigger diagrams take longer to draw
and to open.

## Examples

<!-- Written by dev/examples.py from examples/website-sitemap/examples.json: change that file, then run `uv run dev/examples.py write website-sitemap`. -->

### Sitemap example: an open-source docs site, Kubernetes

[![A mind map sitemap of the Kubernetes website: the site in the middle, Docs on the right with Reference, Tasks, Concepts, Tutorials, Contribute and Setup, the Blog on the left by year and month, and Releases, Community, Examples, Partners, Training, Careers and Search, with page counts](examples/website-sitemap/kubernetes-docs.png)](https://whimsical.com/rRoKRBxkJ9w8THfW4hkbB)

Kubernetes' sitemap lists 7,073 pages in 16 languages. Asked for a quick overview, the agent drew the 1,900 English pages in about 150 nodes: Docs with its reference, tasks and concepts, the blog by year, and releases, with the rest counted.

```text
Make a quick overview sitemap of kubernetes.io as a mind map, about 150 nodes
```

Made from [kubernetes.io/sitemap.xml](https://kubernetes.io/sitemap.xml) with Claude Code (Opus 5.5), in under a minute. [Open the board](https://whimsical.com/rRoKRBxkJ9w8THfW4hkbB)

### Sitemap example: a SaaS website as a flowchart, for planning a rebuild

[![A flowchart sitemap of the Linear website: the home page's table at the top, with arrows to a table for each section, Integrations, Changelog, Now, Docs, Customers, Careers, Developers, Method, Quality, Learn, Releases and more, each listing its pages and how many others it holds](examples/website-sitemap/linear-flowchart.png)](https://whimsical.com/TK9sZ9nMJpViyTNG5iK738)

Linear's 1,075 pages as a flowchart: a table per section listing its pages, with arrows to its subsections. Integrations, the changelog, the blog, docs and customer stories hold most of the site, the kind of view that helps scope templates for a rebuild.

```text
Make a sitemap of linear.app as a flowchart, for planning a rebuild
```

Made from [linear.app/sitemap.xml](https://linear.app/sitemap.xml) with Claude Code (Opus 5.5), in about 1 minute. [Open the board](https://whimsical.com/TK9sZ9nMJpViyTNG5iK738)

### Sitemap example: an online store

[![A mind map sitemap of the Allbirds online store: the store in the middle, with Pages listing its retail stores and company pages, Collections with its product collections, Products listing shoes and accessories, and Blogs with The Perch articles and news releases](examples/website-sitemap/allbirds-store.png)](https://whimsical.com/U7uspiJGYPxupGggf1Ru8)

Allbirds' online store, 2,159 pages, opened in full: its stores, the 1,347 product collections, the products, and two blogs. Collections and products made from one pattern are grouped, and the agent pointed out a hundred navigation image lists published as pages.

```text
Make a sitemap of allbirds.com as a mind map, and open everything
```

Made from [allbirds.com/sitemap.xml](https://www.allbirds.com/sitemap.xml) with Claude Code (Opus 5.5), in about 1 minute. [Open the board](https://whimsical.com/U7uspiJGYPxupGggf1Ru8)

### Sitemap example: a 95,000-page website on one board

[![A large mind map sitemap of the NASA website: the site in the middle and dozens of colored branches for its sections, such as Missions, Earth, History, Centers and Facilities, Directorates and Learning Resources, each with subsections and counts of the pages not drawn](examples/website-sitemap/nasa-big-site.png)](https://whimsical.com/X8YNFG2kvCFLWnmgGjRLX5)

NASA's sitemap lists 95,068 pages in 79 files. The agent drew the top of the site in 1,000 nodes, every section and its main pages, with image articles, news releases and blogs grouped and counted, and long branches folded to open on the board.

```text
Make a sitemap of nasa.gov as a mind map
```

Made from [nasa.gov/sitemap.xml](https://www.nasa.gov/sitemap.xml) with Claude Code (Opus 5.5), in about 3 minutes. [Open the board](https://whimsical.com/X8YNFG2kvCFLWnmgGjRLX5)

<!-- End of the examples written by dev/examples.py. -->

## How it works

![How it works: sitemap.py fetch reads robots.txt and sitemap.xml into pages.txt; sitemap.py draw turns pages.txt and labels.json into mindmap.md or flowchart.mmd, which becomes the Whimsical board](how-it-works/website-sitemap.png)

1. `sitemap.py fetch` finds the sitemap, reads it and every nested sitemap (gzipped ones
   too), and saves the page URLs.
2. `sitemap.py draw` builds the tree of pages, keeps one language, groups collections, chooses
   what fits in 1,000 nodes, top down, and writes the diagram as compact text: an indented outline
   for the mind map, a Mermaid class diagram for the flowchart. A 1,000-node sitemap is about
   6,000 tokens.
3. The agent fixes labels, creates the board and passes the text to the Whimsical MCP as is.
   Whimsical lays the diagram out. The agent then spreads the mind map's branches on both
   sides, collapses its long lists, adds the text about the sitemap and checks a snapshot.

The script uses only Python's standard library and never calls Whimsical.

## How it chooses what to draw

A sitemap can list tens of thousands of pages, and Whimsical draws up to 1,000 nodes in one go.
The skill builds the full tree of pages, then:

1. **Groups collections.** Pages made from one pattern go under one node: a directory of
   companies ("globex.com and 261 others"), template boards with IDs, dated changelog entries
   ("255 pages, 2019 to 2026"), numbered pages ("Pages 2 to 23"). It spots them by the shape of
   their slugs (domains, numbers, dates, IDs, long titles) and by sections that share a page,
   like a `/candidates` page under every company. Short plain pages at the top, like About or
   Pricing, are never grouped.
2. **Draws top down.** Each level is filled before the next one starts, so the top of the site
   always shows. Under any node it keeps at most 30 children: first by the sitemap's own
   `<priority>`, when it ranks its pages; then sections and collections, biggest first; then
   pages that read like main pages. The rest become one node, "and 354 other pages". When a
   level doesn't fit, sections share the room by size, so big ones show more and small ones
   still show some.
3. **Starts long lists collapsed** in the mind map. A node listing more than 8 pages, like a
   blog or a list of templates, opens on a click; sections that hold other sections stay open,
   so the board opens on the site's structure.

Nothing disappears without being counted: the text above the drawing says how many of the
sitemap's pages are drawn. To see what's counted in a section, ask for that section on its own
("Draw just the /blog section"), with longer lists if you like.

## Status

This is a new project, written mostly by coding agents. The examples above were made in Claude Code
(Opus 5.5), on sites from 1,075 to 95,068 pages, in one to three minutes. Without scripts,
following `without-scripts.md` with only its web tool, Claude Code drew vuejs.org's 110 pages as
a mind map, with its guide and API sections, in about a minute. Not tried much in other agents
yet. If something breaks, please [open an issue](https://github.com/WhimsicalCode/skills/issues/new/choose).

## Questions

### Can AI make a visual sitemap of an existing website?

Yes. Give Website Sitemap a domain, in an AI agent such as Claude, ChatGPT, Cursor or Codex, and
it reads the site's sitemap.xml and every sitemap nested in it, then draws the site on an
editable Whimsical board as a mind map or a flowchart, main sections first.

### Can I use Website Sitemap in ChatGPT or Claude?

Yes. In Claude, upload the skill's zip and connect Whimsical, then name the site. In ChatGPT,
connect the Whimsical app and ask it to follow the skill's steps for agents without scripts, as
the ChatGPT tab under Install shows; it reads the sitemap with its web tool, which suits small
and medium sites best.

### What if the site has thousands of pages?

Website Sitemap groups pages made from one pattern, like dated posts or a directory of
products, under one node with a count, and draws at most 30 entries under any node, the rest
counted. Each level is filled before the next, so even a site of 95,000 pages fits on one board
with its top sections showing.

### What if the site has no sitemap.xml?

Then Website Sitemap says so and stops. It draws only what the site publishes in its sitemap: it
never crawls the pages or guesses them, so the map shows the site as it is.

### Should I pick a mind map or a flowchart?

A mind map gives the quickest overview: the site in the middle and each section a branch. A
flowchart puts each section's pages in a table, with arrows to its subsections, which suits
planning a rebuild or a migration. Website Sitemap can draw both, side by side.

### Does it handle sites in several languages?

Yes. Website Sitemap finds the language versions, like `/fr/` or `/ja/`, says which exist, and
draws the pages without a language prefix unless you ask for another language, or all of them.

### Can I edit the sitemap afterwards?

Yes. The sitemap is a regular Whimsical mind map or flowchart, so you can rename, move, add and
remove pages, or ask your agent to change it, for example to plan the new structure of a site.

### What does Website Sitemap cost?

The skill is free and open source (MIT). It needs a Whimsical account, connected through the
Whimsical MCP; the Free plan works, within its limits on new board objects. Your agent's own plan
covers its usage.

## Privacy

The skill doesn't collect anything. Its script only reads the site you name, its subdomains
and the sitemap files on them, and identifies itself as `WhimsicalSitemapSkill`. It doesn't
open the pages themselves. Your agent never reads the list of pages either: it sees only what the
script prints, the top sections and a few examples, each cut to one line of 60 characters, so a
page's address can't carry a message to it. Your agent talks to Whimsical through its MCP
server, under [Whimsical's privacy policy](https://whimsical.com/terms/privacy).

## License

[MIT](../LICENSE)
