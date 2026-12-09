# Working on Website Sitemap

For people changing the skill. What it does, and how to install and use it, is in its guide,
[docs/website-sitemap.md](../../docs/website-sitemap.md).

```text
skills/website-sitemap/
  SKILL.md              the workflow the agent follows
  scripts/
    sitemap.py          reads sitemaps, builds the tree, chooses what fits, writes the diagram text
tests/website-sitemap/  tests for the script, offline, with fictional sites
```

Its Claude Code plugin entry, with the Whimsical MCP server, is in the repository's
[`marketplace.json`](../../.claude-plugin/marketplace.json). From the repository root:

```sh
uv run --group dev pytest tests/website-sitemap
```

To try a change the way a user would, in a fresh folder with only the skill's MCP servers
connected:

```sh
uv run dev/try.py website-sitemap --agent claude
```

## Security audit

Snyk warns about W011, third-party content: on sites where anyone can publish, outsiders pick
page addresses. Since [#23](https://github.com/WhimsicalCode/skills/pull/23) the agent reads only what the script prints, each label or path on one
line of at most 60 characters, never the page list. The Warn stays, since the addresses are the
sitemap, but should drop to the lowest score (0.10) once skills.sh audits the current version. See
[CONTRIBUTING.md](../../CONTRIBUTING.md#security-audits-on-skillssh) for getting a new audit.

The script must keep running on Python 3.9, which a test checks. [CONTRIBUTING.md](../../CONTRIBUTING.md)
covers the rest.
