#!/usr/bin/env python3
"""Put Whimsical diagrams in Markdown docs as images, drawn from Mermaid kept next to them.

    python3 docsdiagram.py find [<path> ...] [--json]
    python3 docsdiagram.py build <name>.mmd
    python3 docsdiagram.py save <image> --diagram <name>.mmd [--board-url URL [--folder-id ID]] [--doc DOC]
    python3 docsdiagram.py replace <doc.md> --block ID --diagram <name>.mmd --alt TEXT [--link URL]
    python3 docsdiagram.py check [<path> ...]

A diagram is two files side by side, both meant to be committed: `<name>.mmd`, its Mermaid, the
source anyone can read, review and change; and `<name>.png`, the image Whimsical drew from it,
which the docs link to.

`find` lists the code blocks in Markdown files that look like diagrams: ASCII art, Mermaid, and
file trees (listed so they can be left alone), with an id for each, and the diagrams made before.
`build` checks a .mmd file, adds the colours for the kinds of box it uses (references/mermaid.md),
and prints the Mermaid to send to Whimsical. `save` checks an image, a PNG or a `.b64` file
holding one, lays any transparency on white so it reads on a dark page too, puts it next to the
.mmd, and notes the board in it; a `.b64` file next to the .mmd is deleted once saved, as it's
only a copy of the snapshot. `replace` swaps one code block, by its id, for the image. `check`
checks every diagram, its image, and that the docs link to them.

The script never calls Whimsical or the network, and writes only the files named above.
"""

import argparse
import base64
import binascii
import hashlib
import json
import os
import re
import struct
import sys
import zlib
from pathlib import Path

SUFFIX = ".mmd"
# The Mermaid diagrams a Whimsical flowchart's data.mermaid draws, by their first word.
DIAGRAM_TYPES = {"flowchart", "graph", "swimlane-beta", "stateDiagram", "stateDiagram-v2", "erDiagram",
                 "classDiagram", "requirementDiagram", "C4Context", "C4Container", "C4Component", "C4Dynamic",
                 "C4Deployment", "usecase-beta", "eventmodeling", "timeline", "block-beta", "architecture-beta",
                 "kanban", "mindmap"}
STYLED = {"flowchart", "graph", "swimlane-beta", "stateDiagram", "stateDiagram-v2", "block-beta"}
# The kinds of box, as Mermaid classes, in Whimsical's blue and dark purple. Whimsical snaps each
# colour to its own palette, so these come out as its blue and dark purple exactly.
KINDS = {
    "source":   "fill:#d4e7f7,stroke:#2987d7",                 # what comes in, [/"..."/]
    "actor":    "fill:#2987d7,stroke:#2987d7,color:#fff",      # a person, an agent, another service
    "step":     "fill:#730fc3,stroke:#730fc3,color:#fff",      # what the project does
    "data":     "fill:#e3cff3,stroke:#730fc3",                 # a file, a message, a record
    "store":    "fill:#e3cff3,stroke:#730fc3",                 # a database, a bucket, a queue, [("...")]
    "decision": "fill:#e3cff3,stroke:#730fc3",                 # a question, {"..."}
    "result":   "fill:#730fc3,stroke:#730fc3,color:#fff",      # where it ends, (["..."])
}
COLOURS_START, COLOURS_END = "%% docs-diagram colours", "%% end of docs-diagram colours"
BOARD_LINE, FOLDER_LINE = "%% Whimsical board: ", "%% Whimsical folder: "
WARN_NODES, MAX_NODES = 15, 40
MAX_IMAGE_BYTES = 20 * 1024 * 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", ".venv", "venv", "vendor", "dist", "build", "target",
             "__pycache__", ".tox", ".next", "site-packages"}
