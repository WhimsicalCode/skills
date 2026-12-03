# Notes for coding agents

This repository holds Whimsical's agent skills. Read [CONVENTIONS.md](CONVENTIONS.md)
before changing a skill and [CONTRIBUTING.md](CONTRIBUTING.md) before adding one.

- Skills live in `skills/<name>/` and contain only what the agent needs at run time.
  Guides for people go in `docs/<name>.md`, tests and notes for contributors in
  `tests/<name>/`, and the Claude Code plugin entry (version, MCP servers) in
  `.claude-plugin/marketplace.json`.
- Run checks from the repository root:
  `uv run --group dev ruff check .`, then `uv run --group dev pytest tests/repo` and
  `uv run --group dev pytest tests/<name>` for each skill you touched.
- Bump the skill's version in `marketplace.json` when you change it.
- Don't draw flowcharts or other diagrams in ASCII in the docs. Make them with the Whimsical
  MCP (a flowchart on a new board, via `add_board_content`), export the snapshot with
  `fetch` and `image: true`, save the PNG in `docs/how-it-works/` (or next to the guide), and
  link it with alt text that says what the diagram shows. Use only blue and dark purple, as
  the covers do: blue for sources and the agent's steps, dark purple for files, scripts and
  the result. Flowcharts only take `purple`, so recolour those shapes to `dark-purple` with
  `edit_board` before exporting. See any guide's `## How it works` for the style.
- A new skill needs a cover for whimsical.com/skills: follow
  [docs/covers/README.md](docs/covers/README.md), then render and look at it.
- A release isn't done when the tag is pushed. whimsical.com/skills only shows a release
  once the website is redeployed, which doesn't happen on its own. After pushing a tag,
  tell the person you're working with that the website needs redeploying, and keep
  reminding them until they say it's done; otherwise the site falls behind the skills.
  Tag from an up-to-date `main` (`git pull` first), so the release has what was merged.
- Don't run a skill against real Whimsical boards, Mobbin or customer data unless the
  person you're working with asks you to.
