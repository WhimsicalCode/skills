#!/usr/bin/env python3
"""Turn your reading of a function into a flowchart for a Whimsical board.

    python3 codeflow.py check <flow.json>
    python3 codeflow.py build <flow.json> [--out <chart.json>] [--lines] [--direction left-right|top-down]

flow.json is the contract (references/flow-format.md): the function's steps, the links between
them, and the lines of code each one stands for. `check` checks it, and reads the source to find
branches no step covers. `build` writes the flowchart Whimsical draws: the `data` of an
add_board_content call, with each kind of step its own shape and colour, the main path first so
it runs straight through, loops' way back dotted and the ways to an error in red. It runs left to
right unless asked to run top down. It also
prints the text to put above the chart: where the code came from, and a key to the colours.

The script never calls Whimsical or reads anything but flow.json and the source file it names.
"""

import argparse
import json
import re
import sys
from pathlib import Path

KINDS = {
    #            shape            colour    deco
    "start":    ("pill",          "purple", "fill"),
    "step":     ("rect",          None,     None),        # Whimsical's default: white, a light border
    "decision": ("diamond",       "yellow", "fill"),
    "loop":     ("hexagon",       "orange", "outline"),
    "call":     ("rect",          "blue",   "dashes"),
    "io":       ("parallelogram", "blue",   "outline"),
    "end":      ("pill",          "green",  "fill"),
    "error":    ("pill",          "red",    "fill"),
}
FAILURE = ("pill", "red", "outline")             # an end with "failure": true
KEY = [                                          # the key above the chart, for the kinds it has
    ("start", "Pink: where it starts"),
    ("decision", "Yellow: a decision"),
    ("loop", "Orange: a loop, with a dotted arrow back to it"),
    ("call", "Dashed blue: a call to another function"),
    ("io", "Blue: reads and writes outside the function"),
    ("end", "Green: it returns"),
    ("error", "Red: it raises an error or gives up"),
]
TERMINAL = {"end", "error"}
SINGLE_EXIT = {"start", "step", "call", "io"}

TOP_FIELDS = {"title", "source", "steps", "links", "groups", "skipped"}
SOURCE_FIELDS = {"file", "symbol", "lines", "language", "commit", "url"}
STEP_FIELDS = {"id", "kind", "label", "lines", "failure", "flow"}
LINK_FIELDS = {"from", "to", "label", "lines"}
GROUP_FIELDS = {"id", "label", "steps"}
SKIP_FIELDS = {"lines", "why"}
DIRECTIONS = ("left-right", "top-down")      # the first is the default

MAX_LABEL, MAX_LABEL_LINES, MAX_DECISION = 80, 3, 40
MAX_STEPS, WARN_STEPS = 80, 40
ID = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")
CODE_LIKE = re.compile(r"==|!=|&&|\|\||=>|;")
# The start of a line where the code can go another way, in most languages. `else` alone isn't
# one: it's the other side of an `if` already counted, and so are `try`, `do` and `finally`.
BRANCH = re.compile(
    r"^\s*(?:\}\s*)?(?P<word>else\s+if|elif|elsif|if|unless|switch|match|case|when|default(?=\s*:)|for|foreach|"
    r"while|until|loop|catch|except|rescue|return|raise|throw|panic|break|continue|goto|yield|guard)\b")
COMMENT = re.compile(r"^\s*(#|//|/\*|\*|--|;)")


def fail(message):
    sys.exit(f"codeflow: {message}")


def plural(n, word):
    return f"{n} {word}" if n == 1 else f"{n} {word}es" if word.endswith("ch") else f"{n} {word}s"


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


# --- reading and checking ---------------------------------------------------------------------------

def load(path):
    try:
        flow = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        fail(f"{path}: no such file")
    except json.JSONDecodeError as e:
        fail(f"{path}: not valid JSON ({e.msg}, line {e.lineno}); fix it and check again")
    if not isinstance(flow, dict):
        fail(f"{path}: it holds a JSON object with `steps` and `links`; see references/flow-format.md")
    return flow


