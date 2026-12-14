#!/usr/bin/env python3
"""Turn your reading of a written process into a swimlane process map for a Whimsical board.

    python3 procmap.py check <process.json>
    python3 procmap.py build <process.json> [--direction left-right|top-down] [--lines]
    python3 procmap.py sop <process.json> [--board-url <url>]

process.json is the contract (references/process-format.md): the lanes (who does the work), the
steps in them, the links between steps, what the source leaves unclear, and the lines of the
source each one comes from. `check` checks it, and reads the source to find the decisions, waits
and approvals no step covers. `build` writes the swimlane chart Whimsical draws, in Mermaid's
`swimlane-beta` syntax: a lane per role, team or system, each kind of step its own shape and
colour, the ways back dotted. It also prints the text to put above the chart: where the process
comes from, a key to the colours and what the source doesn't say. `sop` writes the process back
as a short numbered procedure, in Markdown.

The script never calls Whimsical or reads anything but process.json and the source file it names.
"""

import argparse
import json
import re
import sys
from pathlib import Path

#            Mermaid shape  colours (Whimsical snaps them to its theme)
KINDS = {
    "start":      ('(["', '"])', "fill:#e3cff3,stroke:#730fc3"),
    "step":       ('["', '"]',   "fill:#ffffff,stroke:#b0b8c1"),
    "decision":   ('{"', '"}',   "fill:#fff3bf,stroke:#fab005"),
    "wait":       ('{{"', '"}}', "fill:#ffe8cc,stroke:#fd7e14"),
    "subprocess": ('[["', '"]]', "fill:#d4e7f7,stroke:#2987d7,stroke-dasharray:5 5"),
    "end":        ('(["', '"])', "fill:#d3f9d8,stroke:#2f9e44"),
    "gap":        ('["', '"]',   "fill:#ffffff,stroke:#e03131,stroke-dasharray:5 5"),
}
FAILURE = "fill:#ffe3e3,stroke:#e03131"              # an end with "failure": true
KEY = [                                              # the key above the chart, for the kinds it has
    ("start", "Purple: where it starts"),
    ("decision", "Yellow: a decision"),
    ("wait", "Orange: a wait"),
    ("subprocess", "Dashed blue: a process of its own"),
    ("end", "Green: where it ends"),
    ("failure", "Red: it ends without the outcome"),
    ("gap", "Dashed red: what the source doesn't say"),
    ("back", "A dotted arrow goes back to an earlier step"),
]
TERMINAL = {"end", "gap"}
SINGLE_EXIT = {"start", "step", "wait", "subprocess"}
UNSAID = "Not said who"                              # the lane of steps whose owner the source doesn't name

TOP_FIELDS = {"title", "source", "lanes", "steps", "links", "unclear", "skipped"}
SOURCE_FIELDS = {"kind", "file", "name", "url", "date"}
SOURCE_KINDS = ("doc", "thread", "transcript", "text")
LANE_FIELDS = {"id", "label"}
STEP_FIELDS = {"id", "kind", "lane", "label", "lines", "failure"}
LINK_FIELDS = {"from", "to", "label", "lines"}
UNCLEAR_FIELDS = {"about", "what", "lines"}
SKIP_FIELDS = {"lines", "why"}
DIRECTIONS = {"left-right": "LR", "top-down": "TB"}      # the first is the default

MAX_LABEL, MAX_LABEL_LINES, MAX_DECISION, MAX_LANE = 80, 3, 40, 40
MAX_STEPS, WARN_STEPS = 60, 35
MAX_LANES, WARN_LANES = 15, 8
MAX_CUES = 25
ID = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")
# Words that mark a decision, a wait or an approval in a written process. A line of the source with
# one is a place the process can branch or stop; `check` lists those no step, link or unclear entry
# covers.
CUE = re.compile(
    r"\b(?:if|unless|otherwise|else|in case|depending on|until|wait(?:s|ing|ed)?|escalat\w*|approv\w*|"
    r"reject\w*|declin\w*|refus\w*|sign(?:s|ed)?[- ]off|deadline|within \d+)\b", re.I)
ANSWER = re.compile(r"\s*(?:yes|no|otherwise|else|if|when|approved|rejected)\b", re.I)
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE = re.compile(r"(?<![\w.])\+?\d[\d ().-]{8,}\d(?![\w.])")
WORD = re.compile(r"[^\W\d_]{3,}|\d[\d,.]*\d|\d")
STOP = {"that", "this", "with", "from", "they", "them", "their", "then", "than", "into", "have", "will",
        "when", "what", "which", "your", "were", "been", "does", "done", "should", "would", "could", "also",
        "only", "each", "every", "there", "here", "about", "after", "before", "once", "the", "and", "for",
        "its", "not", "but", "you", "our", "who", "how", "can", "any", "all", "has", "had", "was", "are"}


