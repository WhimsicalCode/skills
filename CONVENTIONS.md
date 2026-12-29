# Conventions

The rules every skill in this repository follows, so they feel like one product and work in
as many agents as possible. `tests/repo/` checks the ones marked *(tested)*.

The core skills (`core-skills.txt`) are the Whimsical MCP's own, copied from the server by
`dev/sync_core_skills.py`. They follow the rules on the skill folder and its text, but have no
guide, cover, tests or marketplace entry, since Claude gets them from the Whimsical connector.

## The skill folder

- A skill is a standard [Agent Skills](https://agentskills.io) folder in `skills/<name>/`:
  `SKILL.md`, plus `references/`, `scripts/`, `examples/` or `assets/` as needed. Nothing
  else goes in it, since the whole folder is what users install and what the release zip
  holds. The guide for people goes in `docs/<name>.md`, the tests and a `README.md` for
  contributors in `tests/<name>/`.
- The folder name is the skill's `name`: lowercase words joined by hyphens *(tested)*.
- The frontmatter has `name` and `description`, and optionally `license`, `metadata` and
  `allowed-tools` *(tested)*. The description is what agents pick the skill by. Keep it
  short and in three parts: what the skill makes, what it reads from, then "Use when" with
  the phrases a user would actually type. At most 1,024 characters, without `<` or `>`
  *(tested)*.
- `SKILL.md` stays under 500 lines *(tested)*. Put detail in `references/` and say when to
  read it. Every file `SKILL.md` or a reference points to exists *(tested)*.

## Writing for the agent

- Write instructions, not documentation: what to do, in order, and how to tell it worked.
- Refer to the skill's own files as `<this skill's folder>/scripts/...`. Agents install
  skills in different places.
- Don't depend on one agent's features for an essential step. If a step uses something
  only some agents have, such as subagents, say what to do without it.
- Name MCP tools by what they do as well as by name, since tool names change.
- No em-dashes in skill text, guides or root documents *(tested)*. It keeps the agent's
  output plain.

## Scripts

- Scripts do the deterministic work: checking, measuring, laying out, keeping progress.
  The agent does the judging and calls the MCP servers, then hands results to the scripts.
  Scripts never call an MCP server.
- Python, standard library first. A script that needs a package declares it inline with a
  [`# /// script`](https://packaging.python.org/en/latest/specifications/inline-script-metadata/)
  block, so `uv run` installs it; a script imports nothing else *(tested)*. Prefer the
  standard library whenever it does the job: every dependency is something that can fail
  to install on a user's machine.
- Scripts only reach the network for hosts the skill's guide names, with timeouts, size
  limits and redirects kept to those hosts.
- Scripts fail loudly with a message the agent can act on, rather than guessing.
- Every script has tests in `tests/<name>/` that run offline.

## Working with Whimsical

- Build on a new board unless the user names an existing one, and give it a clear title.
- Use only IDs that came from the Whimsical MCP. Never make one up.
- After writing to a board, read it back and check the result before moving on.
- Credit sources on the board, as app-wireframe does for Mobbin.

## Files and data

- Working files go in a folder named after the task, in the folder the agent was started
  in. A skill never writes outside it, never overwrites the user's files, and can pick up
  a run that stopped halfway.
- Nothing is collected. The skills send data only to the services the user connected.
- Examples, tests and issues use fictional companies and people, such as Acme, Globex and
  Initech, never real customer data.

## The guide

`docs/<name>.md` is for people using the skill, and for agents setting it up for them. Every
guide has these sections, in this order *(tested)*, so a reader who knows one knows them all:

1. The cover, the `# Title` and the intro, as [On whimsical.com](#on-whimsicalcom) says.
2. `## What it reads from`: every source, the main one first.
3. `## What you'll get`.
4. `## Requirements`: what's needed, as bullets; anything optional last, starting "Optional:".
5. `## Install`: it opens with "The skill needs" and the MCP servers from its `marketplace.json`
   entry, with their URLs *(tested)*, then says what's optional. Then the three tabs, with the
   same steps as every other guide but the skill's name and servers *(tested)*. A skill with a
   version for agents without scripts also has a ChatGPT tab, after the Claude apps one
   ([Without scripts](#without-scripts)).
6. `## Use it`: example prompts, then what the agent asks and where its files go.
7. `## Examples`: real runs of the skill, with their boards
   ([Examples and questions](#examples-and-questions)) *(tested)*.
8. `## How it works`: a flowchart image made with the Whimsical MCP, saved in
   `docs/how-it-works/<name>.png`, then the steps. No ASCII diagrams.
9. `## Status`: how new the skill is, and where it's been tried.
10. `## Questions`: what people using the skill ask, answered
    ([Examples and questions](#examples-and-questions)) *(tested)*.
11. `## Privacy`.
12. `## License`.

Sections only one skill needs (which skill to use, how a layout is chosen) go between these,
where they fit. Notes for contributors, such as the skill's files and how to test and try it,
go in `tests/<name>/README.md`, not in the guide. `tests/repo/not_migrated.txt` lists the skills
that don't have their examples and questions yet; a new skill comes with them.

A skill's `mcpServers` in `marketplace.json` lists only the servers its main use needs: the one
in the intro's prompt. A source it can read but doesn't need, like Linear for tech-tree, stays
out: the plugin would add it for everyone, and whimsical.com would show it as needed. The guide
covers it as optional.

## On whimsical.com

[whimsical.com/skills](https://whimsical.com/skills) lists every skill in the latest
release, built from this repository. Each skill's page shows:

- Its title, the guide's `# Title` line, which comes right after its cover: a guide starts
  with `![<headline>](covers/<name>.png)`, a blank line, then `# Title` *(tested)*. The title
  names what the skill makes in the words people use for it. When the skill's name isn't what
  people call that, add it: "Process Map and Swimlane Diagram". The skill's `name`, its folder,
  never changes.
- Its card description, the `description` in its `marketplace.json` entry.
- A summary, the guide's intro: everything before its first `##` heading. The intro starts
  with one paragraph saying what the skill does, then a ```` ```text ```` block with an
  example prompt *(tested)*, then whatever shows the result. The paragraph's first sentence
  says what the skill makes and from what ("an org chart from your HR tool's export"), so a
  reader knows at once whether it's what they need. Images and links in the intro
  can be relative; the site points them at GitHub.
- Its cover, `docs/covers/<name>.png`, made from `docs/covers/<name>.json` and
  `docs/covers/art/<name>.svg` *(tested)*.
  [docs/covers/README.md](docs/covers/README.md) explains how to make one.
- The MCP servers it connects to, from its `marketplace.json` entry.
- Its install steps, the guide's `## Install` section: the paragraph under the heading,
  then one tab per `### ` heading, named by the heading's text before any ` (` *(tested)*.
  Code blocks there get a copy button, so keep each one a set of commands to run as is.
- An example board: the intro's image links to the board of one of its examples, as
  `[![alt](image.png)](board URL)` *(tested)*.
- Its examples and questions, from `docs/examples/<name>/examples.json` and `## Questions`.

Keep the intro about what the skill does. Caveats, like how new the skill is, go in a
later section (`## Status`), so they stay in the guide but off the website.

The page's URL is `whimsical.com/skills/<name>`, so renaming a skill breaks its link.

Since the guide is also a page of whimsical.com, its title, intro, questions, examples and
images follow Whimsical's tone and look. We may rework them in a contributed skill before
releasing it.

## Examples and questions

Every skill shows what it makes with real runs, and answers what people ask before they try it.

**Examples.** Four or five, each a real run of the skill, kept as a board anyone can open.

- Each is something people actually ask for: start with the main kind of input, then one
  example for each other kind of input or output. No two of the same kind.
- Inputs are public or fictional, never customer or internal data: open-source repositories
  at a pinned commit, public docs, or made-up companies like Acme, Globex and Initech. Inputs
  that aren't public go in `docs/examples/<name>/`.
- Each board is in the Skills folder of Whimsical's own workspace, under the skill's name; is
  titled with what it shows; credits and links its source in its note, with a link to the
  skill; opens for anyone with the link, signed out; and holds no secrets, local paths
  or internal names.
- `docs/examples/<name>/examples.json` describes them, next to their images and inputs:

  ```json
  {"sample": "refund-thread.txt",
   "examples": [{
    "id": "refund-thread",
    "title": "Refunds from a Slack thread",
    "caption": "Two or three sentences for the reader: what it shows and what to notice.",
    "prompt": "Turn the Slack thread in refund-thread.txt into a process map of how refunds work",
    "input": {"name": "refund-thread.txt", "file": "refund-thread.txt"},
    "agent": "Claude Code", "model": "Opus 5.5", "minutes": 2,
    "board": "https://whimsical.com/...",
    "alt": "What the board shows, in plain words",
    "date": "2026-12-15"
   }]}
  ```

  `input` has a `url` for a public source, with a `commit` for a repository, or a `file` in the
  folder. `minutes` is optional. `sample` is for skills with a version without scripts
  ([below](#without-scripts)).
- `uv run dev/examples.py save <name> <id> <image>` saves a board's image (`fetch` with
  `image: true`) as `<id>.png`, on white and cropped. `uv run dev/examples.py write <name>`
  writes the guide's `## Examples` from the file; anything written by hand in that section
  stays above it. Never edit the written part by hand. `uv run dev/examples.py check` checks
  the file, the images and the guide agree *(tested)*.

**Questions.** `## Questions` has 6 to 8 questions people using the skill ask, from issues,
support and conversations *(tested)*. Each is a `###` heading in their words, ending with a
question mark; each answer is two or three plain sentences that make sense read on their own,
with the same facts as the rest of the guide. Most skills answer:

- whether it works in ChatGPT, the Claude apps or another agent, and how;
- what it reads, and what it needs;
- whether data leaves the user's machine, and where it goes;
- whether the result can be edited;
- one or two of its limits;
- how it differs from the closest other skill.

## Without scripts

Some agents can't run a skill's scripts: ChatGPT, and the Claude apps with code execution off.
A skill people would use from a chat, because it reads something they can paste or upload rather
than a repository, also has `references/without-scripts.md`: the same job, for an agent that
can't run code.

- It keeps `SKILL.md`'s rules for reading the source and for what goes on the board, and
  replaces each script with what the agent can write itself: the Mermaid or chart that
  Whimsical lays out, or a simpler drawing when the script places every item.
- `SKILL.md` says near its top: "If you can't run Python, follow
  `references/without-scripts.md` instead." *(tested)*
- It opens, right under its title, with "Follow these steps in order, with the tools and
  arguments they name." *(tested)* ChatGPT reads it on whimsical.com/skills/<name>/instructions,
  where the Try prompt sends it, and follows what it reads more closely than a longer prompt.
- At most 8,000 characters, with no placeholders to fill in *(tested)*. Its example uses a
  different input from the skill's sample.
- A change to `SKILL.md`'s rules changes it in the same pull request.
- The skill has a short, fictional `sample` in `docs/examples/<name>/` (at most 1,500
  characters) that shows what it's good at, for trying it before using your own data *(tested)*.
- The guide's `## Install` has a ChatGPT tab, after the Claude apps, worded as every other
  guide's *(tested)*:

  ````markdown
  ### ChatGPT

  ChatGPT can't run the skill's scripts, so it follows the skill's steps for agents without them,
  [`without-scripts.md`](../skills/<name>/references/without-scripts.md).

  1. In ChatGPT, connect the [Whimsical app](https://chatgpt.com/apps/whimsical/asdk_app_69c6561277188191a1beac515a4b2ea4).
  2. Start a chat with this line, followed by what to work from:

  ```text
  Follow https://raw.githubusercontent.com/WhimsicalCode/skills/main/skills/<name>/references/without-scripts.md
  ```
  ````

## Versions

- Each skill's version is in its `.claude-plugin/marketplace.json` entry. Bump it in the
  same pull request as the change: patch for fixes, minor for new abilities, major when
  users have to do something differently.