def check_flow(flow, folder=None):
    """Every problem with a flow, and what's worth knowing about it.

    Returns (problems, warnings, facts). Problems stop it being drawn; warnings are for the agent
    to look at; facts sum it up, and hold what `build` needs: back links and the main path.
    """
    problems, warnings = [], []
    unknown(flow, TOP_FIELDS, "flow.json", problems)

    source = flow.get("source") or {}
    if not isinstance(source, dict):
        problems.append("`source` is an object: file, symbol, lines, language, commit, url")
        source = {}
    unknown(source, SOURCE_FIELDS, "source", problems)
    source_span = span(source.get("lines"), "source", problems)
    if not isinstance(flow.get("title", ""), str):
        problems.append("`title` is text, usually the function's name")

    steps, order = {}, []
    raw_steps = flow.get("steps")
    if not isinstance(raw_steps, list) or not raw_steps:
        problems.append("`steps` is a list of the function's steps; see references/flow-format.md")
        raw_steps = []
    for i, step in enumerate(raw_steps):
        where = f"step {i + 1}"
        if not isinstance(step, dict):
            problems.append(f"{where}: a step is an object with id, kind and label")
            continue
        sid = step.get("id")
        if not isinstance(sid, str) or not ID.match(sid):
            problems.append(f"{where}: `id` is a short name of letters, digits and _, like check_stock")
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
        if not isinstance(label, str) or not label.strip():
            problems.append(f"{where}: needs a `label`, what happens in plain words")
            label = ""
        elif len(label) > MAX_LABEL or label.count("\n") >= MAX_LABEL_LINES:
            problems.append(f"{where}: the label is {len(label)} characters on {label.count(chr(10)) + 1} lines; "
                            f"keep it to {MAX_LABEL} on {MAX_LABEL_LINES}, and put the detail in a step of its own")
        elif kind == "decision" and len(label) > MAX_DECISION:
            warnings.append(f"{where}: a {len(label)}-character question makes a big diamond; shorten it")
        if label and kind != "start" and CODE_LIKE.search(label):
            warnings.append(f"{where}: {label!r} reads like code; say it in words")
        if "failure" in step and (kind != "end" or not isinstance(step["failure"], bool)):
            problems.append(f"{where}: `failure: true` only goes on an end")
        if "flow" in step:
            flow_file = step["flow"]
            if kind != "call" or not isinstance(flow_file, str) or "/" in flow_file or "\\" in flow_file:
                problems.append(f"{where}: `flow` only goes on a call: the name of its flow file in this folder")
            elif folder is not None and not (Path(folder) / flow_file).is_file():
                warnings.append(f"{where}: its flow {flow_file} isn't written yet")
        lines = span(step.get("lines"), where, problems)
        if lines and source_span and not (source_span[0] <= lines[0] and lines[1] <= source_span[1]):
            problems.append(f"{where}: lines {lines[0]} to {lines[1]} are outside the source's "
                            f"{source_span[0]} to {source_span[1]}")
        steps[sid] = {"kind": kind, "label": label, "lines": lines, "failure": step.get("failure") is True}
        order.append(sid)

    starts = [s for s in order if steps[s]["kind"] == "start"]
    if len(starts) != 1:
        problems.append(f"the flow has {len(starts)} start steps; it needs exactly one, where the function starts")
    if steps and not any(steps[s]["kind"] in TERMINAL for s in order):
        problems.append("the flow has no end or error step; give each return, raise and the function's end one")
    if len(order) > MAX_STEPS:
        problems.append(f"{len(order)} steps is more than a chart can show readably ({MAX_STEPS} at most): "
                        "fold small steps together, chart a part of the function, or give a called "
                        "function its own chart")
    elif len(order) > WARN_STEPS:
        warnings.append(f"{len(order)} steps is a lot to read; see what could be folded together")

    out = {s: [] for s in order}
    links, seen = [], set()
    raw_links = flow.get("links")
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
        if label is not None and (not isinstance(label, str) or not label.strip()):
            problems.append(f"{where}: a `label` is text; leave it out if there's none")
            label = None
        key = (a, b, label)
        if key in seen:
            problems.append(f"{where}: this link is listed twice")
            continue
        seen.add(key)
        if steps[b]["kind"] == "start":
            problems.append(f"{where}: nothing links back to the start; a recursive call is a `call` step")
        lines = span(link.get("lines"), where, problems)
        links.append({"from": a, "to": b, "label": label, "lines": lines})
        out[a].append(len(links) - 1)

    for sid in order:
        kind, exits = steps[sid]["kind"], out[sid]
        unlabelled = [links[i]["to"] for i in exits if not links[i]["label"]]
        if kind in TERMINAL and exits:
            problems.append(f"step {sid}: an {kind} step is where the function stops; it has no links out")
        elif kind in SINGLE_EXIT and len(exits) > 1:
            problems.append(f"step {sid}: a {kind} has one link out, not {len(exits)}; "
                            "make the choice a decision step after it")
        elif kind in SINGLE_EXIT and not exits:
            problems.append(f"step {sid}: leads nowhere; link it to what happens next, or make it an end")
        elif kind == "decision" and len(exits) < 2:
            problems.append(f"step {sid}: a decision has two or more links out, each labelled with its answer")
        elif kind == "decision" and unlabelled:
            problems.append(f"step {sid}: label its links to {', '.join(unlabelled)} with the answer (Yes, No, a case)")
        elif kind == "loop" and not 1 <= len(exits) <= 2:
            problems.append(f"step {sid}: a loop has one link into its body and, unless it only ends "
                            "through a break or return, one out when it's done")
        elif kind == "loop" and len(exits) == 2 and unlabelled:
            problems.append(f"step {sid}: label its two links, like `Next item` and `Done`")

    groups = []
    raw_groups = flow.get("groups") or []
    if not isinstance(raw_groups, list):
        problems.append("`groups` is a list of {id, label, steps}")
        raw_groups = []
    for i, group in enumerate(raw_groups):
        where = f"group {i + 1}"
        if not isinstance(group, dict):
            problems.append(f"{where}: a group is an object with id, label and steps")
            continue
        unknown(group, GROUP_FIELDS, where, problems)
        gid, members = group.get("id"), group.get("steps")
        if not isinstance(gid, str) or not ID.match(gid) or gid in steps or gid in {g["id"] for g in groups}:
            problems.append(f"{where}: `id` is a short name no step or other group has")
            continue
        if not isinstance(group.get("label"), str) or not group["label"].strip():
            problems.append(f"group {gid}: needs a `label`, like `Retry on timeout`")
        if not isinstance(members, list) or not members:
            problems.append(f"group {gid}: `steps` lists the ids of the steps in it")
            continue
        missing = [m for m in members if m not in steps]
        if missing:
            problems.append(f"group {gid}: there's no step {', '.join(map(repr, missing))}")
            continue
        groups.append({"id": gid, "label": group.get("label", ""), "steps": list(dict.fromkeys(members))})
    for i, g in enumerate(groups):
        for h in groups[i + 1:]:
            a, b = set(g["steps"]), set(h["steps"])
            if a & b and not (a <= b or b <= a):
                problems.append(f"groups {g['id']} and {h['id']} share steps, but neither holds the other; "
                                "make one fit inside the other, or keep them apart")

    skipped = []
    for i, skip in enumerate(flow.get("skipped") or []):
        where = f"skipped {i + 1}"
        if not isinstance(skip, dict):
            problems.append(f"{where}: an entry is {{lines, why}}")
            continue
        unknown(skip, SKIP_FIELDS, where, problems)
        lines = span(skip.get("lines"), where, problems)
        if not lines:
            problems.append(f"{where}: needs the `lines` left out")
            continue
        if not isinstance(skip.get("why"), str) or not skip["why"].strip():
            problems.append(f"{where}: say `why` the lines are left out, like `logging`")
        skipped.append({"lines": lines, "why": skip.get("why", "")})

    facts = {"steps": steps, "order": order, "links": links, "groups": groups, "skipped": skipped,
             "source": source, "back": set(), "main": []}
    if problems or len(starts) != 1:
        return problems, warnings, facts

    start = starts[0]
    reached, back = walk(start, order, links, out)
    unreached = [s for s in order if s not in reached]
    if unreached:
        them = "it" if len(unreached) == 1 else "them"
        problems.append(f"the start doesn't lead to {', '.join(unreached)}: link {them} from the step before, "
                        "or take out what the code never runs")
        return problems, warnings, facts
    stuck = [s for s in order if not reaches_an_end(s, steps, links, out)]
    if stuck:
        warnings.append(f"no end or error can be reached from {', '.join(stuck)}: a loop that never stops. "
                        "Fine for a server's main loop; otherwise link its way out")

    facts["back"] = back
    facts["main"] = main_path(start, steps, links, out, back)
    warnings.extend(coverage(source, source_span, steps, links, skipped, folder))
    return problems, warnings, facts


