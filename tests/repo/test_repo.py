"""Checks that every skill follows the repository's conventions and is listed everywhere it should be.
They run over every folder in skills/, so a new skill is covered without new tests.
"""
import ast
import importlib.util
import json
import re
import struct
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SKILLS = sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir())
# The Whimsical MCP server's own skills, copied by dev/sync_core_skills.py. They get the checks on what a skill
# holds, but no guide, cover, tests or marketplace entry: Claude gets them from the Whimsical connector.
CORE_NAMES = {line.strip() for line in (ROOT / "core-skills.txt").read_text().splitlines()
              if line.strip() and not line.startswith("#")}
OWN_SKILLS = [s for s in SKILLS if s.name not in CORE_NAMES]
CORE_SKILLS = [s for s in SKILLS if s.name in CORE_NAMES]
MARKETPLACE = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
FRONTMATTER_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
COVERS = ROOT / "docs" / "covers"
COVER_KEYS = {"category", "headline"}
GUIDE_SECTIONS = ["What it reads from", "What you'll get", "Requirements", "Install", "Use it", "How it works",
                  "Status", "Privacy", "License"]
INSTALL_TABS = ["Claude Code", "Claude apps (claude.ai and the desktop app)",
                "Other agents (Cursor, Codex, GitHub Copilot, Gemini CLI and more)"]
# Distribution names whose import name differs.
IMPORT_NAMES = {"pillow": "PIL"}
# Skills that don't have their examples and questions yet. Each leaves the list in the pull request that adds
# them; a new skill never joins it.
NOT_MIGRATED = {line.strip() for line in (ROOT / "tests" / "repo" / "not_migrated.txt").read_text().splitlines()
                if line.strip() and not line.startswith("#")}
MIGRATED = [s for s in OWN_SKILLS if s.name not in NOT_MIGRATED]
WITH_EXAMPLES = [s for s in OWN_SKILLS if (ROOT / "docs" / "examples" / s.name / "examples.json").is_file()]
WITHOUT_SCRIPTS = [s for s in OWN_SKILLS if (s / "references" / "without-scripts.md").is_file()]
MAX_WITHOUT_SCRIPTS = 8000
CHATGPT_APP = "https://chatgpt.com/apps/whimsical/asdk_app_69c6561277188191a1beac515a4b2ea4"
_spec = importlib.util.spec_from_file_location("examples", ROOT / "dev" / "examples.py")
EXAMPLES = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(EXAMPLES)


def frontmatter(skill):
    text = (skill / "SKILL.md").read_text()
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    assert match, f"{skill.name}: SKILL.md needs YAML frontmatter"
    # Plain `key: value` lines are all the frontmatter needs; no YAML parser required.
    return dict(line.split(": ", 1) for line in match[1].splitlines() if not line.startswith(" "))


def json_string(value):
    try:
        return isinstance(json.loads(value), str)
    except ValueError:
        return False


def guide(skill):
    return (ROOT / "docs" / f"{skill.name}.md").read_text()


def section(text, heading):
    match = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return match[1] if match else None


def install_tabs(skill):
    """The tabs a guide's '## Install' has: a ChatGPT one after the Claude apps for a skill with
    references/without-scripts.md, since ChatGPT can't run scripts."""
    tabs = list(INSTALL_TABS)
    if skill in WITHOUT_SCRIPTS:
        tabs.insert(2, "ChatGPT")
    return tabs


def entry(skill):
    entries = [p for p in MARKETPLACE["plugins"] if p["name"] == skill.name]
    assert len(entries) == 1, f"{skill.name}: needs exactly one entry in .claude-plugin/marketplace.json"
    return entries[0]


def published_text_files():
    """Text files under skills/ and docs/ and the root Markdown files, as git tracks or would add them."""
    out = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard",
                          "skills", "docs", ":(glob)*.md"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    return [ROOT / f for f in out.splitlines()
            if Path(f).suffix in {".md", ".py", ".json", ".txt"} and (ROOT / f).is_file()]