MARKDOWN = {".md", ".markdown", ".mdx"}
FENCE = re.compile(r"^( {0,3})(`{3,}|~{3,})(.*)$")
PLAIN_LANGS = {"", "text", "txt", "plain", "plaintext", "ascii", "diagram", "art", "none", "asciiart"}
SYMBOLS = re.compile(r"[←-⇿─-╿▲-◄▶◀⟵-⟹]")
ASCII_ARROW = re.compile(r"(?:-{1,}>|<-{1,}|={1,}>|<={1,}|\+-{2,}|-{2,}\+|\.{2,}>)")
VERTICAL = re.compile(r"^\s*[|vV^]\s*$")
TREE = re.compile(r"^[\s│|]*(?:├|└|\|--|`--|\+--)")
IMAGE_LINK = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
NODE = re.compile(r"(?:^|[\s;&>-])([A-Za-z_][\w-]*)\s*(?:\[\[|\[\(|\[/|\[\\|\(\[|\(\(|\[|\(|\{\{|\{|>)")
CLASS_USE = re.compile(r":::([A-Za-z_][\w-]*)|^\s*class\s+[\w,\s-]+?\s+([A-Za-z_][\w-]*)\s*;?\s*$", re.M)
CLASS_DEF = re.compile(r"^\s*classDef\s+([\w,-]+)", re.M)


def fail(message):
    sys.exit(f"docsdiagram: {message}")


def plural(n, word):
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


# ---------------------------------------------------------------- finding blocks in Markdown


def fenced_blocks(text):
    """Every fenced code block, as dicts with the 1-based first and last line (the fences)."""
    lines = text.split("\n")
    blocks, i = [], 0
    while i < len(lines):
        opening = FENCE.match(lines[i])
        if not opening or (opening[2][0] == "`" and "`" in opening[3]):
            i += 1
            continue
        char, size = opening[2][0], len(opening[2])
        lang = (opening[3].strip().split() or [""])[0].lower().strip("{}.")
        j = i + 1
        while j < len(lines):
            closing = re.match(r"^ {0,3}(`{3,}|~{3,})\s*$", lines[j])
            if closing and closing[1][0] == char and len(closing[1]) >= size:
                break
            j += 1
        if j == len(lines):             # never closed: CommonMark runs it to the end; leave it be
            break
        body = lines[i + 1:j]
        raw = "\n".join(lines[i:j + 1])
        blocks.append({"start": i + 1, "end": j + 1, "lang": lang, "body": body,
                       "id": hashlib.sha1(raw.encode("utf-8")).hexdigest()[:8]})
        i = j + 1
    return blocks


def classify(block):
    """'mermaid', 'tree', 'ascii', or None for a block that isn't a diagram."""
    if block["lang"] == "mermaid":
        return "mermaid"
    lines = [line for line in block["body"] if line.strip()]
    if not lines:
        return None
    tree = sum(1 for line in lines if TREE.match(line))
    if tree >= 2 and tree * 2 >= len(lines):
        return "tree"
    symbols = sum(1 for line in lines if SYMBOLS.search(line))
    if block["lang"] not in PLAIN_LANGS:
        return "ascii" if symbols >= 3 else None
    drawn = sum(1 for line in lines if SYMBOLS.search(line) or ASCII_ARROW.search(line) or VERTICAL.match(line))
    return "ascii" if drawn >= 2 else None


def walk(paths, keep):
    out = []
    for path in paths:
        path = Path(path)
        if path.is_file():
            if keep(path):
                out.append(path)
            continue
        if not path.is_dir():
            fail(f"{path}: no such file or folder")
        for root, dirs, files in os.walk(path):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
            out += [Path(root) / f for f in sorted(files) if keep(Path(f))]
    return out


def markdown_files(paths):
    return walk(paths, lambda p: p.suffix.lower() in MARKDOWN)


def diagram_files(paths):
    return walk(paths, lambda p: p.suffix == SUFFIX)


def find(paths):
    found = []
    for doc in markdown_files(paths):
        for block in fenced_blocks(read_text(doc)):
            kind = classify(block)
            if kind:
                found.append({"doc": str(doc), "start": block["start"], "end": block["end"], "kind": kind,
                              "lang": block["lang"], "id": block["id"], "preview": block["body"][:4]})
    return found


def read_text(path):
    try:
        return Path(path).read_text(encoding="utf-8")
    except FileNotFoundError:
        fail(f"{path}: not found")
    except UnicodeDecodeError:
        fail(f"{path}: not UTF-8 text")


# ---------------------------------------------------------------- the Mermaid


def check_diagram_path(path):
    if Path(path).suffix != SUFFIX:
        fail(f"{path}: a diagram's Mermaid goes in a {SUFFIX} file, like how-an-order-is-placed{SUFFIX}")


def image_of(path):
    return Path(path).with_suffix(".png")