def fail(message):
    sys.exit(f"procmap: {message}")


def plural(n, word):
    return f"{n} {word}" if n == 1 else f"{n} {word}es" if word.endswith(("ch", "sh")) else f"{n} {word}s"


def span(value, where, problems):
    """A `lines` value, a line or [first, last], as (first, last); None if missing or wrong."""
    if value is None:
        return None
    if isinstance(value, int) and not isinstance(value, bool) and value > 0:
        return value, value
    if (isinstance(value, list) and len(value) == 2 and all(isinstance(v, int) and not isinstance(v, bool)
                                                            for v in value) and 0 < value[0] <= value[1]):
        return value[0], value[1]
    problems.append(f"{where}: `lines` is a line number or [first, last], with first <= last")
    return None


def unknown(fields, allowed, where, problems):
    extra = sorted(set(fields) - allowed)
    if extra:
        problems.append(f"{where}: unknown field {', '.join(map(repr, extra))}; "
                        f"it takes {', '.join(sorted(allowed))}")


def text_ok(value):
    return isinstance(value, str) and value.strip() != ""


def stems(text):
    """The words of a text worth comparing, cut to their first five letters (approve, approval)."""
    return {re.sub(r"[,.]", "", w.lower())[:5] for w in WORD.findall(text or "") if w.lower() not in STOP}


# --- reading and checking ---------------------------------------------------------------------------

def load(path):
    try:
        process = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        fail(f"{path}: no such file")
    except json.JSONDecodeError as e:
        fail(f"{path}: not valid JSON ({e.msg}, line {e.lineno}); fix it and check again")
    if not isinstance(process, dict):
        fail(f"{path}: it holds a JSON object with `lanes`, `steps` and `links`; see references/process-format.md")
    return process


def read_source(source, folder):
    """The source's lines, or None and why not."""
    file = source.get("file")
    if not file:
        return None, None
    path = Path(file)
    if not path.is_file() and folder is not None and (Path(folder) / file).is_file():
        path = Path(folder) / file
    try:
        return path.read_text(encoding="utf-8", errors="replace").splitlines(), None
    except OSError:
        return None, (f"can't read {file}, so the lines aren't checked and the decisions it holds aren't "
                      "looked for; give its path from the folder you were started in")


