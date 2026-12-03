#!/usr/bin/env python3
"""Put Whimsical diagrams in Markdown docs as images, in place of ASCII art.

    python3 docsdiagram.py find [<path> ...] [--json]
    python3 docsdiagram.py build <name>.diagram.json [--out <chart.json>]
    python3 docsdiagram.py save <image> --spec <name>.diagram.json [--board-id ID --board-url URL
                                [--folder-id ID]] [--doc DOC]
    python3 docsdiagram.py replace <doc.md> --block ID --spec <name>.diagram.json --alt TEXT [--link URL]
    python3 docsdiagram.py check [<path> ...]

A diagram is two files side by side, both meant to be committed: `<name>.diagram.json`, the spec
the agent writes (references/spec-format.md), and `<name>.png`, the image the docs link to.

`find` lists the code blocks in Markdown files that look like diagrams: ASCII art, Mermaid, and
file trees (listed so they can be left alone), with an id for each. `build` checks a spec and
prints the `data` of the Whimsical add_board_content call. `save` checks an image, a PNG or a
`.b64` file holding one, lays any transparency on white so it reads on a dark page too, and puts
it next to the spec; a `.b64` file next to the spec is deleted
once saved, as it's only a copy of the snapshot. `replace` swaps one code block, by its id, for
the image. `check` checks every spec and its image, and that the docs link to them.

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

SPEC_SUFFIX = ".diagram.json"
TYPES = ("flowchart", "sequence", "mindmap")
DIRECTIONS = ("left-right", "top-down")
# The colours a flowchart takes when it's created. Others, like dark-purple, are set afterwards.
FLOWCHART_COLORS = {"blue", "green", "orange", "purple", "red", "silver", "yellow"}
OTHER_COLORS = {"dark-purple": "purple", "dark-green": "green", "whimsy-blue": "blue"}
DEFAULT_COLORS = {"primary": "dark-purple", "secondary": "blue"}
KINDS = {
    #             shape            colour       deco
    "source":   ("parallelogram", "secondary", "outline"),   # what comes in
    "actor":    ("rect",          "secondary", "fill"),      # a person, an agent, an outside service
    "step":     ("rect",          "primary",   "fill"),      # what the project itself does
    "data":     ("rect",          "primary",   "outline"),   # a file, a message, a record
    "store":    ("cylinder",      "primary",   "outline"),   # a database, a bucket, a queue
    "decision": ("diamond",       "primary",   "outline"),   # a question, its answers on the arrows
    "result":   ("pill",          "primary",   "fill"),      # where it ends, what comes out
}
SPEC_FIELDS = {"title", "type", "direction", "colors", "nodes", "edges", "diagram", "markdown", "board"}
NODE_FIELDS = {"id", "kind", "label"}
EDGE_FIELDS = {"from", "to", "label", "optional"}
BOARD_FIELDS = {"id", "url", "folder_id"}
ID = re.compile(r"[A-Za-z_][A-Za-z0-9_-]*\Z")
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
MAX_NODES, WARN_NODES = 30, 15
MAX_LABEL, MAX_LABEL_LINES = 80, 3
LONGEST_LEFT_RIGHT = 6        # more nodes than this in a row and the chart runs top down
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


def markdown_files(paths):
    out = []
    for path in paths:
        path = Path(path)
        if path.is_file():
            if path.suffix.lower() in MARKDOWN:
                out.append(path)
            continue
        if not path.is_dir():
            fail(f"{path}: no such file or folder")
        for root, dirs, files in os.walk(path):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
            out += [Path(root) / f for f in sorted(files) if Path(f).suffix.lower() in MARKDOWN]
    return out


def spec_files(paths):
    out = []
    for path in paths:
        path = Path(path)
        if path.is_file() and path.name.endswith(SPEC_SUFFIX):
            out.append(path)
        elif path.is_dir():
            for root, dirs, files in os.walk(path):
                dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
                out += [Path(root) / f for f in sorted(files) if f.endswith(SPEC_SUFFIX)]
    return out


def find(paths):
    found = []
    for doc in markdown_files(paths):
        for block in fenced_blocks(read_text(doc)):
            kind = classify(block)
            if kind:
                found.append({"doc": str(doc), "start": block["start"], "end": block["end"], "kind": kind,
                              "lang": block["lang"], "id": block["id"], "preview": block["body"][:4]})
    return found


# ---------------------------------------------------------------- the spec


def read_text(path):
    try:
        return Path(path).read_text(encoding="utf-8")
    except FileNotFoundError:
        fail(f"{path}: not found")
    except UnicodeDecodeError:
        fail(f"{path}: not UTF-8 text")


def load_spec(path):
    path = Path(path)
    if not path.name.endswith(SPEC_SUFFIX):
        fail(f"{path}: a spec's name ends in {SPEC_SUFFIX}, like how-orders-flow{SPEC_SUFFIX}")
    try:
        spec = json.loads(read_text(path))
    except json.JSONDecodeError as e:
        fail(f"{path}: not valid JSON ({e})")
    if not isinstance(spec, dict):
        fail(f"{path}: the spec is a JSON object")
    return spec


def image_of(spec_path):
    spec_path = Path(spec_path)
    return spec_path.with_name(spec_path.name[: -len(SPEC_SUFFIX)] + ".png")


def unknown(fields, allowed, where, problems):
    extra = sorted(set(fields) - allowed)
    if extra:
        problems.append(f"{where}: unknown field{'s' if len(extra) > 1 else ''} {', '.join(extra)}; "
                        f"allowed: {', '.join(sorted(allowed))}")


def check_label(label, where, problems):
    if not isinstance(label, str) or not label.strip():
        problems.append(f"{where}: needs a label")
        return
    if len(label) > MAX_LABEL:
        problems.append(f"{where}: label is {len(label)} characters; keep it under {MAX_LABEL}")
    if label.count("\n") >= MAX_LABEL_LINES:
        problems.append(f"{where}: label has more than {MAX_LABEL_LINES} lines")
    if "\u2014" in label:
        problems.append(f"{where}: no em-dashes in labels; use a comma or a colon")


def colors_of(spec, problems):
    colors = dict(DEFAULT_COLORS)
    given = spec.get("colors", {})
    if not isinstance(given, dict):
        problems.append("colors: an object with primary and secondary")
        return colors
    unknown(given, set(DEFAULT_COLORS), "colors", problems)
    allowed = FLOWCHART_COLORS | set(OTHER_COLORS)
    for key, value in given.items():
        if key in DEFAULT_COLORS:
            if value not in allowed:
                problems.append(f"colors.{key}: {value!r} isn't one of {', '.join(sorted(allowed))}")
            else:
                colors[key] = value
    return colors


def check_spec(spec, name="spec"):
    """(problems, warnings, facts). facts has the nodes, edges, colours and the direction."""
    problems, warnings = [], []
    unknown(spec, SPEC_FIELDS, name, problems)
    title = spec.get("title")
    if not isinstance(title, str) or not title.strip():
        problems.append(f"{name}: needs a title, the board's title, like \"Acme API: how an order is placed\"")
    kind = spec.get("type", "flowchart")
    if kind not in TYPES:
        problems.append(f"type: {kind!r} isn't one of {', '.join(TYPES)}")
        return problems, warnings, {}
    board = spec.get("board")
    if board is not None:
        if not isinstance(board, dict):
            problems.append("board: an object with id, url and folder_id, which save writes")
        else:
            unknown(board, BOARD_FIELDS, "board", problems)
    facts = {"type": kind, "colors": colors_of(spec, problems)}
    if kind == "sequence":
        if not isinstance(spec.get("diagram"), str) or "->" not in spec.get("diagram", ""):
            problems.append("diagram: a sequence diagram's text, one message a line, like \"Shop -> API: Place order\"")
        for field in ("nodes", "edges", "markdown", "direction"):
            if field in spec:
                problems.append(f"{field}: not used by a sequence diagram")
        return problems, warnings, facts
    if kind == "mindmap":
        markdown = spec.get("markdown")
        if not isinstance(markdown, str) or not markdown.lstrip().startswith("#"):
            problems.append("markdown: a mind map's outline, starting with a '# ' heading for its centre")
        for field in ("nodes", "edges", "diagram", "direction"):
            if field in spec:
                problems.append(f"{field}: not used by a mind map")
        return problems, warnings, facts

    for field in ("diagram", "markdown"):
        if field in spec:
            problems.append(f"{field}: not used by a flowchart; it has nodes and edges")
    nodes, edges = spec.get("nodes"), spec.get("edges", [])
    if not isinstance(nodes, list) or not nodes:
        problems.append("nodes: a flowchart needs a list of nodes")
        return problems, warnings, facts
    if not isinstance(edges, list):
        problems.append("edges: a list")
        edges = []
    if len(nodes) > MAX_NODES:
        problems.append(f"nodes: {len(nodes)} is too many for a doc; split it into diagrams of {WARN_NODES} or fewer")
    elif len(nodes) > WARN_NODES:
        warnings.append(f"{len(nodes)} nodes: in a doc, {WARN_NODES} or fewer read best. Can you split it, "
                        "or fold steps together?")
    ids = {}
    for i, node in enumerate(nodes):
        where = f"nodes[{i}]"
        if not isinstance(node, dict):
            problems.append(f"{where}: an object with id, kind and label")
            continue
        unknown(node, NODE_FIELDS, where, problems)
        nid = node.get("id")
        if not isinstance(nid, str) or not ID.match(nid):
            problems.append(f"{where}: id {nid!r} must be letters, digits, _ or -, starting with a letter")
            continue
        if nid in ids:
            problems.append(f"{where}: id {nid!r} is used twice")
        ids[nid] = node
        if node.get("kind") not in KINDS:
            problems.append(f"{where} ({nid}): kind {node.get('kind')!r} isn't one of {', '.join(KINDS)}")
        check_label(node.get("label"), f"{where} ({nid})", problems)
    out, into, seen = {n: [] for n in ids}, {n: [] for n in ids}, set()
    for i, edge in enumerate(edges):
        where = f"edges[{i}]"
        if not isinstance(edge, dict):
            problems.append(f"{where}: an object with from and to")
            continue
        unknown(edge, EDGE_FIELDS, where, problems)
        a, b = edge.get("from"), edge.get("to")
        for end, value in (("from", a), ("to", b)):
            if value not in ids:
                problems.append(f"{where}: {end} {value!r} is no node's id")
        if a not in ids or b not in ids:
            continue
        if a == b:
            problems.append(f"{where}: goes from {a} to itself")
        if (a, b) in seen:
            problems.append(f"{where}: {a} to {b} twice; one edge, with both labels in it")
        seen.add((a, b))
        if "label" in edge:
            check_label(edge["label"], where, problems)
        if "optional" in edge and not isinstance(edge["optional"], bool):
            problems.append(f"{where}: optional is true or false")
        out[a].append(edge)
        into[b].append(edge)
    for nid, node in ids.items():
        if node.get("kind") == "decision":
            if len(out[nid]) < 2:
                problems.append(f"{nid}: a decision has two or more edges out, one per answer")
            elif any(not e.get("label") for e in out[nid]):
                problems.append(f"{nid}: label each edge out of a decision with its answer, like Yes and No")
        if len(ids) > 1 and not out[nid] and not into[nid]:
            problems.append(f"{nid}: nothing links to or from it; link it, or leave it out")
    if problems:
        return problems, warnings, facts
    longest = longest_path(ids, out)
    direction = spec.get("direction")
    if direction is None:
        direction = "top-down" if longest > LONGEST_LEFT_RIGHT else "left-right"
    elif direction not in DIRECTIONS:
        problems.append(f"direction: {direction!r} isn't one of {', '.join(DIRECTIONS)}")
    elif direction == "left-right" and longest > LONGEST_LEFT_RIGHT + 2:
        warnings.append(f"{longest} nodes in a row, left to right: the image will be wide, and its text small "
                        "in a doc. Leave direction out, or set it to top-down.")
    facts.update(nodes=nodes, edges=edges, direction=direction, longest=longest)
    return problems, warnings, facts


def longest_path(ids, out):
    """The most nodes in a row, ignoring edges that go back round a loop."""
    best, state = {}, {}

    def visit(nid):
        if state.get(nid) == "done":
            return best[nid]
        state[nid] = "open"
        length = 1
        for edge in out[nid]:
            if state.get(edge["to"]) != "open":          # an edge back to an open node closes a loop
                length = max(length, 1 + visit(edge["to"]))
        state[nid], best[nid] = "done", length
        return length

    sys.setrecursionlimit(max(1000, 4 * len(ids) + 100))
    return max(visit(n) for n in ids)


def build_chart(spec, facts):
    """(content type, the data for add_board_content, the labels to recolour afterwards)."""
    if facts["type"] == "sequence":
        return "sequence_diagram", {"diagram": spec["diagram"]}, []
    if facts["type"] == "mindmap":
        return "mindmap", {"markdown": spec["markdown"]}, []
    colors, recolor, nodes = facts["colors"], [], []
    for node in facts["nodes"]:
        shape, role, deco = KINDS[node["kind"]]
        color = colors[role]
        if color in OTHER_COLORS:
            recolor.append({"label": node["label"], "color": color})
            color = OTHER_COLORS[color]
        nodes.append({"id": node["id"], "label": node["label"], "shape": shape, "color": color, "deco": deco})
    edges = []
    for edge in facts["edges"]:
        out = {"from": edge["from"], "to": edge["to"]}
        if edge.get("label"):
            out["label"] = edge["label"]
        if edge.get("optional"):
            out["style"] = "dotted-arrow"
        edges.append(out)
    return "flowchart", {"direction": facts["direction"], "nodes": nodes, "edges": edges}, recolor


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


def write_spec(path, spec):
    Path(path).write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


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
    specs = spec_files(args.paths)
    if args.json:
        print(json.dumps({"blocks": found, "diagrams": [str(s) for s in specs]}, indent=2, ensure_ascii=False))
        return 0
    if not found:
        print("No diagram-like code blocks found.")
    labels = {"ascii": "ASCII diagram", "mermaid": "Mermaid", "tree": "file tree, usually best left as it is"}
    for item in found:
        print(f"{item['doc']}:{item['start']}-{item['end']}  {labels[item['kind']]}  --block {item['id']}")
        for line in item["preview"]:
            print(f"    {line[:100]}")
    if specs:
        print(f"\nDiagrams this skill made before ({len(specs)}):")
        for spec_path in specs:
            spec = load_spec(spec_path)
            board = spec.get("board") or {}
            print(f"  {spec_path}  {spec.get('title', '')}  {board.get('url', 'no board yet')}")
        folders = {(load_spec(s).get("board") or {}).get("folder_id") for s in specs} - {None}
        if folders:
            print(f"Their Whimsical folder: {', '.join(sorted(folders))}")
    return 0


def checked_spec(path):
    spec = load_spec(path)
    problems, warnings, facts = check_spec(spec, Path(path).name)
    if problems:
        print(f"{path}: {plural(len(problems), 'problem')}, fix them and try again:", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        sys.exit(1)
    return spec, warnings, facts


def compact(data):
    """JSON with one node or edge a line: short to read, and to pass on."""
    def dump(value):
        return json.dumps(value, ensure_ascii=False)
    parts = []
    for key, value in data.items():
        if isinstance(value, list):
            items = ",\n    ".join(dump(item) for item in value)
            parts.append(f'  {dump(key)}: [\n    {items}\n  ]')
        else:
            parts.append(f"  {dump(key)}: {dump(value)}")
    return "{\n" + ",\n".join(parts) + "\n}"


def cmd_build(args):
    spec, warnings, facts = checked_spec(args.spec)
    content_type, data, recolor = build_chart(spec, facts)
    text = compact(data)
    print(f"Board title: {spec['title']}")
    if facts["type"] == "flowchart":
        print(f"{plural(len(data['nodes']), 'node')}, {plural(len(data['edges']), 'edge')}, "
              f"{facts['direction']} ({facts['longest']} in the longest row)")
    for warning in warnings:
        print(f"Warning: {warning}")
    if recolor:
        print("Then recolour these shapes with edit_board, as a flowchart can't take these colours when created. "
              "Their text, as fetch shows it:")
        for item in recolor:
            print(f"  {item['color']}: {' '.join(item['label'].split())}")
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
        print(f"Wrote {args.out}: send it as the data of add_board_content, type \"{content_type}\".")
    else:
        print(f"Send this as the data of add_board_content, type \"{content_type}\", as it is:")
        print(text)
    return 0


def cmd_save(args):
    spec, _, _ = checked_spec(args.spec)
    target = image_of(args.spec)
    data = read_image(args.image)
    width, height = png_size(data, args.image)
    try:
        flat = on_white(data)
    except (zlib.error, ValueError, struct.error):
        fail(f"{args.image}: the PNG is damaged. Export the board again.")
    if flat:
        data = flat
    if target.exists() and not spec.get("board"):
        fail(f"{target} exists and isn't one of this skill's images (its spec has no board yet). "
             "Give the diagram another name, and rename its spec to match.")
    if bool(args.board_id) != bool(args.board_url) and not spec.get("board"):
        fail("--board-id and --board-url go together, from the create_resource reply")
    if args.board_id:
        if not re.fullmatch(r"[A-Za-z0-9_-]{6,64}", args.board_id):
            fail(f"--board-id {args.board_id!r} doesn't look like a Whimsical id; use the one create_resource gave")
        board = dict(spec.get("board") or {})
        board["id"] = args.board_id
        if args.board_url:
            if not args.board_url.startswith("https://whimsical.com/"):
                fail("--board-url is the board's link, starting https://whimsical.com/")
            board["url"] = args.board_url
        if args.folder_id:
            board["folder_id"] = args.folder_id
        spec["board"] = board
        write_spec(args.spec, spec)
    elif not spec.get("board"):
        fail("pass --board-id and --board-url the first time, so the diagram can be updated later")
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
    target = image_of(args.spec)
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
    specs = spec_files(args.paths)
    docs = markdown_files(args.paths)
    links = {}                                   # image path -> [(doc, alt)]
    for doc in docs:
        for alt, href in IMAGE_LINK.findall(read_text(doc)):
            if "://" in href:
                continue
            links.setdefault((doc.parent / href).resolve(), []).append((doc, alt))
    for spec_path in specs:
        spec = load_spec(spec_path)
        found, warned, _ = check_spec(spec, spec_path.name)
        problems += [f"{spec_path}: {p}" for p in found]
        warnings += [f"{spec_path}: {w}" for w in warned]
        image = image_of(spec_path)
        if not image.is_file():
            problems.append(f"{spec_path}: no {image.name} next to it; export the board and save it")
        else:
            data = image.read_bytes()
            if not data.startswith(PNG_SIGNATURE) or data[12:16] != b"IHDR":
                problems.append(f"{image}: not a PNG")
        if not (spec.get("board") or {}).get("id"):
            problems.append(f"{spec_path}: no board recorded; save the image with --board-id and --board-url")
        uses = links.get(image.resolve(), [])
        if not uses:
            warnings.append(f"{image}: no doc links to it")
        for doc, alt in uses:
            if not alt.strip():
                problems.append(f"{doc}: the link to {image.name} has no alt text; say what the diagram shows")
    for (path, uses) in links.items():
        if path.suffix == ".png" and path.with_name(path.stem + SPEC_SUFFIX).is_file() and not path.is_file():
            for doc, _ in uses:
                problems.append(f"{doc}: links to {path.name}, which isn't there")
    left = [b for b in find(args.paths) if b["kind"] == "ascii"]
    for item in left:
        warnings.append(f"{item['doc']}:{item['start']}: an ASCII diagram is still there (--block {item['id']})")
    print(f"{plural(len(specs), 'diagram')} in {plural(len(docs), 'doc')}.")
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
    p = sub.add_parser("build", help="check a spec and write the data to send to Whimsical")
    p.add_argument("spec")
    p.add_argument("--out")
    p.set_defaults(func=cmd_build)
    p = sub.add_parser("save", help="check an exported image and put it next to its spec")
    p.add_argument("image", help="a PNG, or a text file holding a PNG's base64")
    p.add_argument("--spec", required=True)
    p.add_argument("--board-id")
    p.add_argument("--board-url")
    p.add_argument("--folder-id")
    p.add_argument("--doc", help="the doc that will show it, to print the link to put there")
    p.set_defaults(func=cmd_save)
    p = sub.add_parser("replace", help="swap one code block in a doc for the image")
    p.add_argument("doc")
    p.add_argument("--block", required=True, help="the block's id, as find lists it")
    p.add_argument("--spec", required=True)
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