def diagram_type(text):
    """The diagram's first word, after any frontmatter, directives and comments."""
    lines = text.split("\n")
    i = 0
    if lines and lines[0].strip() == "---":
        i = next((j + 1 for j in range(1, len(lines)) if lines[j].strip() == "---"), len(lines))
    for line in lines[i:]:
        line = line.strip()
        if line and not line.startswith("%%"):
            return line.split()[0]
    return None


def board_of(text):
    board = {}
    for line in text.split("\n"):
        if line.startswith(BOARD_LINE):
            board["url"] = line[len(BOARD_LINE):].strip()
        elif line.startswith(FOLDER_LINE):
            board["folder_id"] = line[len(FOLDER_LINE):].strip()
    return board


def without_managed_lines(text):
    """The Mermaid without the colours block and the board lines this script writes."""
    out, inside = [], False
    for line in text.split("\n"):
        if line.strip() == COLOURS_START:
            inside = True
        elif line.strip() == COLOURS_END:
            inside = False
        elif not inside and not line.startswith((BOARD_LINE, FOLDER_LINE)):
            out.append(line)
    while out and not out[-1].strip():
        out.pop()
    return "\n".join(out)


def check_mermaid(text):
    """(problems, warnings, facts) for a diagram's Mermaid. facts: its type, nodes and classes."""
    problems, warnings = [], []
    kind = diagram_type(text)
    if kind is None:
        return ["the file is empty; write the diagram's Mermaid in it"], [], {}
    if kind not in DIAGRAM_TYPES:
        problems.append(f"{kind!r} isn't a Mermaid diagram Whimsical draws; use one of "
                        f"flowchart, stateDiagram-v2, classDiagram, erDiagram, timeline, mindmap or another "
                        f"the Whimsical MCP lists")
    if "\u2014" in text:
        problems.append("no em-dashes in the diagram; use a comma or a colon")
    body = without_managed_lines(text)
    facts = {"type": kind, "nodes": 0, "kinds": []}
    if kind in ("flowchart", "graph", "swimlane-beta"):
        code = "\n".join(re.sub(r'"[^"]*"|\|[^|]*\|', '""', line) for line in body.split("\n")
                         if not line.strip().startswith(("%%", "classDef", "class ", "style ", "linkStyle", "click")))
        nodes = {m for m in NODE.findall(code) if m not in {"subgraph", "end", "direction"}}
        facts["nodes"] = len(nodes)
        if len(nodes) > MAX_NODES:
            problems.append(f"{len(nodes)} nodes is too many for a doc; split it into diagrams of "
                            f"{WARN_NODES} or fewer")
        elif len(nodes) > WARN_NODES:
            warnings.append(f"{len(nodes)} nodes: in a doc, {WARN_NODES} or fewer read best. Can you split it, "
                            "or fold steps together?")
    used = {a or b for a, b in CLASS_USE.findall(body)}
    defined = {name for names in CLASS_DEF.findall(body) for name in names.split(",")}
    facts["kinds"] = sorted(used & set(KINDS) - defined)
    for name in sorted(used - defined - set(KINDS)):
        problems.append(f"class {name!r} is used but not defined; use one of {', '.join(KINDS)}, "
                        "or define it with classDef")
    if facts["kinds"] and kind not in STYLED:
        problems.append(f"a {kind} doesn't take classes; leave them out")
    return problems, warnings, facts


def with_colours(text, kinds):
    """The Mermaid with the colours block for these kinds of box, in place of any old one."""
    body, board = without_managed_lines(text), board_of(text)
    lines = [body]
    if kinds:
        lines += ["", COLOURS_START] + [f"  classDef {k} {KINDS[k]}" for k in KINDS if k in kinds] + [COLOURS_END]
    if board:
        lines.append("")
        if board.get("url"):
            lines.append(BOARD_LINE + board["url"])
        if board.get("folder_id"):
            lines.append(FOLDER_LINE + board["folder_id"])
    return "\n".join(lines) + "\n"


def with_board(text, url=None, folder_id=None):
    board = board_of(text)
    if url:
        board["url"] = url
    if folder_id:
        board["folder_id"] = folder_id
    body = text.rstrip("\n").split("\n")
    body = [line for line in body if not line.startswith((BOARD_LINE, FOLDER_LINE))]
    while body and not body[-1].strip():
        body.pop()
    tail = [BOARD_LINE + board["url"]] if board.get("url") else []
    tail += [FOLDER_LINE + board["folder_id"]] if board.get("folder_id") else []
    return "\n".join(body + [""] + tail) + "\n"