def check_process(process, folder=None):
    """Every problem with a process, and what's worth knowing about it.

    Returns (problems, warnings, facts). Problems stop it being drawn; warnings are for the agent to
    look at; facts sum it up, and hold what `build` and `sop` need.
    """
    problems, warnings = [], []
    unknown(process, TOP_FIELDS, "process.json", problems)
    if not text_ok(process.get("title")):
        problems.append("`title` is what the process is called, in a few words (\"Purchase requests\")")

    source = process.get("source") or {}
    if not isinstance(source, dict):
        problems.append("`source` is an object: kind, file, name, url, date")
        source = {}
    unknown(source, SOURCE_FIELDS, "source", problems)
    if "kind" in source and source["kind"] not in SOURCE_KINDS:
        problems.append(f"source: `kind` is one of {', '.join(SOURCE_KINDS)}, not {source['kind']!r}")
    text, unreadable = read_source(source, folder)
    if unreadable:
        warnings.append(unreadable)

    def lines_of(value, where):
        lines = span(value, where, problems)
        if lines and text is not None and lines[1] > len(text):
            problems.append(f"{where}: line {lines[1]} is past the end of {source['file']}, "
                            f"which has {len(text)} lines")
            return None
        return lines

    # Lanes
    lanes, lane_order = {}, []
    raw_lanes = process.get("lanes")
    if not isinstance(raw_lanes, list) or not raw_lanes:
        problems.append("`lanes` lists who does the work, each {id, label}: a role, a team or a system")
        raw_lanes = []
    for i, lane in enumerate(raw_lanes):
        where = f"lane {i + 1}"
        if not isinstance(lane, dict):
            problems.append(f"{where}: a lane is an object with id and label")
            continue
        lid = lane.get("id")
        if not isinstance(lid, str) or not ID.match(lid):
            problems.append(f"{where}: `id` is a short name of letters, digits and _, like finance")
            continue
        where = f"lane {lid}"
        unknown(lane, LANE_FIELDS, where, problems)
        if lid in lanes:
            problems.append(f"{where}: the id is used twice; give each lane its own")
            continue
        label = lane.get("label")
        if not text_ok(label):
            problems.append(f"{where}: needs a `label`, the role, team or system (\"Finance\")")
            label = lid
        elif len(label) > MAX_LANE or "\n" in label:
            problems.append(f"{where}: keep the label to one line of {MAX_LANE} characters")
        elif label.strip().lower() in {lanes[x].lower() for x in lanes}:
            problems.append(f"{where}: another lane is called {label!r}; give each its own name")
        lanes[lid] = label
        lane_order.append(lid)
    if len(lane_order) > MAX_LANES:
        problems.append(f"{len(lane_order)} lanes is more than a map can show readably ({MAX_LANES} at most): "
                        "merge the roles that do little into their team, or map a part of the process")
    elif len(lane_order) > WARN_LANES:
        warnings.append(f"{len(lane_order)} lanes is a lot to read; see whether some roles belong to one team")

    # Steps
    steps, order = {}, []
    raw_steps = process.get("steps")
    if not isinstance(raw_steps, list) or not raw_steps:
        problems.append("`steps` lists what happens; see references/process-format.md")
        raw_steps = []
    for i, step in enumerate(raw_steps):
        where = f"step {i + 1}"
        if not isinstance(step, dict):
            problems.append(f"{where}: a step is an object with id, kind, lane and label")
            continue
        sid = step.get("id")
        if not isinstance(sid, str) or not ID.match(sid):
            problems.append(f"{where}: `id` is a short name of letters, digits and _, like check_budget")
            continue
        where = f"step {sid}"
        unknown(step, STEP_FIELDS, where, problems)
        if sid in steps:
            problems.append(f"{where}: the id is used twice; give each step its own")
            continue
        kind = step.get("kind")
        if kind not in KINDS:
            problems.append(f"{where}: `kind` is one of {', '.join(KINDS)}, not {kind!r}")
        label = step.get("label")
        if not text_ok(label):
            problems.append(f"{where}: needs a `label`, what happens, in the source's words")
            label = ""
        elif len(label) > MAX_LABEL or label.count("\n") >= MAX_LABEL_LINES:
            problems.append(f"{where}: the label is {len(label)} characters on {label.count(chr(10)) + 1} lines; "
                            f"keep it to {MAX_LABEL} on {MAX_LABEL_LINES}, and split the rest into a step of its own")
        elif kind == "decision" and len(label) > MAX_DECISION:
            warnings.append(f"{where}: a {len(label)}-character question makes a big diamond; shorten it")
        if kind == "decision" and label and not label.rstrip().endswith("?"):
            warnings.append(f"{where}: a decision asks a question its links answer; end it with ?")
        lane = step.get("lane")
        if lane is not None and lane not in lanes:
            problems.append(f"{where}: there's no lane {lane!r}; add it to `lanes`, or leave `lane` out "
                            "if the source doesn't say who does it")
            lane = None
        if kind == "decision" and lane is None and "lane" not in step:
            warnings.append(f"{where}: a decision with no lane goes in \"{UNSAID}\"; a rule nobody is named "
                            "for, like a threshold, belongs in the lane that has the work at that point")
        if "failure" in step and (kind != "end" or not isinstance(step["failure"], bool)):
            problems.append(f"{where}: `failure: true` only goes on an end")
        lines = lines_of(step.get("lines"), where)
        steps[sid] = {"kind": kind, "lane": lane, "label": label, "lines": lines,
                      "failure": step.get("failure") is True}
        order.append(sid)

    starts = [s for s in order if steps[s]["kind"] == "start"]
    if steps and not starts:
        problems.append("the process has no start step; give it one for what sets it off")
    if steps and not any(steps[s]["kind"] == "end" for s in order):
        problems.append("the process has no end step; give each way it finishes one")
    if len(order) > MAX_STEPS:
        problems.append(f"{len(order)} steps is more than a map can show readably ({MAX_STEPS} at most): "
                        "fold small steps together, make a part a subprocess, or map one stage at a time")
    elif len(order) > WARN_STEPS:
        warnings.append(f"{len(order)} steps is a lot to read; see what could be folded together")
    used_lanes = {steps[s]["lane"] for s in order}
    for lid in lane_order:
        if lid not in used_lanes:
            problems.append(f"lane {lid}: no step is in it; take it out, or give it its steps")

    # Links
    out, into = {s: [] for s in order}, {s: [] for s in order}
    links, seen = [], set()
    raw_links = process.get("links")
    if not isinstance(raw_links, list):
        problems.append("`links` is a list of arrows, each {from, to}")
        raw_links = []
    for i, link in enumerate(raw_links):
        where = f"link {i + 1}"
        if not isinstance(link, dict):
            problems.append(f"{where}: a link is an object with from and to")
            continue
        unknown(link, LINK_FIELDS, where, problems)
        a, b = link.get("from"), link.get("to")
        where = f"link {a} -> {b}"
        if a not in steps or b not in steps:
            missing = [x for x in (a, b) if x not in steps]
            problems.append(f"{where}: there's no step {', '.join(map(repr, missing))}")
            continue
        label = link.get("label")
        if label is not None and not text_ok(label):
            problems.append(f"{where}: a `label` is text; leave it out if there's none")
            label = None
        elif label and (len(label) > MAX_LANE or "\n" in label):
            problems.append(f"{where}: keep the label to one line of {MAX_LANE} characters")
        if (a, b, label) in seen:
            problems.append(f"{where}: this link is listed twice")
            continue
        seen.add((a, b, label))
        if steps[b]["kind"] == "start":
            problems.append(f"{where}: nothing links into a start; link to the step after it")
        lines = lines_of(link.get("lines"), where)
        links.append({"from": a, "to": b, "label": label, "lines": lines})
        out[a].append(len(links) - 1)
        into[b].append(len(links) - 1)

    for sid in order:
        kind, exits = steps[sid]["kind"], out[sid]
        unlabelled = [links[i]["to"] for i in exits if not links[i]["label"]]
        if kind == "end" and exits:
            problems.append(f"step {sid}: an end is where the process stops; it has no links out")
        elif kind == "gap" and len(exits) > 1:
            problems.append(f"step {sid}: a gap has at most one link out, to what the source says happens after it")
        elif kind in SINGLE_EXIT and not exits:
            problems.append(f"step {sid}: leads nowhere; link it to what happens next, make it an end, "
                            "or link it to a gap if the source doesn't say")
        elif kind in SINGLE_EXIT and len(exits) > 1 and any(ANSWER.match(links[i]["label"] or "") for i in exits):
            warnings.append(f"step {sid}: its {len(exits)} links out happen at once, but their labels read like "
                            "answers; if only one of them happens, make the choice a decision step")
        elif kind == "decision" and len(exits) < 2:
            problems.append(f"step {sid}: a decision has two or more links out, each labelled with its answer; "
                            "if the source gives one outcome only, link the other answer to a gap")
        elif kind == "decision" and unlabelled:
            problems.append(f"step {sid}: label its links to {', '.join(unlabelled)} with the answer (Yes, No, a case)")

    # What the source leaves unclear
    unclear = []
    raw_unclear = process.get("unclear") or []
    if not isinstance(raw_unclear, list):
        problems.append("`unclear` is a list of {what, about, lines}")
        raw_unclear = []
    for i, item in enumerate(raw_unclear):
        where = f"unclear {i + 1}"
        if not isinstance(item, dict):
            problems.append(f"{where}: an entry is {{what, about, lines}}")
            continue
        unknown(item, UNCLEAR_FIELDS, where, problems)
        if not text_ok(item.get("what")):
            problems.append(f"{where}: say `what` the source leaves unclear, as a question or a sentence")
            continue
        about = item.get("about")
        if about is not None and about not in steps:
            problems.append(f"{where}: `about` names a step, and there's no step {about!r}")
        unclear.append({"what": item["what"].strip(), "about": about, "lines": lines_of(item.get("lines"), where)})

    skipped = []
    raw_skipped = process.get("skipped") or []
    if not isinstance(raw_skipped, list):
        problems.append("`skipped` is a list of {lines, why}")
        raw_skipped = []
    for i, skip in enumerate(raw_skipped):
        where = f"skipped {i + 1}"
        if not isinstance(skip, dict):
            problems.append(f"{where}: an entry is {{lines, why}}")
            continue
        unknown(skip, SKIP_FIELDS, where, problems)
        lines = lines_of(skip.get("lines"), where)
        if not lines:
            problems.append(f"{where}: needs the `lines` left out")
            continue
        if not text_ok(skip.get("why")):
            problems.append(f"{where}: say `why` the lines are left out, like `small talk`")
        skipped.append({"lines": lines, "why": skip.get("why", "")})

    for where, value in labels(process):
        if EMAIL.search(value):
            warnings.append(f"{where}: holds an email address; a board is shared, so write the role instead")
        elif PHONE.search(value):
            warnings.append(f"{where}: holds what looks like a phone number; write who to call instead")

    facts = {"title": process.get("title") or "", "source": source, "lanes": lanes, "lane_order": lane_order,
             "steps": steps, "order": order, "links": links, "out": out, "into": into, "unclear": unclear,
             "skipped": skipped, "back": set(), "questions": [], "handoffs": [], "text": text}
    if problems:
        return problems, warnings, facts

    reached, back = walk(starts, order, links, out)
    unreached = [s for s in order if s not in reached]
    if unreached:
        them = "it" if len(unreached) == 1 else "them"
        problems.append(f"no start leads to {', '.join(unreached)}: link {them} from the step before, "
                        "or give them a start of their own if something else sets them off")
        return problems, warnings, facts
    stuck = [s for s in order if not reaches(s, TERMINAL, steps, links, out)]
    if stuck:
        warnings.append(f"no end can be reached from {', '.join(stuck)}: a loop with no way out. "
                        "Link its way out, or to a gap if the source doesn't say")

    facts["back"] = back
    facts["lane_of"] = lane_of(steps, order, links, into)
    facts["handoffs"] = [i for i, link in enumerate(links)
                         if facts["lane_of"][link["from"]] != facts["lane_of"][link["to"]]]
    facts["questions"] = questions(facts)
    warnings.extend(wording(facts))
    warnings.extend(coverage(facts))
    return problems, warnings, facts


