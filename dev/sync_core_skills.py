"""Copy the Whimsical MCP server's own skills into skills/, from a checkout of WhimsicalCode/whimsical.

    uv run dev/sync_core_skills.py /path/to/whimsical

The core skills (core-skills.txt) teach an agent the server's tools: flowcharts, board editing, docs,
plans and write-ups, and so on. The server builds them from its help guides
(remoter/src/mcp/help/) and serves them over MCP, which is how Claude gets them. This copies the
same files here for agents that read skills from disk, such as Codex, Cursor, Copilot and Gemini CLI.
Never edit them here: change the guides in WhimsicalCode/whimsical and run this again.

It runs the server's own export (remoter/script/export-skills), which needs Node.js and the
checkout's remoter dependencies installed. Skills the server no longer has are removed.
"""

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIST = ROOT / "core-skills.txt"
HEADER = "# The Whimsical MCP server's own skills, copied by dev/sync_core_skills.py. Don't edit them here.\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("whimsical", type=Path, help="a checkout of WhimsicalCode/whimsical")
    args = parser.parse_args()
    export = args.whimsical.resolve() / "remoter" / "script" / "export-skills"
    if not export.is_file():
        sys.exit(f"{export} not found: pass the root of a WhimsicalCode/whimsical checkout")

    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "export"
        subprocess.run([str(export), str(out)], check=True)
        exported = sorted(p for p in (out / "skills").iterdir() if p.is_dir())
        if not exported:
            sys.exit("the export holds no skills")
        own = {p.name for p in (ROOT / "skills").iterdir() if p.is_dir()} - previous()
        clashes = sorted(own & {p.name for p in exported})
        if clashes:
            sys.exit(f"the server has skills named like this repository's own: {', '.join(clashes)}")

        for name in previous() - {p.name for p in exported}:
            shutil.rmtree(ROOT / "skills" / name, ignore_errors=True)
        for skill in exported:
            target = ROOT / "skills" / skill.name
            shutil.rmtree(target, ignore_errors=True)
            shutil.copytree(skill, target)
        LIST.write_text(HEADER + "".join(f"{p.name}\n" for p in exported))
    print(f"Copied {len(exported)} core skills: {', '.join(p.name for p in exported)}")


def previous():
    if not LIST.is_file():
        return set()
    return {line.strip() for line in LIST.read_text().splitlines() if line.strip() and not line.startswith("#")}


if __name__ == "__main__":
    main()