def test_skills_folder_is_not_empty():
    assert SKILLS


@pytest.mark.parametrize("skill", SKILLS, ids=lambda p: p.name)
def test_frontmatter(skill):
    meta = frontmatter(skill)
    assert set(meta) <= FRONTMATTER_KEYS, f"unexpected keys: {set(meta) - FRONTMATTER_KEYS}"
    assert meta["name"] == skill.name, "the folder name must match the skill's name"
    assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", meta["name"]) and len(meta["name"]) <= 64
    assert 50 < len(meta["description"]) <= 1024
    assert not re.search(r"[<>]", meta["description"]), "Claude's skill upload rejects < and > in descriptions"


@pytest.mark.parametrize("skill", SKILLS, ids=lambda p: p.name)
def test_frontmatter_is_valid_yaml(skill):
    # Installers read the frontmatter as YAML and skip the skill if it doesn't parse. Unquoted values
    # break on `: ` or ` #` inside them, a trailing `:`, or a leading YAML symbol. A JSON string, as the
    # core skills write, is a YAML double-quoted string and always parses.
    for key, value in frontmatter(skill).items():
        if json_string(value):
            continue
        assert not (": " in value or " #" in value or value.endswith(":")
                    or re.match(r"[-?:,\[\]{}#&*!|>'\"%@`]", value)), f"{key}: reword it so it's plain YAML"


@pytest.mark.parametrize("skill", SKILLS, ids=lambda p: p.name)
def test_skill_body_under_500_lines(skill):
    assert len((skill / "SKILL.md").read_text().splitlines()) < 500


@pytest.mark.parametrize("skill", SKILLS, ids=lambda p: p.name)
def test_referenced_files_exist(skill):
    for doc in [skill / "SKILL.md", *skill.glob("references/*.md")]:
        text = doc.read_text()
        # `references/x.md`, <this skill's folder>/scripts/x.py, and relative Markdown links.
        refs = re.findall(r"(?:`|folder>/)((?:references|scripts|examples|assets)/[\w.-]+(?:/[\w.-]+)*)", text)
        refs += [link for link in re.findall(r"\]\(([^)#\s]+)", text) if "://" not in link]
        refs = [ref.rstrip(".") for ref in refs]
        for ref in refs:
            assert (skill / ref).exists() or (doc.parent / ref).exists(), f"{doc.relative_to(ROOT)}: missing {ref}"


@pytest.mark.parametrize("skill", OWN_SKILLS, ids=lambda p: p.name)
def test_listed_in_marketplace(skill):
    plugin = entry(skill)
    assert plugin["source"] == "./" and plugin["strict"] is False
    assert plugin["skills"] == [f"./skills/{skill.name}"]
    assert re.fullmatch(r"\d+\.\d+\.\d+", plugin["version"])
    assert plugin["mcpServers"]["whimsical"]["url"] == "https://mcp.whimsical.com/mcp"


def test_marketplace_lists_only_skills_that_exist():
    names = [p["name"] for p in MARKETPLACE["plugins"]]
    assert sorted(names) == sorted(s.name for s in OWN_SKILLS)


def test_core_skills_list_names_skill_folders():
    assert CORE_NAMES, "core-skills.txt lists the core skills; run dev/sync_core_skills.py"
    assert {s.name for s in SKILLS} >= CORE_NAMES, "run dev/sync_core_skills.py"


@pytest.mark.parametrize("skill", CORE_SKILLS, ids=lambda p: p.name)
def test_core_skill_is_text_only(skill):
    # They come from the server's help guides: SKILL.md and references/, nothing to run.
    files = {f.relative_to(skill).as_posix() for f in skill.rglob("*") if f.is_file()}
    assert all(f == "SKILL.md" or re.fullmatch(r"references/[\w-]+\.md", f) for f in files), sorted(files)


