# Contributing

Thanks for helping. Bug reports from real runs are the most useful contribution: say which
skill, which agent and model, what you asked and what happened. Use the
[issue forms](https://github.com/WhimsicalCode/skills/issues/new/choose).

## Setup

You need [uv](https://docs.astral.sh/uv/) and git. From the repository root:

```sh
uv sync --group dev
```

## Before opening a pull request

```sh
uv run --group dev ruff check .
for dir in tests/*/; do uv run --group dev pytest "$dir" || break; done
uv run dev/examples.py check
```

Each `tests/` folder runs in its own pytest process, because every skill's tests have
their own `conftest.py`. To work on one skill, run `uv run --group dev pytest tests/<name>`
and `uv run --group dev pytest tests/repo`. Each skill's `tests/<name>/README.md` lists its
files and how to try it.

If you have Claude Code, also run `claude plugin validate .`.

## Changing a skill

- Follow [CONVENTIONS.md](CONVENTIONS.md).
- Bump the skill's version in `.claude-plugin/marketplace.json`.
- Update its guide in `docs/<name>.md` if what users see or do changes.
- If the change alters what the skill draws, run its examples again and save the new images
  (`dev/examples.py`). If it changes `SKILL.md`'s rules and the skill has
  `references/without-scripts.md`, change that too.
- Try the change in a real run, not only the tests, in Claude Code and in Codex:

  ```sh
  uv run dev/try.py <name> --agent claude    # or --agent codex
  ```

  It installs your working copy into a new folder in `~/skill-bench` with the guide's
  `npx skills add` command, connects only the MCP servers in the skill's `marketplace.json`
  entry, and starts the agent there. Add files or folders to copy them into it: a folder, such
  as a repository, is copied whole, without `node_modules`, virtual environments or
  `.terraform`. To try the published version instead, name the skill
  `WhimsicalCode/skills/<name>`. With
  `--prompt "<what a user would ask>"`, the agent runs on its own and the script reports
  its answer, how long it took and anything it wasn't allowed to do.

  Those runs reuse your sign-ins, so they don't show what a new user goes through. Before a
  release, and whenever you change a guide's install steps, try it as a new user would:

  ```sh
  uv run dev/try.py --save-token                         # once: a Claude Code token, kept in the Keychain
  uv run dev/try.py <name> --fresh --prompt "<what a user would ask>"
  ```

  It starts Claude Code with a blank configuration (no MCP servers, connectors or sign-ins), runs
  the commands under the guide's `## Install` > `### Claude Code` as they're written, and opens
  the browser to sign in to each MCP server: click Authorize. Then it runs the request, and
  deletes the blank configuration and its sign-ins. Without `--prompt`, it starts Claude Code
  there for you to try, and cleans up when you quit. Claude Code only, for now.
- Say in the pull request which agents and models you tried it with.

## Adding a skill

Two halves: make the skill work, then show what it makes. `tests/repo/` fails until both are
done, and lists what's missing.

**Make it work**

1. Create `skills/<name>/SKILL.md`. The folder name is the skill's `name`.
2. Add its entry to `.claude-plugin/marketplace.json`, with `"source": "./"`,
   `"strict": false`, `"skills": ["./skills/<name>"]`, a `version` and the
   `mcpServers` it needs. Copy an existing entry.
3. Write its guide in `docs/<name>.md`, for people using it, with the sections
   [CONVENTIONS.md](CONVENTIONS.md#the-guide) lists. Copy an existing guide. Its intro,
   before the first `##`, is also its summary on whimsical.com.
4. Add its tests in `tests/<name>/`, with a `README.md` for people working on the skill:
   its files, how to run its tests and how to try it. Copy an existing one.
5. Add a row to the skill table in `README.md`, and its owners to `.github/CODEOWNERS`.
6. Try it with `dev/try.py` in Claude Code and in Codex, and as a new user with `--fresh`,
   as [Changing a skill](#changing-a-skill) says. Keep these boards private.

**Show what it makes**

7. Make its cover in `docs/covers/`, following
   [docs/covers/README.md](docs/covers/README.md).
8. Pick four or five examples and run each with `dev/try.py --prompt`, as
   [CONVENTIONS.md](CONVENTIONS.md#examples-and-questions) says. Look at each board: if one is
   wrong, fix the skill, not the board.
9. Save their images with `uv run dev/examples.py save`, describe them in
   `docs/examples/<name>/examples.json`, then run `uv run dev/examples.py write <name>`. Link
   the intro's image to the best one's board.
10. Write the guide's `## Questions`.
11. If people would use it from a chat, write `references/without-scripts.md`, its sample and
    the guide's ChatGPT tab ([CONVENTIONS.md](CONVENTIONS.md#without-scripts)), and try it in
    ChatGPT and in Claude with code execution off.

In the pull request, list each example with its board, and the agents and models you tried.

Every skill also gets a page on [whimsical.com/skills](https://whimsical.com/skills), built from
its guide, cover and examples. So before a new skill is released, we may rework its title,
intro, questions, examples and images to match the rest of the site, in your pull request or in
a follow-up one. What the skill does stays yours.

## Releasing

A release publishes a zip of every skill, for the Claude apps and for agents without a
skills installer. Links to `releases/latest/download/<name>.zip` always point to the
newest one. After merging to `main`, update your local `main`, then tag the date and push
the tag:

```sh
git checkout main && git pull
git tag v2026.11.06 && git push origin v2026.11.06
```

Add a suffix for a second release on the same day, like `v2026.11.06.2`. Users of the
Claude Code marketplace get updates from `main` without a release.

Then redeploy the website. [whimsical.com/skills](https://whimsical.com/skills) shows the
skills as they are in the latest release, but only from the website's next deploy, and a
release doesn't trigger one. Until it's redeployed, the site still shows the previous
release.
