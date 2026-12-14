import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "skills" / "architecture-diagram" / "scripts"
SCRIPT = SCRIPTS / "archdiagram.py"
FIXTURES = Path(__file__).resolve().parent / "fixtures"
DEMO = ROOT / "docs" / "examples" / "architecture-diagram" / "acme-shop"
sys.path.insert(0, str(SCRIPTS))


def run_script(*args, cwd=ROOT, check=True):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], cwd=cwd, capture_output=True,
                          text=True, check=check)


def demo():
    return json.loads((FIXTURES / "acme-shop.json").read_text())


def tiny(**changes):
    """A small architecture that checks clean: a person, an app in a cloud, its database."""
    arch = {
        "title": "Initech Notes",
        "boundaries": [{"id": "cloud", "label": "Google Cloud", "kind": "cloud"}],
        "parts": [
            {"id": "user", "label": "Writer", "kind": "person"},
            {"id": "app", "label": "Notes app", "kind": "service", "tech": "Cloud Run", "in": "cloud"},
            {"id": "db", "label": "Notes database", "kind": "database", "tech": "Cloud SQL", "in": "cloud"},
        ],
        "links": [
            {"from": "user", "to": "app", "label": "notes", "protocol": "HTTPS", "main": True},
            {"from": "app", "to": "db", "label": "notes", "protocol": "SQL", "main": True},
        ],
    }
    arch.update(changes)
    return arch