def labels(process):
    """Every label on the map, with where it is."""
    for key in ("lanes", "steps", "links"):
        for i, item in enumerate(process.get(key) or []):
            if isinstance(item, dict) and isinstance(item.get("label"), str):
                yield f"{key[:-1]} {item.get('id') or i + 1}", item["label"]
    for i, item in enumerate(process.get("unclear") or []):
        if isinstance(item, dict) and isinstance(item.get("what"), str):
            yield f"unclear {i + 1}", item["what"]


def walk(starts, order, links, out):
    """The steps the starts lead to, and the links that go back to a step on the way to them: a way
    round, like sending a request back to be changed. Depth first, in the order links are written."""
    reached, back = set(), set()
    for start in starts:
        if start in reached:
            continue
        on_path = {start}
        reached.add(start)
        stack = [(start, iter(out[start]))]
        while stack:
            node, exits = stack[-1]
            nxt = next(exits, None)
            if nxt is None:
                stack.pop()
                on_path.discard(node)
                continue
            target = links[nxt]["to"]
            if target in on_path:
                back.add(nxt)
            elif target not in reached:
                reached.add(target)
                on_path.add(target)
                stack.append((target, iter(out[target])))
    return reached, back


def reaches(sid, kinds, steps, links, out):
    seen, todo = {sid}, [sid]
    while todo:
        node = todo.pop()
        if steps[node]["kind"] in kinds:
            return True
        for i in out[node]:
            target = links[i]["to"]
            if target not in seen:
                seen.add(target)
                todo.append(target)
    return False


