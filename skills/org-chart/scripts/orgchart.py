#!/usr/bin/env python3
"""Turn a list of people into an org chart for a Whimsical board.

    python3 orgchart.py columns <export.csv>
    python3 orgchart.py import <export.csv> --name COL [COL] --manager COL [--id COL] [--title COL]
                               [--department COL] [--location COL] [--type COL] [--photo COL]
                               [--only COL=VALUE]
                               [--source NAME] [--as-of YYYY-MM-DD] --out people.json
    python3 orgchart.py check <people.json>
    python3 orgchart.py layout <people.json> --out <plan.json> [--root ID] [--depth N]
    python3 orgchart.py call <plan.json> N [N ...]

people.json is the contract (references/people-format.md): everyone once, keyed by an id, with the
id of the person they report to. `columns` sums up a spreadsheet export's columns, `import` writes
people.json from it with the columns the agent picked; `check` checks it, however it was written;
`layout` places every card and line; `call` prints the plan's calls, one a line, to send as they are.

The layout is the usual org chart, top down, made compact the way org chart tools make it:

1. People with nobody reporting to them are stacked in a column under their manager, joined by
   one line down its left side, instead of standing in a row as wide as the team.
2. Managers who report to a manager stand side by side under them, joined by a bar, each with
   their own part of the chart under them.
3. A manager with both keeps the column under them and the row of managers to its right.

When anyone has a photo, every card gets a circle with the person's initials on its left, and
their photo over it. Circles and photos hold no lines, so they come after the chart, in calls of
their own: the circles, then the photos, 10 a call, the most one call takes. A photo that can't be
fetched loses only itself, and its initials show instead.

The plan is a list of calls to send in order, each a list of edit operations: first the chart
(the key, the cards, then the lines), then the circles and photos, if any. Its summary says what
each call holds, and how many of each kind of object the board has once they're all sent.
"""

import argparse
import csv
import io
import json
import re
import sys
from pathlib import Path

FIELDS = ("name", "title", "manager", "department", "location", "type", "vacant", "url", "photo")
TYPES = ("employee", "contractor")
FEW_VALUES = 12              # a column with no more values than this shows them, in `columns`

CARD_W, CARD_H = 240, 80
PHOTO_CARD_H = 88            # a card with a photo: the name and a title on two lines beside it
PHOTO, PHOTO_PAD = 56, 12    # the photo's size, and its margin in the card
PHOTOS_PER_CALL = 10         # the most images one edit call takes
STACK_GAP = 16               # between two cards of a column
INDENT = 40                  # a column's left edge, right of its manager's
SPINE = 20                   # the line down a column, right of its manager's left edge
ROW_GAP = 72                 # between a manager and the people under them
SIBLING_GAP = 40             # between two managers side by side
ROOT_GAP = 160               # between two charts, when several people report to nobody
MAX_OPS = 500                # what one edit call takes
# Department colours, the biggest department first. Whimsical fills shapes with a pale tint of
# each, so names stay readable on all of them.
PALETTE = ["blue", "green", "purple", "orange", "yellow", "red", "whimsy-blue"]
OTHER = "silver"             # every department past the palette, and people with none
KEY_ROW, KEY_SWATCH = 40, (40, 24)


def fail(message):
    sys.exit(f"orgchart: {message}")


def plural(n, word):
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


# --- import: a spreadsheet export into people.json ------------------------------------------------

def read_rows(path):
    """The rows of a CSV export, as dicts by column name. Spreadsheet apps write UTF-8 with a byte
    order mark, or Windows-1252; some write semicolons or tabs between columns."""
    raw = Path(path).read_bytes()
    for encoding in ("utf-8-sig", "cp1252"):
        try:
            text = raw.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    else:
        fail(f"can't read {path} as text; save it as CSV (UTF-8) and try again")
    try:
        dialect = csv.Sniffer().sniff(text[:8192], delimiters=",;\t")
    except csv.Error:
        dialect = csv.excel
    reader = csv.DictReader(io.StringIO(text), dialect=dialect)
    if not reader.fieldnames:
        fail(f"{path} is empty")
    reader.fieldnames = [c.strip() for c in reader.fieldnames]
    return reader.fieldnames, list(reader)


