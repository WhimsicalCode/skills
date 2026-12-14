# Working on Org Chart

For people changing the skill. Its guide, `docs/org-chart.md`, comes with the workflow
(`SKILL.md`).

```text
skills/org-chart/
  references/
    people-format.md        people.json, the contract every source is read into
  scripts/
    orgchart.py             columns, import (a CSV with the columns the agent picked), check, layout, call
tests/org-chart/            tests for the script, offline
  fixtures/acme.csv         a fictional HR export: 74 people, one who left, a manager typed in capitals,
                            and a photo for most, from docs/examples/org-chart/avatars
  make_avatars.cjs          draws those avatars with Boring Avatars (MIT), on your machine
```

From the repository root:

```sh
uv run --group dev pytest tests/org-chart
```

To see the example as a board, import it and lay it out, then send the plan's `ops` to the
Whimsical MCP's `edit_board` on a new board:

```sh
python3 skills/org-chart/scripts/orgchart.py import tests/org-chart/fixtures/acme.csv \
  --name "Employee name" --id "Work email" --manager Manager --title "Job title" \
  --department Department --type "Employment type" --only "Employment status=Active" \
  --source "Acme HR export" --out acme.json
python3 skills/org-chart/scripts/orgchart.py layout acme.json --out plan.json
```

[CONTRIBUTING.md](../../CONTRIBUTING.md) covers the rest.