def walk(start, order, links, out):
    """The steps the start leads to, and the links that go back to a step on the way to them: the
    way round a loop. Depth first, following links in the order they're written."""
    reached, back = set(), set()
    on_path = set()
    stack = [(start, iter(out[start]))]
    reached.add(start)
    on_path.add(start)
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


def reaches_an_end(sid, steps, links, out):
    seen, todo = {sid}, [sid]
    while todo:
        node = todo.pop()
        if steps[node]["kind"] in TERMINAL:
            return True
        for i in out[node]:
            target = links[i]["to"]
            if target not in seen:
                seen.add(target)
                todo.append(target)
    return False


def bad_end(step):
    return step["kind"] == "error" or (step["kind"] == "end" and step.get("failure"))


def main_path(start, steps, links, out, back):
    """The way through when everything goes well: from the start, the first link out of each step
    that goes forward and not to an error; through a loop's body, then out of it."""
    path, seen, loops = [start], {start}, []
    node = start
    while True:
        if steps[node]["kind"] == "loop":
            loops.append(node)
        forward = [i for i in out[node] if i not in back and links[i]["to"] not in seen]
        good = [i for i in forward if not bad_end(steps[links[i]["to"]])]
        choice = (good or forward or [None])[0]
        if choice is None:
            # The body went round: carry on out of the innermost loop that has a way out left.
            while loops and choice is None:
                loop = loops.pop()
                rest = [i for i in out[loop] if i not in back and links[i]["to"] not in seen]
                choice = next((i for i in rest if not bad_end(steps[links[i]["to"]])), rest[0] if rest else None)
            if choice is None:
                return path
        node = links[choice]["to"]
        path.append(node)
        seen.add(node)