def norm(value):
    """A name or id as matching sees it: case and extra spaces don't count."""
    return " ".join(str(value or "").split()).casefold()


def initials(name):
    words = [w for w in re.split(r"[\s-]+", name) if w and w[0].isalpha()]
    return "".join(w[0].upper() for w in (words[:1] + words[1:][-1:]))


def slug(name):
    return re.sub(r"[\W_]+", "-", norm(name)).strip("-") or "person"     # letters of any alphabet


def import_people(path, cols, only=(), source=None, as_of=None):
    """Read an export with the columns the agent picked. Returns people.json's content and a
    report: what was left out and why, and the managers that matched no one."""
    columns, rows = read_rows(path)
    wanted = [c for key in ("id", "title", "department", "location", "type", "photo") if cols.get(key)
              for c in [cols[key]]] + cols["name"] + [cols["manager"]]
    wanted += [f.split("=", 1)[0].strip() for f in only]
    for c in wanted:
        if c not in columns:
            fail(f"there's no column {c!r}; the columns are: {', '.join(columns)}")
    filters = []
    for f in only:
        if "=" not in f:
            fail(f"--only {f!r}: write it COLUMN=VALUE, such as 'Employment status=Active'")
        c, v = f.split("=", 1)
        filters.append((c.strip(), {norm(x) for x in v.split("|")}))

    def cell(row, c):
        return " ".join(str(row.get(c) or "").split())

    report = {"rows": len(rows), "left_out": {}, "matched_by_name": 0, "not_found": {}, "ambiguous": {}}
    kept = []
    for n, row in enumerate(rows, start=2):                      # row 1 is the header
        miss = next((c for c, vs in filters if norm(row.get(c)) not in vs), None)
        name = " ".join(cell(row, c) for c in cols["name"] if cell(row, c))
        why = f"{miss} is {cell(row, miss) or 'empty'}" if miss else None if name else "no name"
        if why:
            report["left_out"][why] = report["left_out"].get(why, 0) + 1
        else:
            kept.append((n, row, name))

    people, by_name, seen = {}, {}, {}
    for n, row, name in kept:
        if cols.get("id"):
            pid = cell(row, cols["id"])
            if not pid:
                fail(f"row {n} ({name}) has no {cols['id']!r}; fill it in, or leave the row out with --only")
            pid = pid.lower() if "@" in pid else pid
        else:
            pid = slug(name)
            if pid in people:
                pid = f"{pid}-{n}"
        if pid in seen:
            fail(f"rows {seen[pid]} and {n} have the same id {pid!r}; an id is one person's")
        seen[pid] = n
        person = {"name": name}
        for key in ("title", "department", "location"):
            if cols.get(key) and cell(row, cols[key]):
                person[key] = cell(row, cols[key])
        if cols.get("type") and "contract" in norm(row.get(cols["type"])):
            person["type"] = "contractor"
        if cols.get("photo") and cell(row, cols["photo"]).startswith("https://"):
            person["photo"] = cell(row, cols["photo"])
        person["manager"] = cell(row, cols["manager"]) or None
        people[pid] = person
        by_name.setdefault(norm(name), []).append(pid)

    ids = {norm(p): p for p in people}
    for pid, person in people.items():
        raw = person["manager"]
        if raw is None:
            continue
        key = norm(raw)
        if key in ids:
            person["manager"] = ids[key]
            continue
        if "," in key and key.count(",") == 1:                    # "Park, Ada"
            last, first = (x.strip() for x in key.split(","))
            key = f"{first} {last}" if f"{first} {last}" in by_name else key
        matches = by_name.get(key, [])
        if len(matches) == 1:
            person["manager"] = matches[0]
            report["matched_by_name"] += 1
        elif matches:
            report["ambiguous"].setdefault(raw, {"people": matches, "their_reports": []})["their_reports"].append(pid)
        else:
            report["not_found"].setdefault(raw, []).append(pid)
    report["people"] = len(people)
    doc = {"source": {"name": source or Path(path).name}, "people": people}
    if as_of:                     # only a date the user gave: an export's date isn't in it
        doc["source"]["as_of"] = as_of
    return doc, report