def lane_of(steps, order, links, into):
    """Each step's lane: its own; a gap without one sits with the step that leads to it; anything else
    without one goes in the lane for steps the source doesn't say who does."""
    lanes = {}
    for sid in order:
        if steps[sid]["lane"]:
            lanes[sid] = steps[sid]["lane"]
    for _ in order:                       # gaps after gaps take their lane from further back
        for sid in order:
            if sid not in lanes and steps[sid]["kind"] == "gap":
                before = [lanes.get(links[i]["from"]) for i in into[sid]]
                before = [lane for lane in before if lane]
                if before:
                    lanes[sid] = before[0]
    return {sid: lanes.get(sid) for sid in order}


def questions(facts):
    """What the source leaves unclear: steps with no owner, gaps, then the agent's own entries."""
    steps, out = facts["steps"], []
    for sid in facts["order"]:
        step = steps[sid]
        if step["kind"] == "gap":
            out.append(step["label"].replace("\n", " "))
        elif not step["lane"]:
            out.append(f"Who does this: {step['label']}?".replace("\n", " "))
    out += [item["what"] for item in facts["unclear"]]
    return out


def wording(facts):
    """Warnings for steps whose label shares no word with the lines of the source they cite."""
    text, steps = facts["text"], facts["steps"]
    if text is None:
        return []
    off = []
    for sid in facts["order"]:
        step = steps[sid]
        if step["kind"] in ("gap", "start", "end") or not step["lines"]:
            continue
        a, b = step["lines"]
        if not stems(step["label"]) & stems(" ".join(text[a - 1:b])):
            off.append(f"{sid} ({step['label']!r}, line {a})")
    if not off:
        return []
    return ["these labels share no word with the lines they cite; keep the source's words, or check the "
            "lines:\n    " + "\n    ".join(off)]