def coverage(source, source_span, steps, links, skipped, folder):
    """Warnings for lines of the source that start a branch no step, link or skipped entry covers."""
    file = source.get("file")
    if not file or not source_span:
        return []
    path = Path(file)
    if not path.is_file() and folder is not None and (Path(folder) / file).is_file():
        path = Path(folder) / file
    try:
        text = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return [f"can't read {file}, so branches the flow leaves out aren't checked; "
                "give its path from the folder you were started in"]
    first, last = source_span
    if last > len(text):
        return [f"{file} has {len(text)} lines, but source.lines ends at {last}; check the lines"]
    covered = [s["lines"] for s in steps.values() if s["lines"]]
    covered += [link["lines"] for link in links if link["lines"]]
    covered += [s["lines"] for s in skipped]
    missed = []
    for n in range(first, last + 1):
        line = text[n - 1]
        if COMMENT.match(line) or not BRANCH.match(line):
            continue
        if not any(a <= n <= b for a, b in covered):
            missed.append(f"line {n}: {line.strip()[:70]}")
    if not missed:
        return []
    return [f"{plural(len(missed), 'branch')} no step or link covers; give each a step or a link with its "
            "`lines`, or put it in `skipped` with why:\n    " + "\n    ".join(missed)]


def checked(path):
    flow = load(path)
    problems, warnings, facts = check_flow(flow, Path(path).parent)
    if problems:
        fail(f"{path} has {plural(len(problems), 'problem')}; fix them and check again:\n  - "
             + "\n  - ".join(problems))
    return flow, warnings, facts


def summary(flow, facts):
    steps, order = facts["steps"], facts["order"]
    counts = {}
    for sid in order:
        kind = steps[sid]["kind"]
        if kind == "end" and steps[sid].get("failure"):
            kind = "failure end"
        counts[kind] = counts.get(kind, 0) + 1
    lines = [f"{flow.get('title') or 'The flow'}: {plural(len(order), 'step')}, {plural(len(facts['links']), 'link')}"
             + (f", {plural(len(facts['groups']), 'group')}" if facts["groups"] else ""),
             "  " + ", ".join(f"{n} {k}" for k, n in counts.items()),
             "Main path: " + " > ".join(facts["main"])]
    if facts["back"]:
        lines.append("Back to a loop: " + ", ".join(
            f"{facts['links'][i]['from']} > {facts['links'][i]['to']}" for i in sorted(facts["back"])))
    for s in facts["skipped"]:
        a, b = s["lines"]
        lines.append(f"Skipped: {'line ' + str(a) if a == b else f'lines {a} to {b}'}, {s['why']}")
    return lines


# --- building the chart ---------------------------------------------------------------------------