def columns(path):
    """Each column of an export: how many rows fill it, and its values when there are few, such as
    a status or a department. Columns with many values (names, emails, pay) aren't shown."""
    names, rows = read_rows(path)
    out = {}
    for c in names:
        values = [" ".join(str(r.get(c) or "").split()) for r in rows]
        filled = [v for v in values if v]
        counts = {}
        for v in filled:
            counts[v] = counts.get(v, 0) + 1
        col = {"filled": len(filled)}
        if counts and len(counts) <= FEW_VALUES:
            col["values"] = dict(sorted(counts.items(), key=lambda kv: -kv[1]))
        else:
            col["different"] = len(counts)
        out[c] = col
    return {"rows": len(rows), "columns": out}


# --- check: people.json, however it was written ---------------------------------------------------

def load_people(path):
    try:
        doc = json.loads(Path(path).read_text())
    except (OSError, json.JSONDecodeError) as error:
        fail(f"can't read {path}: {error}")
    return check_people(doc)


def check_people(doc):
    """Every problem with people.json at once, so they can all be fixed in one go."""
    people = doc.get("people") if isinstance(doc, dict) else None
    if not isinstance(people, dict) or not people:
        fail("people.json has no people")
    errors = []
    for pid, p in people.items():
        if not isinstance(p, dict):
            errors.append(f"{pid} isn't an object with a name")
            continue
        extra = sorted(set(p) - set(FIELDS))
        if extra:
            errors.append(f"{pid} has {', '.join(extra)}: take them out; a person takes only {', '.join(FIELDS)}")
        if not str(p.get("name") or "").strip():
            errors.append(f"{pid} has no name")
        if p.get("type", "employee") not in TYPES:
            errors.append(f"{pid} has type {p['type']!r}; use employee or contractor")
        if "vacant" in p and not isinstance(p["vacant"], bool):
            errors.append(f"{pid} has vacant {p['vacant']!r}; use true or false")
        for key in ("url", "photo"):
            if p.get(key) and not str(p[key]).startswith("https://"):
                errors.append(f"{pid} has {key} {p[key]!r}; give its https:// address, or leave it out")
        m = p.get("manager")
        if m is None:
            continue
        if m == pid:
            errors.append(f"{pid} is their own manager")
        elif m not in people:
            errors.append(f"{pid}'s manager {m!r} isn't anyone's id: give the manager's id, or null if "
                          "they're not in the source (say so in the report)")
    if not errors:
        errors += loops(people)
    if errors:
        fail(f"{plural(len(errors), 'problem')} in people.json:\n  " + "\n  ".join(errors))
    return doc


def loops(people):
    """People who end up reporting to each other, each loop named once."""
    found, done = [], set()
    for start in people:
        chain, at = [], start
        while at is not None and at not in done and at not in chain:
            chain.append(at)
            at = people[at].get("manager")
        if at in chain:
            cycle = chain[chain.index(at):]
            found.append("a loop: " + " -> ".join(people[x]["name"] for x in cycle + [at])
                         + "; one of them reports to someone else")
        done.update(chain)
    return found


