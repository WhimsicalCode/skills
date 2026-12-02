import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "skills" / "org-chart" / "scripts"
SCRIPT = SCRIPTS / "orgchart.py"
FIXTURES = Path(__file__).resolve().parent / "fixtures"
sys.path.insert(0, str(SCRIPTS))

ACME_COLUMNS = {"name": ["Employee name"], "id": "Work email", "manager": "Manager", "title": "Job title",
                "department": "Department", "location": "Work location", "type": "Employment type"}


def run_script(*args, cwd, check=True):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], cwd=cwd, capture_output=True,
                          text=True, check=check)


def write_people(folder, people, source=None):
    """A people.json from a compact description: {id: (name, manager)} or {id: {...}}."""
    spec = {}
    for pid, value in people.items():
        spec[pid] = value if isinstance(value, dict) else {"name": value[0], "manager": value[1]}
    path = Path(folder) / "people.json"
    path.write_text(json.dumps({"source": source or {"name": "Test", "as_of": "2026-12-02"}, "people": spec}))
    return path


def write_csv(folder, text, name="export.csv", encoding="utf-8"):
    path = Path(folder) / name
    path.write_bytes(text.encode(encoding))
    return path