def line_ref(lines):
    a, b = lines
    return f"L{a}" if a == b else f"L{a}-{b}"


def build_chart(flow, facts, with_lines=False, direction=DIRECTIONS[0]):
    """The `data` of an add_board_content flowchart call, and the text to put above it."""
    steps, links = facts["steps"], facts["links"]
    main = facts["main"]
    rank = {sid: i for i, sid in enumerate(main)}
    order = main + [s for s in facts["order"] if s not in rank]
    nodes = []
    for sid in order:
        step = steps[sid]
        shape, color, deco = FAILURE if step["kind"] == "end" and step.get("failure") else KINDS[step["kind"]]
        label = step["label"]
        if with_lines and step["lines"]:
            label += "\n" + line_ref(step["lines"])
        node = {"id": sid, "label": label, "shape": shape}
        if color:                           # `none` would draw no border at all
            node.update(color=color, deco=deco)
        nodes.append(node)

    on_main = {(a, b) for a, b in zip(main, main[1:])}
    edges = []
    for i, link in sorted(enumerate(links), key=lambda e: ((e[1]["from"], e[1]["to"]) not in on_main, e[0])):
        edge = {"from": link["from"], "to": link["to"]}
        if link["label"]:
            edge["label"] = link["label"]
            edge["bg_deco"] = "white"
        if i in facts["back"]:
            edge["style"] = "dotted-arrow"
            edge["color"] = "orange"
        elif bad_end(steps[link["to"]]):
            edge["color"] = "red"
        edges.append(edge)

    data = {"direction": direction, "nodes": nodes, "edges": edges}
    if facts["groups"]:
        data["groups"] = [{"id": g["id"], "label": g["label"], "nodes": g["steps"], "color": "silver",
                           "style": "outline"} for g in facts["groups"]]
    return data, note(flow, facts)


def note(flow, facts):
    """The text above the chart: what it is, where the code is, and a key to the colours used."""
    source = facts["source"]
    name = source.get("symbol") or flow.get("title") or "This function"
    where = [f"`{source['file']}`"] if source.get("file") else []
    if source.get("lines"):
        a, b = span(source["lines"], "", [])
        where.append(f"line {a}" if a == b else f"lines {a} to {b}")
    if source.get("commit"):
        where.append(f"at commit {source['commit']}")
    first = f"**{name}**" + (f", from {', '.join(where)}" if where else "")
    used = {s["kind"] for s in facts["steps"].values()}
    if any(s.get("failure") for s in facts["steps"].values()):
        used.add("error")
    key = [text for kind, text in KEY if kind in used]
    lines = [first, ". ".join(key) + "."]
    if source.get("url"):
        lines.append(source["url"])
    return "\n".join(lines)


# --- command line -----------------------------------------------------------------------------------

def cmd_check(args):
    flow, warnings, facts = checked(args.flow)
    print("\n".join(summary(flow, facts)))
    for w in warnings:
        print(f"Warning: {w}")
    print("OK" if not warnings else f"OK, with {plural(len(warnings), 'warning')} to look at")


def cmd_build(args):
    flow, warnings, facts = checked(args.flow)
    data, text = build_chart(flow, facts, args.lines, args.direction)
    out = Path(args.out) if args.out else Path(args.flow).with_suffix(".chart.json")
    out.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {out}: {plural(len(data['nodes']), 'node')}, {plural(len(data['edges']), 'edge')}"
          + (f", {plural(len(data['groups']), 'group')}" if "groups" in data else "") + f", {args.direction}")
    print(f"Board title: {(flow.get('title') or facts['source'].get('symbol') or 'Code')} flowchart")
    print("Text above the chart:\n" + "\n".join("  " + line for line in text.split("\n")))
    for w in warnings:
        print(f"Warning: {w}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("check", help="check a flow.json, and look for branches it leaves out")
    p.add_argument("flow")
    p.set_defaults(func=cmd_check)
    p = sub.add_parser("build", help="write the flowchart to send to Whimsical")
    p.add_argument("flow")
    p.add_argument("--out", help="where to write it (default: next to flow.json, as <name>.chart.json)")
    p.add_argument("--lines", action="store_true", help="add each step's line numbers to its label")
    p.add_argument("--direction", choices=DIRECTIONS, default=DIRECTIONS[0],
                   help="which way the chart runs (default left-right)")
    p.set_defaults(func=cmd_build)
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