class Org:
    """The tree people.json describes: who reports to whom, in the source's order."""

    def __init__(self, doc):
        self.doc, self.people = doc, doc["people"]
        self.reports = {p: [] for p in self.people}
        self.roots = []
        for pid, p in self.people.items():
            (self.reports[p["manager"]] if p.get("manager") else self.roots).append(pid)
        # Managers first, then the rest, each by title then name: the same chart on every run
        for pid in self.reports:
            self.reports[pid].sort(key=self.order)
        self.roots.sort(key=lambda r: -self.size(r))
        self.depth = {}
        stack = [(r, 0) for r in self.roots]
        while stack:
            pid, d = stack.pop()
            self.depth[pid] = d
            stack += [(c, d + 1) for c in self.reports[pid]]

    def order(self, pid):
        p = self.people[pid]
        return (not self.reports[pid], bool(p.get("vacant")), p.get("title") or "", p["name"])

    def size(self, pid):
        """How many people are under pid, all levels down."""
        return sum(1 + self.size(c) for c in self.reports[pid])

    def summary(self):
        people = self.people
        depts = {}
        for p in people.values():
            d = p.get("department") or "(none)"
            depts[d] = depts.get(d, 0) + 1
        widest = max(people, key=lambda p: len(self.reports[p]))
        out = {
            "people": len(people),
            "top": [people[r]["name"] for r in self.roots],
            "levels": 1 + max(self.depth.values()),
            "most_direct_reports": f"{people[widest]['name']}, {len(self.reports[widest])}",
            "departments": dict(sorted(depts.items(), key=lambda kv: -kv[1])),
            "contractors": sum(p.get("type") == "contractor" for p in people.values()),
            "open_roles": sum(bool(p.get("vacant")) for p in people.values()),
        }
        photos = sum(bool(p.get("photo")) for p in people.values())
        if photos:
            out["photos"] = photos
        if len(self.roots) > 1:
            out["note"] = (f"{len(self.roots)} people report to nobody: "
                           + ", ".join(people[r]["name"] for r in self.roots[:8])
                           + (", ..." if len(self.roots) > 8 else "")
                           + ". Right for co-founders; otherwise the source left out their manager.")
        return out


# --- layout: where every card and line goes ------------------------------------------------------

