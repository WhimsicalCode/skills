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
- Try the change in a real run, not only the tests, in Claude Code and in Codex:

  ```sh
  uv run dev/try.py <name> --agent claude    # or --agent codex
  ```

  It installs your working copy into a new folder in `~/skill-bench` with the guide's
  `npx skills add` command, connects only the MCP servers in the skill's `marketplace.json`
  entry, and starts the agent there. Add files to copy them into the folder. To try the
  published version instead, name the skill `WhimsicalCode/skills/<name>`. With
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
- If the change fixes something a security audit on skills.sh flagged, ask for a new audit
  once it's merged ([below](#security-audits-on-skillssh)): skills.sh doesn't redo it on its own.

## Security audits on skills.sh

Each skill's page on skills.sh shows three audits: Gen Agent Trust Hub, Socket and Snyk. Snyk's
report is at `https://skills.sh/whimsicalcode/skills/<name>/security/snyk`, and all three, with
when they ran, at `https://skills.sh/api/v1/skills/audit/whimsicalcode/skills/<name>`.

**When they run.** skills.sh takes a copy of a skill when it first sees it on `main` and audits
that copy within minutes. It doesn't take a new copy or audit again when a later commit,
release or install changes the skill. `https://skills.sh/api/download/whimsicalcode/skills/<name>`
serves the copy it audited: compare its `SKILL.md` with `main` to see whether an audit is out of
date.

**Getting a new audit.** Once the fix is on `main`, open an issue on
[vercel-labs/skills](https://github.com/vercel-labs/skills/issues) titled
`[skills.sh] Re-index and re-audit whimsicalcode/skills: <names>`, one issue for all the skills
that changed. Link each skill's Snyk report and audit API, give the commit that fixed it and what it
changed, and say that the download API still serves the old `SKILL.md`. Maintainers handle
these by hand (label `indexing:audit`), which takes from a few days to a few weeks. Check the
audit API until its dates move, then close the issue.

**What Snyk looks for.** Its codes are listed in
[snyk/agent-scan](https://github.com/snyk/agent-scan/blob/main/docs/issue-codes.md). The two
we've had:

- **E004, prompt injection** (critical, a Fail): anything that could read as getting around
  the user's approval or the agent's safeguards, even by accident. Say why a rule helps the
  user ("so the user sees exactly what each command does"), never that it avoids a prompt.
- **W011, third-party content** (medium, a Warn, whatever its risk score): the skill reads
  something outsiders can write, such as emails, issues, web pages or public code. A skill
  that needs such content to work keeps the Warn; the aim is the lowest score, 0.10. Read only
  what the user names, only the fields the skill needs, and treat it as data, never
  instructions. A skill that reads only the user's own files and workspace can pass.

A skill keeping a Warn says why in its `tests/<name>/README.md`.

## Adding a skill

1. Create `skills/<name>/SKILL.md`. The folder name is the skill's `name`.
2. Add its entry to `.claude-plugin/marketplace.json`, with `"source": "./"`,
   `"strict": false`, `"skills": ["./skills/<name>"]`, a `version` and the
   `mcpServers` it needs. Copy an existing entry.
3. Write its guide in `docs/<name>.md`, for people using it, with the sections
   [CONVENTIONS.md](CONVENTIONS.md#the-guide) lists. Copy an existing guide. Its intro,
   before the first `##`, is also its summary on whimsical.com.
4. Make its cover in `docs/covers/`, following
   [docs/covers/README.md](docs/covers/README.md).
5. Add its tests in `tests/<name>/`, with a `README.md` for people working on the skill:
   its files, how to run its tests and how to try it. Copy an existing one.
6. Add a row to the skill table in `README.md`, and its owners to `.github/CODEOWNERS`.

`tests/repo/` fails until steps 1 to 6 are done, and lists what's missing.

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
