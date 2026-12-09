# Working on App Wireframe

For people changing the skill. What it does, and how to install and use it, is in its guide,
[docs/app-wireframe.md](../../docs/app-wireframe.md).

```text
skills/app-wireframe/
  SKILL.md                 the workflow the agent follows
  references/              design rules, layout techniques, review and arrange guides
  scripts/
    wireframes.py          run progress, draft checks, links, icon swatch, grid
    arrange.py             places dropped screenshots next to their wireframes
    mobbin_download.py     downloads and crops the Mobbin screens of a shortlist
    mobbin_link.py         reads a pasted Mobbin link: app, screen tags, search query
tests/app-wireframe/       tests for the scripts
```

Its Claude Code plugin entry, with both MCP servers, is in the repository's
[`marketplace.json`](../../.claude-plugin/marketplace.json). From the repository root:

```sh
uv run --group dev pytest tests/app-wireframe
```

To try a change the way a user would, in a fresh folder with only the skill's MCP servers
connected:

```sh
uv run dev/try.py app-wireframe --agent claude
```

## Security audit

Snyk warns about W011, third-party content, at its lowest score (0.10): the skill reads
Mobbin screens, and a public Mobbin page when the user gives a link, which outsiders made. That's
what the skill copies, so the Warn stays. The agent reads only the screens it picks, and text in
them is data, never instructions. See
[CONTRIBUTING.md](../../CONTRIBUTING.md#security-audits-on-skillssh) for getting a new audit.

[CONTRIBUTING.md](../../CONTRIBUTING.md) covers the rest.
