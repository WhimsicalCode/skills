import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "skills" / "code-to-flowchart" / "scripts"
SCRIPT = SCRIPTS / "codeflow.py"
FIXTURES = Path(__file__).resolve().parent / "fixtures"
DEMO = ROOT / "docs" / "examples" / "code-to-flowchart" / "checkout.py"
sys.path.insert(0, str(SCRIPTS))


def run_script(*args, cwd=ROOT, check=True):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], cwd=cwd, capture_output=True,
                          text=True, check=check)


def demo_flow(name="place_order"):
    return json.loads((FIXTURES / f"{name}.json").read_text())


def tiny_flow(**changes):
    """A small flow that checks clean: an if with a return on each side."""
    flow = {
        "title": "is_adult",
        "steps": [
            {"id": "start", "kind": "start", "label": "is_adult(age)"},
            {"id": "old", "kind": "decision", "label": "18 or over?"},
            {"id": "yes", "kind": "end", "label": "Return true"},
            {"id": "no", "kind": "end", "label": "Return false", "failure": True},
        ],
        "links": [
            {"from": "start", "to": "old"},
            {"from": "old", "to": "yes", "label": "Yes"},
            {"from": "old", "to": "no", "label": "No"},
        ],
    }
    flow.update(changes)
    return flow