@pytest.mark.parametrize("skill", OWN_SKILLS, ids=lambda p: p.name)
def test_has_guide_tests_and_gallery_row(skill):
    assert (ROOT / "docs" / f"{skill.name}.md").is_file(), f"add docs/{skill.name}.md"
    assert any((ROOT / "tests" / skill.name).glob("test_*.py")), f"add tests in tests/{skill.name}/"
    assert (ROOT / "tests" / skill.name / "README.md").is_file(), \
        f"add tests/{skill.name}/README.md, for people working on the skill"
    assert f"(docs/{skill.name}.md)" in (ROOT / "README.md").read_text(), "add a row to the README's skill table"


@pytest.mark.parametrize("skill", OWN_SKILLS, ids=lambda p: p.name)
def test_guide_intro_is_what_the_website_shows(skill):
    # whimsical.com/skills reads the title and the intro, up to the first "##". See CONVENTIONS.md.
    guide = (ROOT / "docs" / f"{skill.name}.md").read_text()
    cover = f"(covers/{skill.name}.png)\n\n"
    assert guide.startswith("![") and cover in guide.split("\n", 1)[0] + "\n\n", \
        f"the guide starts with its cover: ![<headline>]{cover.strip()}"
    guide = guide.split("\n\n", 1)[1]
    assert re.match(r"# \S.*\n\n", guide), "the cover is followed by a '# Title' line, then a blank line"
    intro = guide.split("\n## ", 1)[0].split("\n", 1)[1].strip()
    first = intro.split("\n\n", 1)[0]
    assert not first.startswith(("```", "!", "[!", "|", "-")), "the intro opens with a paragraph of prose"
    assert re.search(r"^```text\n.+?\n```$", intro, re.S | re.M), "the intro has a ```text block with a prompt"
    install = re.search(r"^## Install\n(.*?)(?=^## |\Z)", guide, re.S | re.M)
    assert install, "the guide has an '## Install' section"
    tabs = re.findall(r"^### (.+)$", install[1], re.M)
    assert len(tabs) >= 2, "'## Install' has one '### ' subsection per agent"
    labels = [t.split(" (")[0] for t in tabs]
    assert all(len(label) <= 20 for label in labels), f"tab names, before ' (', stay short: {labels}"


@pytest.mark.parametrize("skill", OWN_SKILLS, ids=lambda p: p.name)
def test_guide_has_the_usual_sections_in_order(skill):
    # Every guide reads the same way; other sections can go between these. See CONVENTIONS.md.
    headings = re.findall(r"^## (.+)$", (ROOT / "docs" / f"{skill.name}.md").read_text(), re.M)
    assert [h for h in headings if h in GUIDE_SECTIONS] == GUIDE_SECTIONS, \
        f"the guide has these '## ' sections, in this order: {GUIDE_SECTIONS}"


