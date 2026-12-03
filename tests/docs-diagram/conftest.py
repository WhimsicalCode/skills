import json
import struct
import subprocess
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "skills" / "docs-diagram" / "scripts"
SCRIPT = SCRIPTS / "docsdiagram.py"
FIXTURES = Path(__file__).resolve().parent / "fixtures"
EXAMPLE = ROOT / "docs" / "examples" / "docs-diagram" / "architecture.md"
SPEC_FORMAT = ROOT / "skills" / "docs-diagram" / "references" / "spec-format.md"
sys.path.insert(0, str(SCRIPTS))


def run_script(*args, cwd=ROOT, check=True):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], cwd=cwd, capture_output=True,
                          text=True, check=check)


def png(width=400, height=120):
    """A small, valid, white PNG."""
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    raw = b"".join(b"\x00" + b"\xff" * (width * 3) for _ in range(height))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def tiny_spec(**changes):
    """A small flowchart that checks clean."""
    spec = {
        "title": "Acme: how a job runs",
        "nodes": [
            {"id": "job", "kind": "source", "label": "A job"},
            {"id": "worker", "kind": "step", "label": "Worker"},
            {"id": "ok", "kind": "decision", "label": "Did it work?"},
            {"id": "done", "kind": "result", "label": "Done"},
            {"id": "retry", "kind": "result", "label": "Retried later"},
        ],
        "edges": [
            {"from": "job", "to": "worker"},
            {"from": "worker", "to": "ok"},
            {"from": "ok", "to": "done", "label": "Yes"},
            {"from": "ok", "to": "retry", "label": "No"},
        ],
    }
    spec.update(changes)
    return spec


def write_spec(folder, name="how-a-job-runs", **changes):
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{name}.diagram.json"
    path.write_text(json.dumps(tiny_spec(**changes)))
    return path