# ---------------------------------------------------------------- images


def read_image(path):
    """The PNG's bytes, from a PNG file or a text file holding its base64 (a data: URL is fine)."""
    path = Path(path).expanduser()
    if not path.is_file():
        fail(f"{path}: not found")
    if path.stat().st_size > MAX_IMAGE_BYTES * 2:
        fail(f"{path}: over {MAX_IMAGE_BYTES * 2 // (1024 * 1024)} MB; is it the right file?")
    data = path.read_bytes()
    if not data.startswith(PNG_SIGNATURE):
        text = data.decode("ascii", errors="replace").strip()
        if text.startswith("data:"):
            text = text.split(",", 1)[-1]
        try:
            data = base64.b64decode("".join(text.split()), validate=True)
        except (binascii.Error, ValueError):
            fail(f"{path}: neither a PNG nor a PNG's base64. Export the board as a PNG and save that.")
    return data


def png_size(data, where):
    if not data.startswith(PNG_SIGNATURE) or data[12:16] != b"IHDR":
        fail(f"{where}: not a PNG. Export the board as a PNG (Share, Export) and save that.")
    if len(data) > MAX_IMAGE_BYTES:
        fail(f"{where}: over {MAX_IMAGE_BYTES // (1024 * 1024)} MB; export it at 1x, or split the diagram")
    return struct.unpack(">II", data[16:24])


def png_chunks(data):
    pos = 8
    while pos + 8 <= len(data):
        length, kind = struct.unpack(">I4s", data[pos:pos + 8])
        yield kind, data[pos + 8:pos + 8 + length]
        pos += 12 + length


def png_chunk(kind, body):
    return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body) & 0xFFFFFFFF)


def unfilter(raw, width, height, bpp):
    """The rows of a non-interlaced PNG's pixels, with the filters undone."""
    stride, rows, prior, pos = width * bpp, [], bytearray(width * bpp), 0
    for _ in range(height):
        kind, line = raw[pos], bytearray(raw[pos + 1:pos + 1 + stride])
        pos += 1 + stride
        if kind == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 0xFF
        elif kind == 2:
            for i in range(stride):
                line[i] = (line[i] + prior[i]) & 0xFF
        elif kind == 3:
            for i in range(stride):
                left = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((left + prior[i]) >> 1)) & 0xFF
        elif kind == 4:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                b, c = prior[i], prior[i - bpp] if i >= bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 0xFF
        elif kind != 0:
            raise ValueError(f"unknown PNG filter {kind}")
        rows.append(line)
        prior = line
    return rows


