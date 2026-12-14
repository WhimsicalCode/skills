import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "skills" / "process-map" / "scripts"
SCRIPT = SCRIPTS / "procmap.py"
FIXTURES = Path(__file__).resolve().parent / "fixtures"
EXAMPLES = ROOT / "docs" / "examples" / "process-map"
DEMOS = ["purchase-requests", "refund-thread", "onboarding-kickoff"]
sys.path.insert(0, str(SCRIPTS))


def run_script(*args, cwd=ROOT, check=True):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], cwd=cwd, capture_output=True,
                          text=True, check=check)


def demo(name="purchase-requests"):
    return json.loads((FIXTURES / f"{name}.json").read_text())


def tiny(**changes):
    """A small process that checks clean: a request, a decision across two lanes, two ends."""
    process = {
        "title": "Leave requests",
        "lanes": [
            {"id": "employee", "label": "Employee"},
            {"id": "manager", "label": "Manager"},
        ],
        "steps": [
            {"id": "start", "kind": "start", "lane": "employee", "label": "Needs a day off"},
            {"id": "ask", "kind": "step", "lane": "employee", "label": "Ask for leave in the HR tool"},
            {"id": "ok", "kind": "decision", "lane": "manager", "label": "Approve it?"},
            {"id": "booked", "kind": "end", "lane": "employee", "label": "Leave booked"},
            {"id": "refused", "kind": "end", "lane": "employee", "label": "Leave refused", "failure": True},
        ],
        "links": [
            {"from": "start", "to": "ask"},
            {"from": "ask", "to": "ok", "label": "The request"},
            {"from": "ok", "to": "booked", "label": "Yes"},
            {"from": "ok", "to": "refused", "label": "No"},
        ],
    }
    process.update(changes)
    return process
