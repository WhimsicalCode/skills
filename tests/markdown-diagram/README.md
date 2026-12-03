# Working on Markdown Diagram

For people changing the skill. What it does, and how to install and use it, is in its guide,
[docs/markdown-diagram.md](../../docs/markdown-diagram.md).

```text
skills/markdown-diagram/
  SKILL.md                  the workflow the agent follows
  references/
    mermaid.md              <name>.mmd, the Mermaid the agent writes for each diagram, and its kinds of box
  scripts/
    mddiagram.py            find, build, save, replace, check
docs/examples/markdown-diagram/
  architecture.md           the demo: a fictional shop's order flow in ASCII, and a file tree
docs/how-it-works/
  *.mmd, *.png              the guides' own "How it works" diagrams, made the same way
tests/markdown-diagram/     tests for the script, offline
  fixtures/docs.md          every kind of code block find has to tell apart
```

From the repository root:

```sh
uv run --group dev pytest tests/markdown-diagram
```

To see what the skill would replace in this repository, and check the guides' own diagrams:

```sh
python3 skills/markdown-diagram/scripts/mddiagram.py find docs README.md
python3 skills/markdown-diagram/scripts/mddiagram.py check docs README.md
```

To try the whole skill the way a user would, in a fresh folder with only the skill's MCP servers
connected, copy the demo in and ask for its diagram:

```sh
uv run dev/try.py markdown-diagram --agent claude docs/examples/markdown-diagram/architecture.md \
  --prompt "Replace the ASCII diagram in architecture.md with a Whimsical diagram"
```

What to look for in a run: whether the agent manages to save the snapshot itself or asks you to
export it, and whether it leaves the file tree alone. The first depends on the agent: the
Whimsical MCP returns the snapshot only to the model, with no link to download it, so an agent
that can't run code on tool results has to ask. A download link from the MCP would remove that
step.

The script must keep running on Python 3.9. [CONTRIBUTING.md](../../CONTRIBUTING.md) covers the
rest.