def coverage(facts):
    """Warnings for lines of the source that hold a decision, a wait or an approval nothing covers."""
    text = facts["text"]
    if text is None:
        return []
    covered = [s["lines"] for s in facts["steps"].values() if s["lines"]]
    covered += [link["lines"] for link in facts["links"] if link["lines"]]
    covered += [u["lines"] for u in facts["unclear"] if u["lines"]]
    covered += [s["lines"] for s in facts["skipped"]]
    if not covered:
        return ["no step gives its `lines`, so nothing ties the map to the source; give each step the "
                "lines it comes from"]
    missed = []
    for n, line in enumerate(text, 1):
        if CUE.search(line) and not any(a <= n <= b for a, b in covered):
            missed.append(f"line {n}: {line.strip()[:80]}")
    if not missed:
        return []
    shown = missed[:MAX_CUES]
    more = f"\n    and {len(missed) - MAX_CUES} more" if len(missed) > MAX_CUES else ""
    return [f"{plural(len(missed), 'line')} of the source mention a decision, a wait or an approval that no "
            "step, link or unclear entry covers; give each a step or a link with its `lines`, add it to "
            "`unclear`, or put it in `skipped` with why:\n    " + "\n    ".join(shown) + more]


def checked(path):
    process = load(path)
    problems, warnings, facts = check_process(process, Path(path).parent)
    if problems:
        fail(f"{path} has {plural(len(problems), 'problem')}; fix them and check again:\n  - "
             + "\n  - ".join(problems))
    return process, warnings, facts


def lane_name(facts, lane):
    return facts["lanes"][lane] if lane else UNSAID


def summary(facts):
    steps, order, links = facts["steps"], facts["order"], facts["links"]
    lanes_used = lane_list(facts)
    counts = {}
    for sid in order:
        kind = "failed end" if steps[sid]["failure"] else steps[sid]["kind"]
        counts[kind] = counts.get(kind, 0) + 1
    per_lane = {lane: sum(1 for s in order if facts["lane_of"][s] == lane) for lane in lanes_used}
    lines = [f"{facts['title']}: {plural(len(order), 'step')} in {plural(len(lanes_used), 'lane')}, "
             f"{plural(len(links), 'link')}, {plural(len(facts['handoffs']), 'hand-off')}",
             "  " + ", ".join(f"{n} {k}" for k, n in counts.items()),
             "Lanes: " + ", ".join(f"{lane_name(facts, lane)} ({per_lane[lane]})" for lane in lanes_used)]
    if facts["handoffs"]:
        lines.append("Hand-offs:")
        for i in facts["handoffs"]:
            link = links[i]
            what = f", {link['label']}" if link["label"] else ""
            lines.append(f"  {lane_name(facts, facts['lane_of'][link['from']])} > "
                         f"{lane_name(facts, facts['lane_of'][link['to']])}: {link['from']} > {link['to']}{what}")
    forks = [sid for sid in order if steps[sid]["kind"] in SINGLE_EXIT and len(facts["out"][sid]) > 1]
    for sid in forks:
        lines.append(f"At the same time after {sid}: " + ", ".join(links[i]["to"] for i in facts["out"][sid]))
    if facts["back"]:
        lines.append("Back to an earlier step: " + ", ".join(
            f"{links[i]['from']} > {links[i]['to']}" for i in sorted(facts["back"])))
    if facts["questions"]:
        lines.append(f"Not said in the source ({len(facts['questions'])}):")
        lines += [f"  {n}. {q}" for n, q in enumerate(facts["questions"], 1)]
    for s in facts["skipped"]:
        a, b = s["lines"]
        lines.append(f"Skipped: {'line ' + str(a) if a == b else f'lines {a} to {b}'}, {s['why']}")
    return lines


# --- building the chart ---------------------------------------------------------------------------

def lane_list(facts):
    """The lanes to draw, in order: the agent's, then one for steps nobody is named for, if any."""
    used = set(facts["lane_of"].values())
    return [lane for lane in facts["lane_order"] if lane in used] + ([None] if None in used else [])