class Layout:
    """Lays out the chart from the bottom up: each person's block is them and everyone under them,
    as a size and the places in it, then blocks are put side by side under their manager."""

    def __init__(self, org, root=None, depth=None):
        self.org = org
        if root is not None and root not in org.people:
            fail(f"--root {root!r} isn't anyone's id")
        self.tops = [root] if root else org.roots
        self.depth = depth
        self.pos = {}                  # id -> (x, y), its card's top left
        self.lines = []                # (from id, to id, kind)
        self.cut = {}                  # id -> people under them left off by --depth
        self.colors = self.department_colors()
        self.photos = any(p.get("photo") for p in org.people.values())
        self.h = PHOTO_CARD_H if self.photos else CARD_H

    def shown(self, pid, level):
        if self.depth is not None and level >= self.depth - 1:
            if self.org.reports[pid]:
                self.cut[pid] = self.org.size(pid)
            return []
        return self.org.reports[pid]

    def block(self, pid, level=0):
        """(width, height, places): pid's card at the block's top, everyone under them below,
        places relative to the block's top left."""
        under = self.shown(pid, level)
        if not under:
            return CARD_W, self.h, {pid: (0, 0)}
        leaves = [c for c in under if not self.shown_any(c, level + 1)]
        bosses = [c for c in under if c not in leaves]
        places, top = {}, self.h + ROW_GAP
        width, height = CARD_W, self.h
        if leaves:                                        # the column under the manager
            for i, c in enumerate(leaves):
                self.shown(c, level + 1)                  # notes the people --depth leaves off
                places[c] = (INDENT, top + i * (self.h + STACK_GAP))
                self.lines.append((pid, c, "column"))
            width = INDENT + CARD_W
            height = top + len(leaves) * (self.h + STACK_GAP) - STACK_GAP
        if bosses:                                        # the row of managers
            x = width + SIBLING_GAP if leaves else 0
            for c in bosses:
                w, h, sub = self.block(c, level + 1)
                for q, (qx, qy) in sub.items():
                    places[q] = (x + qx, top + qy)
                self.lines.append((pid, c, "bar"))
                x += w + SIBLING_GAP
                height = max(height, top + h)
            width = x - SIBLING_GAP
        # Over a row of managers alone, the manager stands in the middle; with a column, over it
        places[pid] = (0, 0) if leaves else ((width - CARD_W) / 2, 0)
        return width, height, places

    def shown_any(self, pid, level):
        if self.depth is not None and level >= self.depth - 1:
            return False
        return bool(self.org.reports[pid])

    def department_colors(self):
        sizes = {}
        for p in self.org.people.values():
            if p.get("department"):
                sizes[p["department"]] = sizes.get(p["department"], 0) + 1
        ranked = sorted(sizes, key=lambda d: (-sizes[d], d))
        return {d: PALETTE[i] if i < len(PALETTE) else OTHER for i, d in enumerate(ranked)}

    def run(self):
        x = 0
        for top in self.tops:
            w, h, places = self.block(top)
            for pid, (px, py) in places.items():
                self.pos[pid] = (round(x + px), round(py))
            x += w + ROOT_GAP
        return self

    def card(self, pid):
        """A person's card: a shape, and with photos, their text beside the photo's place, and a
        circle with their initials when they have no photo."""
        p = self.org.people[pid]
        name = f"**{p['name']}**"
        if p.get("url"):
            name = f"**[{p['name']}]({p['url']})**"
        if pid in self.cut and self.photos:       # no room for a third line beside a photo
            name += f" *+{self.cut[pid]}*"
        lines = [name]
        if p.get("title"):
            lines.append(p["title"])
        if pid in self.cut and not self.photos:
            lines.append(f"*+{self.cut[pid]} more*")
        x, y = self.pos[pid]
        op = {"op": "add", "type": "shape", "shape_type": "rect", "temp_id": pid, "text": "\n".join(lines),
              "x": x, "y": y, "width": CARD_W, "height": self.h}
        if p.get("vacant"):
            op.update(color="none", deco="dashes")
        else:
            op["color"] = self.colors.get(p.get("department"), OTHER)
            # With photos, a pale tint of the colour: dark text, and photos, read on it
            op["deco"] = "dashes" if p.get("type") == "contractor" else "outline" if self.photos else "fill"
        if not self.photos:
            return [op]
        # The shape's text would run under the photo: it goes in a text beside it instead
        op["text"] = ""
        left = x + PHOTO_PAD + PHOTO + 10
        ops = [op, {"op": "add", "type": "text", "temp_id": f"{pid}-text", "text": "\n".join(lines),
                    "x": left, "y": y + 10, "width": x + CARD_W - 8 - left, "text_align": "left"}]
        return ops

    def initials(self, pid):
        """The circle under a photo, which shows when there's none or it can't be fetched."""
        p = self.org.people[pid]
        x, y = self.photo_place(pid)
        return {"op": "add", "type": "shape", "shape_type": "ellipse",
                "text": "" if p.get("vacant") else initials(p["name"]),
                "color": "none" if p.get("vacant") else OTHER, "deco": "dashes" if p.get("vacant") else "outline",
                "x": x, "y": y, "width": PHOTO, "height": PHOTO}

    def photo_place(self, pid):
        x, y = self.pos[pid]
        return x + PHOTO_PAD, y + (self.h - PHOTO) // 2

    def photo_calls(self):
        """The calls after the chart: the initials circles, then the photos over them."""
        if not self.photos:
            return []
        people = sorted(self.pos, key=lambda p: (self.pos[p][1], self.pos[p][0]))
        circles = [self.initials(pid) for pid in people]
        images = []
        for pid in people:
            if self.org.people[pid].get("photo"):
                x, y = self.photo_place(pid)
                images.append({"op": "add", "type": "image", "url": self.org.people[pid]["photo"],
                               "x": x, "y": y, "width": PHOTO, "height": PHOTO})
        return ([circles[i:i + MAX_OPS] for i in range(0, len(circles), MAX_OPS)]
                + [images[i:i + PHOTOS_PER_CALL] for i in range(0, len(images), PHOTOS_PER_CALL)])

    def line(self, a, b, kind):
        if kind == "column":     # down the column's left side, into each card's left edge
            rel = ({"rx": SPINE / CARD_W, "ry": 1}, {"rx": 0, "ry": 0.5})
        else:                    # from the bottom of the manager to the top of each manager under them
            rel = ({"rx": 0.5, "ry": 1}, {"rx": 0.5, "ry": 0})
        return {"op": "add", "type": "conn", "from_id": a, "to_id": b, "from_rel": rel[0], "to_rel": rel[1],
                "connector_type": "elbow", "color": "silver"}

    def key(self):
        """Above the chart's top left: where it's from, then a swatch for each department."""
        source = self.org.doc.get("source") or {}
        heading = " · ".join(x for x in (
            f"From {source['name']}" if source.get("name") else "",
            f"as of {source['as_of']}" if source.get("as_of") else "",
            plural(len(self.pos), "person") if len(self.pos) == 1 else f"{len(self.pos)} people",
        ) if x)
        shown = {self.org.people[p].get("department") for p in self.pos}
        rows = [(d, c) for d, c in self.colors.items() if d in shown and c != OTHER]
        if any(self.colors.get(d) == OTHER or d is None for d in shown):
            rows.append(("Other" if rows else "Everyone", OTHER))
        styles = [("Contractor", "dashes")] if any(
            self.org.people[p].get("type") == "contractor" for p in self.pos) else []
        if any(self.org.people[p].get("vacant") for p in self.pos):
            styles.append(("Open role", "vacant"))
        n = len(rows) + len(styles)
        top = -80 - KEY_ROW * (n + 1)
        w, h = KEY_SWATCH
        ops = [{"op": "add", "type": "text", "temp_id": "key-title", "text": heading, "x": 0, "y": top,
                "width": 480, "text_align": "left"}]
        ids = ["key-title"]
        for i, (label, color) in enumerate(rows + styles):
            y = top + (i + 1) * KEY_ROW
            k = f"key-{i}"
            swatch = {"op": "add", "type": "shape", "shape_type": "rect", "temp_id": k, "text": "",
                      "x": 0, "y": y, "width": w, "height": h}
            if color == "dashes":
                swatch.update(color=OTHER, deco="dashes")
            elif color == "vacant":
                swatch.update(color="none", deco="dashes")
            else:
                swatch.update(color=color, deco="outline" if self.photos else "fill")
            ops.append(swatch)
            ops.append({"op": "add", "type": "text", "temp_id": f"{k}-label", "text": label,
                        "x": w + 16, "y": y, "width": 320, "text_align": "left"})
            ids += [k, f"{k}-label"]
        ops.append({"op": "group", "ids": ids})
        return ops

    def plan(self):
        ops = self.key()
        for p in sorted(self.pos, key=lambda p: (self.pos[p][1], self.pos[p][0])):
            ops += self.card(p)
        ops += [self.line(*ln) for ln in self.lines]
        xs = [x for x, _ in self.pos.values()]
        ys = [y for _, y in self.pos.values()]
        if len(ops) > MAX_OPS:
            fail(f"the chart takes {len(ops)} operations, more than the {MAX_OPS} one edit call takes: "
                 "draw part of it, with --root (someone's part of the org) or --depth (fewer levels)")
        calls = [ops] + self.photo_calls()
        what = ["the chart: key, cards and lines"]
        for call in calls[1:]:
            what.append("photos" if call[0]["type"] == "image" else "initials circles")
        kinds = {"shape": "shape", "text": "text", "conn": "connector", "image": "attachment"}
        expect = {k: 0 for k in kinds.values()}
        for call in calls:
            for op in call:
                if op.get("type") in kinds:
                    expect[kinds[op["type"]]] += 1
        summary = {
            "people": len(self.pos),
            "left_off": sum(self.cut.values()),
            "size": {"width": max(xs) + CARD_W - min(xs), "height": max(ys) + self.h - min(ys)},
            "calls": [f"{i}: {w}, {len(c)} operations" for i, (w, c) in enumerate(zip(what, calls))],
            "expect": {k: v for k, v in expect.items() if v},
        }
        return {"summary": summary, "calls": calls}


