import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "skills" / "sequence-diagram" / "scripts"
SCRIPT = SCRIPTS / "seqdiagram.py"
FIXTURES = Path(__file__).resolve().parent / "fixtures"
DEMO = ROOT / "docs" / "examples" / "sequence-diagram"
sys.path.insert(0, str(SCRIPTS))


def run_script(*args, cwd=ROOT, check=True):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], cwd=cwd, capture_output=True,
                          text=True, check=check)


def demo(name="place-order"):
    return json.loads((FIXTURES / f"{name}.json").read_text())


def tiny(**changes):
    """A small sequence that checks clean: a call with its reply, and a refusal."""
    seq = {
        "title": "Log in",
        "participants": [
            {"id": "app", "label": "App"},
            {"id": "auth", "label": "Auth service"},
        ],
        "steps": [
            {"from": "app", "to": "auth", "label": "POST /login", "reply": "A session"},
        ],
    }
    seq.update(changes)
    return seq