def on_white(data):
    """The PNG with any transparency laid on white, so it reads in dark mode too. None if it has
    none, or is in a form this doesn't handle (it's then kept as it is)."""
    chunks = list(png_chunks(data))
    width, height, depth, color, _, _, interlace = struct.unpack(">IIBBBBB", chunks[0][1])
    if color != 6 or depth != 8 or interlace:
        return None
    rows = unfilter(zlib.decompress(b"".join(body for kind, body in chunks if kind == b"IDAT")), width, height, 4)
    if all(alpha == 255 for row in rows for alpha in row[3::4]):
        return None
    out = bytearray()
    for row in rows:
        out.append(0)
        for i in range(0, len(row), 4):
            alpha = row[i + 3]
            for channel in row[i:i + 3]:
                out.append((channel * alpha + 255 * (255 - alpha) + 127) // 255)
    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (PNG_SIGNATURE + png_chunk(b"IHDR", header) + png_chunk(b"IDAT", zlib.compress(bytes(out), 9))
            + png_chunk(b"IEND", b""))


def image_warnings(width, height):
    warnings = []
    if width < 200 or height < 40:
        warnings.append(f"the image is only {width}x{height}: is the whole diagram in it?")
    if width > 6 * height and width > 1600:
        warnings.append(f"the image is {width}x{height}, very wide: in a doc its text shows small. "
                        "Draw it top-down, or split it.")
    if height > 4 * width and height > 2400:
        warnings.append(f"the image is {width}x{height}, very tall: consider splitting it.")
    return warnings


def relative_link(target, doc):
    return Path(os.path.relpath(Path(target).resolve(), Path(doc).resolve().parent)).as_posix()


def check_alt(alt):
    if not alt or not alt.strip():
        fail("--alt: say what the diagram shows, for readers who can't see it")
    if "\n" in alt or "]" in alt or "[" in alt:
        fail("--alt: one line, without [ or ]")
    if "\u2014" in alt:
        fail("--alt: no em-dashes; use a comma or a colon")


# ---------------------------------------------------------------- commands


def cmd_find(args):
    found = find(args.paths)
    diagrams = diagram_files(args.paths)
    if args.json:
        print(json.dumps({"blocks": found, "diagrams": [str(d) for d in diagrams]}, indent=2, ensure_ascii=False))
        return 0
    if not found:
        print("No diagram-like code blocks found.")
    labels = {"ascii": "ASCII diagram", "mermaid": "Mermaid", "tree": "file tree, usually best left as it is"}
    for item in found:
        print(f"{item['doc']}:{item['start']}-{item['end']}  {labels[item['kind']]}  --block {item['id']}")
        for line in item["preview"]:
            print(f"    {line[:100]}")
    if diagrams:
        print(f"\nDiagrams made before ({len(diagrams)}):")
        folders = set()
        for path in diagrams:
            board = board_of(read_text(path))
            folders |= {board["folder_id"]} if board.get("folder_id") else set()
            print(f"  {path}  {board.get('url', 'no board yet')}")
        if folders:
            print(f"Their Whimsical folder: {', '.join(sorted(folders))}")
    return 0


def checked(path):
    check_diagram_path(path)
    text = read_text(path)
    problems, warnings, facts = check_mermaid(text)
    if problems:
        print(f"{path}: {plural(len(problems), 'problem')}, fix them and try again:", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        sys.exit(1)
    return text, warnings, facts


def cmd_build(args):
    text, warnings, facts = checked(args.diagram)
    if facts["type"] in STYLED:
        new = with_colours(text, set(facts["kinds"]))
        if new != text:
            Path(args.diagram).write_text(new, encoding="utf-8")
            print(f"Added the colours for {', '.join(facts['kinds']) or 'its boxes'} to {args.diagram}.")
            text = new
    if facts["nodes"]:
        print(f"{plural(facts['nodes'], 'node')}.")
    for warning in warnings:
        print(f"Warning: {warning}")
    print("Send this as data.mermaid of add_board_content, type \"flowchart\", as it is:")
    print(without_board_lines(text))
    return 0


def without_board_lines(text):
    lines = [line for line in text.rstrip("\n").split("\n") if not line.startswith((BOARD_LINE, FOLDER_LINE))]
    while lines and not lines[-1].strip():
        lines.pop()
    return "\n".join(lines)


def cmd_save(args):
    text, _, _ = checked(args.diagram)
    target = image_of(args.diagram)
    data = read_image(args.image)
    width, height = png_size(data, args.image)
    try:
        flat = on_white(data)
    except (zlib.error, ValueError, struct.error):
        fail(f"{args.image}: the PNG is damaged. Export the board again.")
    if flat:
        data = flat
    board = board_of(text)
    if target.exists() and not board:
        fail(f"{target} exists and isn't one of this skill's images (its {SUFFIX} names no board yet). "
             f"Give the diagram another name, and rename its {SUFFIX} to match.")
    if args.board_url:
        if not re.fullmatch(r"https://whimsical\.com/\S+", args.board_url):
            fail("--board-url is the board's link, starting https://whimsical.com/, as create_resource gave it")
        Path(args.diagram).write_text(with_board(text, args.board_url, args.folder_id), encoding="utf-8")
    elif not board.get("url"):
        fail("pass --board-url the first time, so the diagram can be found and changed later")
    target.write_bytes(data)
    print(f"Saved {target} ({width}x{height}{', on white' if flat else ''}).")
    source = Path(args.image).expanduser()
    if source.suffix == ".b64" and source.resolve().parent == target.resolve().parent:
        source.unlink()                          # only a copy of the snapshot, made to be saved
        print(f"Removed {source.name}, the snapshot's copy.")
    for warning in image_warnings(width, height):
        print(f"Warning: {warning}")
    if args.doc:
        print(f"In {args.doc}, link it as: ![<what it shows>]({relative_link(target, args.doc)})")
    return 0


def cmd_replace(args):
    check_alt(args.alt)
    check_diagram_path(args.diagram)
    target = image_of(args.diagram)
    if not target.is_file():
        fail(f"{target} isn't there yet: save the image first")
    text = read_text(args.doc)
    matches = [b for b in fenced_blocks(text) if b["id"] == args.block]
    if not matches:
        fail(f"no block {args.block} in {args.doc}: it changed since find listed it. Run find again.")
    if len(matches) > 1:
        fail(f"{len(matches)} identical blocks {args.block} in {args.doc}; replace them by hand")
    block = matches[0]
    image = f"![{args.alt.strip()}]({relative_link(target, args.doc)})"
    if args.link:
        if not args.link.startswith("https://"):
            fail("--link is the board's https:// link")
        image = f"[{image}]({args.link})"
    lines = text.split("\n")
    lines[block["start"] - 1:block["end"]] = [image]
    Path(args.doc).write_text("\n".join(lines), encoding="utf-8")
    print(f"Replaced lines {block['start']}-{block['end']} of {args.doc} with {target.name}.")
    return 0


def cmd_check(args):
    problems, warnings = [], []
    diagrams = diagram_files(args.paths)
    docs = markdown_files(args.paths)
    links = {}                                   # image path -> [(doc, alt)]
    for doc in docs:
        for alt, href in IMAGE_LINK.findall(read_text(doc)):
            if "://" not in href:
                links.setdefault((doc.parent / href).resolve(), []).append((doc, alt))
    for path in diagrams:
        text = read_text(path)
        found, warned, _ = check_mermaid(text)
        problems += [f"{path}: {p}" for p in found]
        warnings += [f"{path}: {w}" for w in warned]
        image = image_of(path)
        if not image.is_file():
            problems.append(f"{path}: no {image.name} next to it; draw it, export the board and save it")
        else:
            data = image.read_bytes()
            if not data.startswith(PNG_SIGNATURE) or data[12:16] != b"IHDR":
                problems.append(f"{image}: not a PNG")
        if not board_of(text).get("url"):
            problems.append(f"{path}: no board noted in it; save the image with --board-url")
        uses = links.get(image.resolve(), [])
        if not uses:
            warnings.append(f"{image}: no doc links to it")
        for doc, alt in uses:
            if not alt.strip():
                problems.append(f"{doc}: the link to {image.name} has no alt text; say what the diagram shows")
    for path, uses in links.items():
        if path.suffix == ".png" and path.with_suffix(SUFFIX).is_file() and not path.is_file():
            for doc, _ in uses:
                problems.append(f"{doc}: links to {path.name}, which isn't there")
    for item in find(args.paths):
        if item["kind"] == "ascii":
            warnings.append(f"{item['doc']}:{item['start']}: an ASCII diagram is still there (--block {item['id']})")
    print(f"{plural(len(diagrams), 'diagram')} in {plural(len(docs), 'doc')}.")
    for warning in warnings:
        print(f"Warning: {warning}")
    if problems:
        print(f"{plural(len(problems), 'problem')}:", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        return 1
    print("All good.")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("find", help="list the code blocks in Markdown files that look like diagrams")
    p.add_argument("paths", nargs="*", default=["."])
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_find)
    p = sub.add_parser("build", help="check a diagram's Mermaid, add its colours, and print what to send")
    p.add_argument("diagram")
    p.set_defaults(func=cmd_build)
    p = sub.add_parser("save", help="check an exported image and put it next to its Mermaid")
    p.add_argument("image", help="a PNG, or a text file holding a PNG's base64")
    p.add_argument("--diagram", required=True)
    p.add_argument("--board-url")
    p.add_argument("--folder-id")
    p.add_argument("--doc", help="the doc that will show it, to print the link to put there")
    p.set_defaults(func=cmd_save)
    p = sub.add_parser("replace", help="swap one code block in a doc for the image")
    p.add_argument("doc")
    p.add_argument("--block", required=True, help="the block's id, as find lists it")
    p.add_argument("--diagram", required=True)
    p.add_argument("--alt", required=True, help="what the diagram shows, in a sentence or two")
    p.add_argument("--link", help="the board's link, only if the doc's readers can open it")
    p.set_defaults(func=cmd_replace)
    p = sub.add_parser("check", help="check every diagram, its image, and the docs' links to it")
    p.add_argument("paths", nargs="*", default=["."])
    p.set_defaults(func=cmd_check)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
