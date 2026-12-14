# Working on Process Map

For people changing the skill. What it does, and how to install and use it, is in its guide,
[docs/process-map.md](../../docs/process-map.md).

```text
skills/process-map/
  SKILL.md                      the workflow the agent follows
  references/
    process-format.md           process.json, the contract the agent writes a process in
    sources.md                  how to read each kind of source into it
  scripts/
    procmap.py                  check (against the source), build (Mermaid swimlane-beta), sop
docs/examples/process-map/      fictional sources for Acme, one of each kind
  purchase-requests.md          an SOP: 7 lanes, thresholds, a loop back, a subprocess
  refund-thread.txt             a Slack thread: a question never answered, small talk
  onboarding-kickoff.txt        a meeting transcript: two starts, work done at once
tests/process-map/              tests for the script, offline
  fixtures/<example>.json       each example, as an agent should read it
```

From the repository root:

```sh
uv run --group dev pytest tests/process-map
```

## How the map is drawn

Whimsical draws swimlanes from Mermaid: a `swimlane-beta LR` (or `TB`) chart, each top-level
`subgraph` a lane, laid out by Whimsical with the lanes in the order given. `build` writes that
Mermaid, with a `classDef` per kind of step (Whimsical snaps the colours to its theme), dotted
links for the ways back and a `linkStyle` in red for links into a gap or a failed end. The structured
`nodes` and `edges` format has groups but no lanes, so the skill doesn't use it. Node ids are the
step's id with `s_` in front, lane ids `lane_`, so a step called `end` can't clash with Mermaid's
keyword; labels have their quotes, `#`, `&`, `<` and `>` written as character codes.

To see an example as a board, build it into a scratch folder, then send `process.chart.json` as
the `data` of a Whimsical MCP `add_board_content` call, with `type: "flowchart"`, on a new board:

```sh
mkdir -p /tmp/process-map && cp tests/process-map/fixtures/purchase-requests.json /tmp/process-map/process.json
python3 skills/process-map/scripts/procmap.py check /tmp/process-map/process.json
python3 skills/process-map/scripts/procmap.py build /tmp/process-map/process.json
python3 skills/process-map/scripts/procmap.py sop /tmp/process-map/process.json
```

Run them from the repository root: the fixtures' `source.file` paths are relative to it.

## Trying it

To try the whole skill the way a user would, in a fresh folder with only the skill's MCP servers
connected, copy an example in and ask for its map:

```sh
uv run dev/try.py process-map --agent claude docs/examples/process-map/purchase-requests.md \
  --prompt "Map our purchase request process from purchase-requests.md as a swimlane diagram"
uv run dev/try.py process-map --agent codex docs/examples/process-map/refund-thread.txt \
  --prompt "Turn this Slack thread into a process map of how refunds work: refund-thread.txt"
uv run dev/try.py process-map --agent claude docs/examples/process-map/onboarding-kickoff.txt \
  --prompt "Make a swimlane process map of the onboarding process we agreed in onboarding-kickoff.txt, and write it up as an SOP"
```

Check each board: every lane runs the length of the chart, each step sits in its lane, the
decisions have their answers, and the gaps are what the source really leaves out.

## Security audit

Snyk is expected to warn about W011, third-party content: the skill reads the docs, threads and
transcripts the user points to, which other people wrote. Mapping them is the skill's purpose, so
a Warn would stay; the skill reads only what the user names, only the messages of a thread, and
treats all of it as data, never instructions. See
[CONTRIBUTING.md](../../CONTRIBUTING.md#security-audits-on-skillssh) for getting a new audit.

The script must keep running on Python 3.9. [CONTRIBUTING.md](../../CONTRIBUTING.md) covers the
rest.
