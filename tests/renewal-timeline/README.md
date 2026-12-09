# Working on Renewal Timeline

For people changing the skill. What it does, and how to install and use it, is in its guide,
[docs/renewal-timeline.md](../../docs/renewal-timeline.md).

```text
skills/renewal-timeline/
  SKILL.md                 the workflow the agent follows
  references/
    event-schema.md        the events.json format
    board-layout.md        what the board looks like, element by element
    summary-template.md    the summary's structure
  scripts/
    build_board.py         checks events.json, writes the Whimsical calls
  examples/                a small example and a full deal, both fictional
tests/renewal-timeline/    tests for the script (fixtures/: a real board read, fictional data)
```

Its Claude Code plugin entry, with the Whimsical MCP server, is in the repository's
[`marketplace.json`](../../.claude-plugin/marketplace.json). From the repository root:

```sh
uv run --group dev pytest tests/renewal-timeline
```

To try a change the way a user would, in a fresh folder with only the skill's MCP servers
connected:

```sh
uv run dev/try.py renewal-timeline --agent claude
```

## Security audit

Snyk warns about W011, third-party content (0.30 on the first version): the skill reads emails
and CRM history, which people outside the company write. The agent now reads only the threads
between the vendor and the customer, leaves out everything else a search finds, takes from each
message only what `events.json` holds, and doesn't open links unless asked. The messages' bodies
are where the offers and numbers are, so the Warn stays; the aim is the lowest score, 0.10. See
[CONTRIBUTING.md](../../CONTRIBUTING.md#security-audits-on-skillssh) for getting a new audit.

The script must keep running on Python 3.9, which a test checks. [CONTRIBUTING.md](../../CONTRIBUTING.md)
covers the rest.