@pytest.mark.parametrize("skill", OWN_SKILLS, ids=lambda p: p.name)
def test_guide_install_matches_the_other_guides(skill):
    # The install steps are the same for every skill but its name and MCP servers, so they can't drift.
    name, guide = skill.name, (ROOT / "docs" / f"{skill.name}.md").read_text()
    install = re.search(r"^## Install\n(.*?)(?=^## |\Z)", guide, re.S | re.M)[1]
    intro, *tabs = re.split(r"^### ", install, flags=re.M)
    tabs = {tab.split("\n", 1)[0]: tab for tab in tabs}
    expected = install_tabs(skill)
    assert list(tabs) == expected, f"'## Install' has these tabs, in this order: {expected}"
    servers = entry(skill).get("mcpServers", {})
    assert intro.strip().startswith("The skill needs"), "'## Install' opens with the MCP servers the skill needs"
    for server in servers.values():
        assert f"`{server['url']}`" in intro, f"'## Install' names {server['url']}, from marketplace.json"

    claude_code, claude_apps, others = tabs[INSTALL_TABS[0]], tabs[INSTALL_TABS[1]], tabs[INSTALL_TABS[2]]
    assert f"npx skills add WhimsicalCode/skills --skill {name} --agent claude-code -g\n" in claude_code
    for server_name, server in servers.items():
        assert f"claude mcp add --transport http --scope user {server_name} {server['url']}\n" in claude_code
    assert f"/plugin marketplace add WhimsicalCode/skills\n/plugin install {name}@whimsical\n" in claude_code
    zip_link = f"[`{name}.zip`](https://github.com/WhimsicalCode/skills/releases/latest/download/{name}.zip)"
    assert f"""1. Download
   {zip_link}.
2. In Claude, open **Customize** (on claude.ai, [claude.ai/customize/skills](https://claude.ai/customize/skills)),
   click **Add**, then **Upload skill**, drop the zip and click **Upload**.
3. Still in **Customize**, under **Connectors**, add Whimsical""" in claude_apps
    assert f"""With [Node.js](https://nodejs.org) installed, run this in a terminal:

```sh
npx skills add WhimsicalCode/skills --skill {name} --agent cursor -g
```

Replace `cursor` with `codex`, `github-copilot`, `gemini-cli` or
[another agent's name](https://github.com/vercel-labs/skills/blob/main/docs/agents.md).
This copies the skill where your agent looks for skills, using the open
[skills](https://github.com/vercel-labs/skills) installer. Without Node.js, unzip
{zip_link}
into that folder yourself.""" in others


@pytest.mark.parametrize("skill", OWN_SKILLS, ids=lambda p: p.name)
def test_has_cover(skill):
    spec_path = COVERS / f"{skill.name}.json"
    assert spec_path.is_file(), f"add docs/covers/{skill.name}.json; see docs/covers/README.md"
    spec = json.loads(spec_path.read_text())
    assert set(spec) == COVER_KEYS, f"the cover spec has exactly {sorted(COVER_KEYS)}"
    assert all(isinstance(v, str) and v.strip() for v in spec.values())
    assert len(spec["headline"].split("\n")) <= 2, "the headline fits on two lines"

    art = COVERS / "art" / f"{skill.name}.svg"
    assert art.is_file(), f"draw docs/covers/art/{skill.name}.svg; see docs/covers/README.md"
    assert 'viewBox="0 0 720 520"' in art.read_text(), "the illustration's viewBox is 0 0 720 520"

    png = COVERS / f"{skill.name}.png"
    assert png.is_file(), f"render it: uv run docs/covers/render.py {skill.name}"
    header = png.read_bytes()[:24]
    assert header[:8] == b"\x89PNG\r\n\x1a\n" and struct.unpack(">II", header[16:24]) == (3200, 2000), \
        "the cover is rendered by docs/covers/render.py at 3200x2000"


def test_covers_only_for_skills_that_exist():
    names = {s.name for s in OWN_SKILLS}
    for path in [*COVERS.glob("*.json"), *COVERS.glob("*.png"), *(COVERS / "art").glob("*.svg")]:
        assert path.stem in names, f"{path.relative_to(ROOT)} belongs to no skill"


@pytest.mark.parametrize("skill", SKILLS, ids=lambda p: p.name)
def test_scripts_import_only_the_standard_library_and_declared_packages(skill):
    for script in skill.glob("scripts/*.py"):
        source = script.read_text()
        block = re.search(r"^# /// script\n(.*?)^# ///$", source, re.S | re.M)
        declared = re.findall(r'"([A-Za-z0-9_.-]+)', re.search(r"dependencies = \[(.*?)\]", block[1])[1]) \
            if block else []
        allowed = set(sys.stdlib_module_names) | {p.stem for p in script.parent.glob("*.py")}
        allowed |= {IMPORT_NAMES.get(d.lower(), d.lower().replace("-", "_")) for d in declared}
        for node in ast.walk(ast.parse(source)):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else \
                [node.module] if isinstance(node, ast.ImportFrom) and node.module and not node.level else []
            for name in names:
                assert name.split(".")[0] in allowed, f"{script.relative_to(ROOT)} imports {name}"


