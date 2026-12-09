# Working on Tech Tree

For people changing the skill. What it does, and how to install and use it, is in its guide,
[docs/tech-tree.md](../../docs/tech-tree.md).

```text
skills/tech-tree/
  SKILL.md                  the workflow the agent follows
  references/
    tree-format.md          tree.json, the agent's reading of the source
    source-whimsical.md     how to read a Whimsical board
    source-linear.md        how to read Linear issues
    source-jira.md          how to read Jira issues
    dependencies.md         how to judge dependencies and groups
  scripts/
    techtree.py             checks the tree and lays it out: columns, order, rows, arrows, polish
tests/tech-tree/            tests for the script, offline, with three example trees
```

Its Claude Code plugin entry, with the Whimsical MCP server, is in the repository's
[`marketplace.json`](../../.claude-plugin/marketplace.json). From the repository root:

```sh
uv run --group dev pytest tests/tech-tree
```

To try a change the way a user would, in a fresh folder with only the skill's MCP servers
connected, and Linear's or Atlassian's to try reading Linear or Jira:

```sh
uv run dev/try.py tech-tree --agent claude
uv run dev/try.py tech-tree --agent claude --mcp linear=https://mcp.linear.app/mcp
uv run dev/try.py tech-tree --agent claude --mcp atlassian=https://mcp.atlassian.com/v1/mcp
```

## Security audit

Snyk warns about W011, third-party content: people outside the team can file Linear and Jira
issues. Since [#23](https://github.com/WhimsicalCode/skills/pull/23) the agent reads only each issue's identifier, title, status, parent and
relations, never descriptions or comments, and leaves out Linear issues still in Triage. The
Warn stays, since the titles are the tree, but should drop to the lowest score (0.10) once
skills.sh audits the current version. See
[CONTRIBUTING.md](../../CONTRIBUTING.md#security-audits-on-skillssh) for getting a new audit.

[CONTRIBUTING.md](../../CONTRIBUTING.md) covers the rest.
