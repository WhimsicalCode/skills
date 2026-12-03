import struct
import subprocess
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "skills" / "markdown-diagram" / "scripts"
SCRIPT = SCRIPTS / "mddiagram.py"
FIXTURES = Path(__file__).resolve().parent / "fixtures"
EXAMPLE = ROOT / "docs" / "examples" / "markdown-diagram" / "architecture.md"
MERMAID_GUIDE = ROOT / "skills" / "markdown-diagram" / "references" / "mermaid.md"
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


TINY = """flowchart LR
  job[/"A job"/]:::source
  worker["Worker"]:::step
  ok{"Did it work?"}:::decision
  done(["Done"]):::result
  retry(["Retried later"]):::result
  job --> worker --> ok
  ok -->|Yes| done
  ok -->|No| retry
"""


def write_diagram(folder, name="how-a-job-runs", text=TINY):
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{name}.mmd"
    path.write_text(text)
    return path