def layout(path, root=None, depth=None):
    if depth is not None and depth < 1:
        fail("--depth is how many levels to show, 1 or more")
    org = Org(load_people(path))
    return Layout(org, root, depth).run().plan()


# --- The command line ----------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("columns", help="sum up a CSV export's columns, to pick them for import")
    p.add_argument("export")

    p = sub.add_parser("import", help="write people.json from a CSV export, with the columns you pick")
    p.add_argument("export")
    p.add_argument("--name", nargs="+", required=True, help="the name's column, or first and last name columns")
    p.add_argument("--manager", required=True, help="the manager's column: their id (best) or name")
    p.add_argument("--id", help="each person's id column, such as their work email (best) or employee id")
    for key in ("title", "department", "location", "type"):
        p.add_argument(f"--{key}")
    p.add_argument("--photo", help="a column of photo addresses (https://), if the export has one")
    p.add_argument("--only", action="append", default=[], metavar="COLUMN=VALUE",
                   help="keep only rows with this value (VALUE|VALUE for either), such as 'Status=Active'")
    p.add_argument("--source", help="what the people came from, such as Rippling (default: the file's name)")
    p.add_argument("--as-of", help="the date the export is from, YYYY-MM-DD, if the user says")
    p.add_argument("--out", required=True)

    p = sub.add_parser("check", help="check people.json and sum it up")
    p.add_argument("people")

    p = sub.add_parser("layout", help="lay out people.json and write the plan")
    p.add_argument("people")
    p.add_argument("--root", help="draw only this person and everyone under them")
    p.add_argument("--depth", type=int, help="draw this many levels; cards below say how many more")
    p.add_argument("--out", help="write the plan here instead of printing it")

    p = sub.add_parser("call", help="print the plan's calls, one a line, to send as they are")
    p.add_argument("plan")
    p.add_argument("n", type=int, nargs="+", help="the calls' numbers, from 0, as the layout's summary lists them")

    args = parser.parse_args()
    if args.command == "columns":
        print(json.dumps(columns(args.export), indent=1, ensure_ascii=False))
    elif args.command == "call":
        try:
            calls = json.loads(Path(args.plan).read_text())["calls"]
        except (OSError, json.JSONDecodeError, KeyError, TypeError) as error:
            fail(f"can't read the calls in {args.plan}: {error}; lay it out again")
        for n in args.n:
            if not 0 <= n < len(calls):
                fail(f"the plan has calls 0 to {len(calls) - 1}")
        for n in args.n:
            print(json.dumps(calls[n], separators=(",", ":"), ensure_ascii=False))
    elif args.command == "import":
        out = Path(args.out)
        if out.exists():
            fail(f"{out} already exists; it may hold changes. Give another --out, or delete it first")
        out.parent.mkdir(parents=True, exist_ok=True)
        cols = {k: getattr(args, k) for k in ("name", "manager", "id", "title", "department", "location", "type",
                                              "photo")}
        doc, report = import_people(args.export, cols, args.only, args.source, args.as_of)
        out.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
        if report["not_found"] or report["ambiguous"]:
            report["next"] = ("Fix each manager below in people.json: the id of the person they mean, or null "
                              "if they're not in the export. Then run check.")
        print(json.dumps({k: v for k, v in report.items() if v or k in ("rows", "people")}, indent=1,
                         ensure_ascii=False))
    elif args.command == "check":
        print(json.dumps(Org(load_people(args.people)).summary(), indent=1, ensure_ascii=False))
    else:
        plan = layout(args.people, args.root, args.depth)
        text = json.dumps(plan, indent=1, ensure_ascii=False)
        if args.out:
            Path(args.out).parent.mkdir(parents=True, exist_ok=True)
            Path(args.out).write_text(text + "\n")
            print(json.dumps(plan["summary"], indent=1, ensure_ascii=False))
        else:
            print(text)


if __name__ == "__main__":
    main()