def mermaid_text(text):
    """A label, written so Mermaid reads it as text: its quotes, brackets, # and & as character codes."""
    return (text.replace("#", "#35;").replace("&", "&amp;").replace('"', "#quot;")
            .replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br>"))


def line_ref(lines):
    a, b = lines
    return f"L{a}" if a == b else f"L{a}-{b}"


def build_chart(facts, direction="left-right", with_lines=False):
    """The Mermaid swimlane chart, the `data` to send to Whimsical, and the text to put above it."""
    steps, links = facts["steps"], facts["links"]
    rows = [f"swimlane-beta {DIRECTIONS[direction]}"]
    for lane in lane_list(facts):
        lane_id = f"lane_{lane}" if lane else "lane__unsaid"
        rows.append(f'  subgraph {lane_id}["{mermaid_text(lane_name(facts, lane))}"]')
        for sid in facts["order"]:
            if facts["lane_of"][sid] != lane:
                continue
            step = steps[sid]
            opening, closing, _ = KINDS[step["kind"]]
            label = step["label"]
            if with_lines and step["lines"]:
                label += "\n" + line_ref(step["lines"])
            css = "failure" if step["failure"] else step["kind"]
            rows.append(f"    s_{sid}{opening}{mermaid_text(label)}{closing}:::{css}")
        rows.append("  end")
    red = []
    for i, link in enumerate(links):
        arrow = "-.->" if i in facts["back"] else "-->"
        label = f'|"{mermaid_text(link["label"])}"|' if link["label"] else ""
        rows.append(f"  s_{link['from']} {arrow}{label} s_{link['to']}")
        target = steps[link["to"]]
        if target["failure"] or target["kind"] == "gap":
            red.append(i)
    if red:
        rows.append(f"  linkStyle {','.join(map(str, red))} stroke:#e03131")
    used = {"failure" if s["failure"] else s["kind"] for s in steps.values()}
    for kind, (_, _, css) in KINDS.items():
        if kind in used:
            rows.append(f"  classDef {kind} {css}")
    if "failure" in used:
        rows.append(f"  classDef failure {FAILURE}")
    chart = "\n".join(rows)
    return {"mermaid": chart}, note(facts, used)


def source_line(facts):
    source = facts["source"]
    name = facts["title"]
    parts = []
    if source.get("name"):
        parts.append(source["name"])
    if source.get("file"):
        parts.append(f"`{source['file']}`")
    if source.get("date"):
        parts.append(source["date"])
    return f"**{name}**" + (f", from {', '.join(parts)}" if parts else "")


def note(facts, used):
    """The text above the chart: what it is, where it comes from, a key, and what the source doesn't say."""
    lanes = lane_list(facts)
    lines = [source_line(facts),
             f"{plural(len(facts['order']), 'step')} across {plural(len(lanes), 'lane')}, "
             f"{plural(len(facts['handoffs']), 'hand-off')} between them."]
    if facts["back"]:
        used = used | {"back"}
    key = [text for kind, text in KEY if kind in used]
    lines.append(". ".join(key) + ".")
    if facts["source"].get("url"):
        lines.append(facts["source"]["url"])
    if facts["questions"]:
        lines.append("Not said in the source:")
        lines += [f"{n}. {q}" for n, q in enumerate(facts["questions"], 1)]
    return "\n".join(lines)


# --- writing it back as a procedure ---------------------------------------------------------------

def numbering(facts):
    """The steps in the order a reader follows them: depth first from each start, each link in the
    order written, so the main way through reads straight down and each branch follows."""
    out, links = facts["out"], facts["links"]
    number, seen = {}, set()
    for start in [s for s in facts["order"] if facts["steps"][s]["kind"] == "start"]:
        stack = [start]
        while stack:
            sid = stack.pop()
            if sid in seen:
                continue
            seen.add(sid)
            number[sid] = len(number) + 1
            stack.extend(reversed([links[i]["to"] for i in out[sid] if links[i]["to"] not in seen]))
    return number


def build_sop(facts, board_url=None):
    """The process as a short numbered procedure, in Markdown. No title: the doc it goes in has one."""
    steps, links, out = facts["steps"], facts["links"], facts["out"]
    number = numbering(facts)
    ordered = sorted(number, key=number.get)
    lanes = [lane_name(facts, lane) for lane in lane_list(facts)]
    rows = []
    source = facts["source"]
    where = [x for x in (source.get("name"), source.get("file") and f"`{source['file']}`", source.get("date")) if x]
    if where:
        rows += [f"Written from {', '.join(where)}.", ""]
    if board_url:
        rows += [f"Process map: {board_url}", ""]
    rows += [f"Who takes part: {', '.join(lanes)}.", "", "## Steps", ""]
    for sid in ordered:
        n, step = number[sid], steps[sid]
        who = lane_name(facts, facts["lane_of"][sid])
        label = step["label"].replace("\n", " ").rstrip(".")
        kind = step["kind"]
        if kind == "start":
            line = f"**Starts** ({who}): {label}."
        elif kind == "end":
            line = f"**Ends** ({who}): {label}."
        elif kind == "gap":
            line = f"*{label}.*"
        elif kind == "subprocess":
            line = f"**{who}**: {label} (a process of its own)."
        else:
            line = f"**{who}**: {label}" + ("" if kind == "decision" else ".")
        exits = [(i, links[i]) for i in out[sid]]
        if kind == "decision":
            rows.append(f"{n}. {line}")
            for i, link in exits:
                rows.append(f"   - {link['label']}: {go_to(number, n, link['to'], i in facts['back'])}.")
            continue
        if len(exits) == 1 and number[exits[0][1]["to"]] != n + 1:
            line += f" Then {go_to(number, n, exits[0][1]['to'], exits[0][0] in facts['back'])}."
        elif len(exits) > 1:
            line += " Then, at the same time: " + " and ".join(
                f"step {number[link['to']]}" for _, link in exits) + "."
        handed = [link["label"] for _, link in exits if link["label"]]
        if handed:
            line += f" ({'; '.join(handed)})"
        rows.append(f"{n}. {line}")
    if facts["questions"]:
        rows += ["", "## Not said in the source", ""]
        rows += [f"- {q}" for q in facts["questions"]]
    return "\n".join(rows) + "\n"


def go_to(number, n, target, back=False):
    m = number[target]
    if back:
        return f"go back to step {m}"
    return f"step {m}" if m == n + 1 else f"go to step {m}"


# --- command line -----------------------------------------------------------------------------------

def cmd_check(args):
    _, warnings, facts = checked(args.process)
    print("\n".join(summary(facts)))
    for w in warnings:
        print(f"Warning: {w}")
    print("OK" if not warnings else f"OK, with {plural(len(warnings), 'warning')} to look at")


def cmd_build(args):
    _, warnings, facts = checked(args.process)
    data, text = build_chart(facts, args.direction, args.lines)
    base = Path(args.process).with_suffix("")
    chart, mmd = base.with_suffix(".chart.json"), base.with_suffix(".mmd")
    chart.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    mmd.write_text(data["mermaid"] + "\n", encoding="utf-8")
    lanes = lane_list(facts)
    print(f"Wrote {chart} (the data to send) and {mmd} (the same chart in Mermaid), {args.direction}")
    print(f"Whimsical should report {len(facts['order']) + len(lanes)} objects ({plural(len(facts['order']), 'step')} "
          f"and {plural(len(lanes), 'lane')}) and {plural(len(facts['links']), 'connector')}")
    print(f"Board title: {facts['title']} process map")
    print("Text above the chart:\n" + "\n".join("  " + line for line in text.split("\n")))
    for w in warnings:
        print(f"Warning: {w}")


def cmd_sop(args):
    _, _, facts = checked(args.process)
    out = Path(args.process).with_suffix("").with_suffix(".sop.md")
    out.write_text(build_sop(facts, args.board_url), encoding="utf-8")
    print(f"Wrote {out}: {plural(len(facts['order']), 'step')}, numbered"
          + (f", {plural(len(facts['questions']), 'open question')}" if facts["questions"] else ""))
    print(f"Doc title: {facts['title']} SOP")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("check", help="check a process.json, and look for decisions in the source it leaves out")
    p.add_argument("process")
    p.set_defaults(func=cmd_check)
    p = sub.add_parser("build", help="write the swimlane chart to send to Whimsical")
    p.add_argument("process")
    p.add_argument("--direction", choices=list(DIRECTIONS), default="left-right",
                   help="left-right: lanes are rows (the default); top-down: lanes are columns")
    p.add_argument("--lines", action="store_true", help="add the source's line numbers to each step")
    p.set_defaults(func=cmd_build)
    p = sub.add_parser("sop", help="write the process back as a numbered procedure, in Markdown")
    p.add_argument("process")
    p.add_argument("--board-url", help="the process map's link, to put at the top")
    p.set_defaults(func=cmd_sop)
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