def test_no_em_dashes_in_published_text():
    for path in published_text_files():
        assert "\u2014" not in path.read_text(encoding="utf-8"), f"em-dash in {path.relative_to(ROOT)}"


def test_no_build_or_os_clutter_tracked():
    tracked = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    assert not re.search(r"(__pycache__|\.DS_Store|\.pyc$)", tracked, re.M)


def test_not_migrated_lists_only_own_skills():
    unknown = NOT_MIGRATED - {s.name for s in OWN_SKILLS}
    assert not unknown, f"tests/repo/not_migrated.txt names skills that aren't here: {sorted(unknown)}"


@pytest.mark.parametrize("skill", WITH_EXAMPLES, ids=lambda p: p.name)
def test_examples_file_is_valid(skill):
    # While a skill is being migrated, its examples only need to be valid; once it is, test_has_examples
    # checks them all. CONVENTIONS.md, "Examples and questions".
    assert EXAMPLES.problems(skill.name, ROOT, strict=False) == []


@pytest.mark.parametrize("skill", MIGRATED, ids=lambda p: p.name)
def test_has_examples(skill):
    found = EXAMPLES.problems(skill.name, ROOT)
    assert not found, "\n".join(found)


@pytest.mark.parametrize("skill", MIGRATED, ids=lambda p: p.name)
def test_has_questions(skill):
    text = guide(skill)
    headings = re.findall(r"^## (.+)$", text, re.M)
    assert "Examples" in headings and headings.index("Use it") < headings.index("Examples") \
        < headings.index("How it works"), "'## Examples' goes between '## Use it' and '## How it works'"
    assert "Questions" in headings and headings.index("Questions") < headings.index("Privacy"), \
        "the guide has '## Questions', before '## Privacy'"
    questions = re.split(r"^### ", section(text, "Questions"), flags=re.M)[1:]
    assert 6 <= len(questions) <= 8, f"'## Questions' has 6 to 8 '### ' questions, not {len(questions)}"
    for question in questions:
        heading, _, answer = question.partition("\n")
        assert heading.rstrip().endswith("?"), f"'### {heading}' is a question"
        assert answer.strip(), f"'### {heading}' has an answer"


@pytest.mark.parametrize("skill", WITHOUT_SCRIPTS, ids=lambda p: p.name)
def test_without_scripts_version(skill):
    # For agents that can't run the skill's scripts, like ChatGPT. CONVENTIONS.md, "Without scripts".
    text = (skill / "references" / "without-scripts.md").read_text()
    assert len(text) <= MAX_WITHOUT_SCRIPTS, \
        f"references/without-scripts.md is at most {MAX_WITHOUT_SCRIPTS} characters"
    assert text.split("\n")[2] == "Follow these steps in order, with the tools and arguments they name.", \
        "references/without-scripts.md opens with the line to follow its steps as written"
    assert "references/without-scripts.md" in (skill / "SKILL.md").read_text(), \
        "SKILL.md says to follow references/without-scripts.md when the agent can't run Python"
    data = EXAMPLES.load(skill.name, ROOT) or {}
    assert data.get("sample"), f"docs/examples/{skill.name}/examples.json names a 'sample' to try it with"
    chatgpt = re.search(r"^### ChatGPT\n(.*?)(?=^### |\Z)", section(guide(skill), "Install"), re.S | re.M)[1]
    raw = f"https://raw.githubusercontent.com/WhimsicalCode/skills/main/skills/{skill.name}/references/without-scripts.md"
    assert f"""ChatGPT can't run the skill's scripts, so it follows the skill's steps for agents without them,
[`without-scripts.md`](../skills/{skill.name}/references/without-scripts.md).

1. In ChatGPT, connect the [Whimsical app]({CHATGPT_APP}).
2. Start a chat with this line, followed by what to work from:

```text
Follow {raw}
```""" in chatgpt, "the ChatGPT tab reads as every other guide's; CONVENTIONS.md, 'Without scripts', has it"
