#!/usr/bin/env python3
"""Turn your reading of a flow into a sequence diagram for a Whimsical board.

    python3 seqdiagram.py check <sequence.json>
    python3 seqdiagram.py build <sequence.json> [--out <diagram.json>] [--numbers] [--refs]

sequence.json is the contract (references/sequence-format.md): the participants of a flow and
the messages, notes and blocks between them, in order. `check` checks it, refuses anything that
looks like a secret, and warns about messages with no source. `build` writes the diagram
Whimsical draws: the `data` of an add_board_content call, in Whimsical's sequence diagram syntax,
each call's reply dashed and its receiver's lifeline busy while it works. It also prints the text
to put above the diagram: where the flow came from, and a key to the arrows.

The script never calls Whimsical or reads anything but sequence.json and the files its refs name.
"""

import argparse
import contextlib
import json
import re
import sys
from pathlib import Path

TYPES = ("actor", "database", "queue", "boundary", "control", "collections")
SOURCE_KINDS = ("code", "test", "doc", "mermaid", "conversation", "text")
TRACED = {"code", "test"}            # sources whose messages should each say where they come from
BLOCKS = ("alt", "opt", "loop", "par", "break")
BRANCHED = {"alt", "par"}            # blocks with branches, each {when, steps}
SIDES = ("left", "right")

TOP_FIELDS = {"title", "source", "participants", "steps", "skipped"}
SOURCE_FIELDS = {"kind", "file", "entry", "lines", "commit", "url"}
PARTICIPANT_FIELDS = {"id", "label", "type", "group"}
MESSAGE_FIELDS = {"from", "to", "label", "reply", "calls", "return", "ref"}
NOTE_FIELDS = {"note", "over", "side"}
BLOCK_FIELDS = {"steps"}             # besides the block's own key
BRANCH_FIELDS = {"when", "steps"}
REF_FIELDS = {"file", "lines", "section"}
SKIP_FIELDS = {"what", "why", "ref"}

MAX_LABEL, MAX_LABEL_LINES, WARN_LABEL = 80, 2, 50
MAX_PARTICIPANT, MAX_BLOCK, MAX_NOTE = 40, 60, 120
MAX_PARTICIPANTS, WARN_PARTICIPANTS = 20, 12
MAX_MESSAGES, WARN_MESSAGES = 100, 50
WARN_DEPTH = 4
ID = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")
CODE_LIKE = re.compile(r"\w\.\w+\(|=>|;|&&|\|\||==|!=")

# Secrets: refused anywhere in the file, since a board is shared. Each is (what it is, pattern).
SECRETS = [
    ("a private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY")),
    ("a JWT", re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}")),
    ("a bearer or basic token", re.compile(r"\b(?:Bearer|Basic)\s+[A-Za-z0-9._~+/=-]{12,}")),
    ("an API key", re.compile(
        r"\b(?:(?:sk|pk|rk)_(?:live|test)_[A-Za-z0-9]{8,}|AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{20,}"
        r"|github_pat_[A-Za-z0-9_]{20,}|xox[abprs]-[A-Za-z0-9-]{10,}|AIza[0-9A-Za-z_-]{30,})")),
    ("a password or token written out", re.compile(
        r"(?i)\b(?:password|passwd|pwd|secret|token|api[_-]?key|access[_-]?key|client[_-]?secret|session(?:id)?|sid)"
        r"\s*[=:]\s*[\"']?(?![<{$*])[^\s\"'<>{}$*]{6,}")),
]
CARD = re.compile(r"\b(?:\d[ -]?){13,19}\b")
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
RANDOM = re.compile(r"[A-Za-z0-9+/=_-]{24,}")


def fail(message):
    sys.exit(f"seqdiagram: {message}")


def plural(n, word):
    return f"{n} {word}" if n == 1 else f"{n} {word}es" if word.endswith(("ch", "sh")) else f"{n} {word}s"


def unknown(fields, allowed, where, problems):
    extra = sorted(set(fields) - allowed)
    if extra:
        problems.append(f"{where}: unknown field {', '.join(map(repr, extra))}; "
                        f"it takes {', '.join(sorted(allowed))}")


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


def text(value, where, what, limit, problems, lines=1):
    """A label: text, not empty, within its limits. Returns it stripped, or '' when it's wrong."""
    if not isinstance(value, str) or not value.strip():
        problems.append(f"{where}: needs {what}")
        return ""
    value = value.strip()
    count = value.count("\n") + 1
    if len(value) > limit or count > lines:
        problems.append(f"{where}: {what} is {len(value)} characters on {plural(count, 'line')}; keep it to "
                        f"{limit}" + (f" on {lines}" if lines > 1 else " on one line"))
        return ""
    return value


# --- secrets ----------------------------------------------------------------------------------------

def luhn(digits):
    total, double = 0, False
    for d in reversed(digits):
        n = int(d) * (2 if double else 1)
        total += n - 9 if n > 9 else n
        double = not double
    return total % 10 == 0


def masked(found):
    return found[:6] + "..." if len(found) > 6 else found


def strings(value, path="sequence.json"):
    """Every string in the file, with where it is, keys included."""
    if isinstance(value, str):
        yield path, value
    elif isinstance(value, list):
        for i, item in enumerate(value):
            yield from strings(item, f"{path}[{i}]")
    elif isinstance(value, dict):
        for key, item in value.items():
            yield path, str(key)
            yield from strings(item, f"{path}.{key}")


def secrets(seq):
    """Problems for what looks like a secret, warnings for what might be personal or a key."""
    problems, warnings = [], []
    for where, value in strings(seq):
        for what, pattern in SECRETS:
            found = pattern.search(value)
            if found:
                problems.append(f"{where}: looks like {what} ({masked(found[0])!r}); a board is shared, so "
                                "write a placeholder like <token> instead")
                break
        else:
            card = next((m[0] for m in CARD.finditer(value)
                         if luhn(re.sub(r"\D", "", m[0])) and len(re.sub(r"\D", "", m[0])) >= 13), None)
            if card:
                problems.append(f"{where}: looks like a card number ({masked(card)!r}); write a placeholder "
                                "like <card number> instead")
                continue
            email = EMAIL.search(value)
            if email:
                warnings.append(f"{where}: {email[0]!r} is an email address; keep it only if it belongs on a "
                                "shared board, or write the role instead (Support, the customer)")
            for run in RANDOM.findall(value):
                if (re.search(r"\d", run) and re.search(r"[a-z]", run) and re.search(r"[A-Z]", run)
                        and not re.fullmatch(r"[A-Za-z]+(?:[_-][A-Za-z0-9]+)+", run)) \
                        or re.fullmatch(r"[0-9a-f]{32,}", run):
                    warnings.append(f"{where}: {masked(run)!r} looks like a key, a token or an id; "
                                    "write a placeholder unless the diagram needs it")
                    break
    return problems, warnings


# --- reading and checking ---------------------------------------------------------------------------

def load(path):
    try:
        seq = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        fail(f"{path}: no such file")
    except json.JSONDecodeError as e:
        fail(f"{path}: not valid JSON ({e.msg}, line {e.lineno}); fix it and check again")
    if not isinstance(seq, dict):
        fail(f"{path}: it holds a JSON object with `participants` and `steps`; "
             "see references/sequence-format.md")
    return seq


def step_kind(step):
    """What a step is: message, note, or the block's name; None if it's none or several of them."""
    kinds = [k for k in ("note", *BLOCKS) if k in step]
    if "from" in step or "to" in step:
        kinds.append("message")
    return kinds[0] if len(kinds) == 1 else None


class Checker:
    """Walks sequence.json once, collecting problems, warnings and what `build` needs."""

    def __init__(self, seq, folder=None):
        self.seq, self.folder = seq, folder
        self.problems, self.warnings = [], []
        self.participants, self.order = {}, []
        self.used = set()
        self.counts = {"messages": 0, "replies": 0, "returns": 0, "notes": 0, "blocks": 0}
        self.untraced = []
        self.depth = 0
        self.files = {}

    def run(self):
        seq, problems = self.seq, self.problems
        unknown(seq, TOP_FIELDS, "sequence.json", problems)
        title = seq.get("title")
        if title is not None and (not isinstance(title, str) or not title.strip()):
            problems.append("`title` is text: what the flow is, like `Place an order`")
        self.check_source()
        self.check_participants()
        raw = seq.get("steps")
        if not isinstance(raw, list) or not raw:
            problems.append("`steps` is a list of the flow's messages, notes and blocks; "
                            "see references/sequence-format.md")
        else:
            self.check_steps(raw, "steps", depth=0)
        self.check_skipped()
        unused = [p for p in self.order if p not in self.used]
        if unused and not any(p.startswith("`steps`") for p in problems):
            problems.append(f"no message goes to or from {', '.join(unused)}; give "
                            f"{'it one' if len(unused) == 1 else 'each one'}, or take "
                            f"{'it' if len(unused) == 1 else 'them'} out of the participants")
        total = self.counts["messages"] + self.counts["replies"]
        if total > MAX_MESSAGES:
            problems.append(f"{total} messages is more than a diagram can show readably ({MAX_MESSAGES} at most, "
                            "replies included): chart part of the flow, and give the rest a diagram of its own")
        elif total > WARN_MESSAGES:
            self.warnings.append(f"{total} messages is a lot to read; offer to split the flow")
        if self.untraced:
            shown = ", ".join(self.untraced[:8]) + (", ..." if len(self.untraced) > 8 else "")
            self.warnings.append(f"{plural(len(self.untraced), 'message')} from {self.kind} with no `ref`: {shown}. "
                                 "Give each the lines it comes from")
        if self.depth > WARN_DEPTH:
            self.warnings.append(f"blocks go {self.depth} deep, which is hard to follow; "
                                 "flatten some, or chart the inner part on its own")
        found, maybe = secrets(seq)
        problems.extend(found)
        self.warnings.extend(maybe)
        return problems, self.warnings

    # -- the parts

    def check_source(self):
        source = self.seq.get("source") or {}
        if not isinstance(source, dict):
            self.problems.append("`source` is an object: kind, file, entry, lines, commit, url")
            source = {}
        unknown(source, SOURCE_FIELDS, "source", self.problems)
        kind = source.get("kind")
        if kind is not None and kind not in SOURCE_KINDS:
            self.problems.append(f"source: `kind` is one of {', '.join(SOURCE_KINDS)}, not {kind!r}")
        for key in ("file", "entry", "commit", "url"):
            if key in source and (not isinstance(source[key], str) or not source[key].strip()):
                self.problems.append(f"source: `{key}` is text")
        span(source.get("lines"), "source", self.problems)
        self.source, self.kind = source, kind

    def check_participants(self):
        raw = self.seq.get("participants")
        if not isinstance(raw, list):
            self.problems.append("`participants` is a list of {id, label}, left to right")
            raw = []
        labels, groups = {}, []
        for i, p in enumerate(raw):
            where = f"participant {i + 1}"
            if not isinstance(p, dict):
                self.problems.append(f"{where}: a participant is an object with id and label")
                continue
            pid = p.get("id")
            if not isinstance(pid, str) or not ID.match(pid):
                self.problems.append(f"{where}: `id` is a short name of letters, digits and _, like order_db")
                continue
            where = f"participant {pid}"
            unknown(p, PARTICIPANT_FIELDS, where, self.problems)
            if pid in self.participants:
                self.problems.append(f"{where}: the id is used twice; give each participant its own")
                continue
            label = text(p.get("label"), where, "a `label`, its name on the diagram", MAX_PARTICIPANT,
                         self.problems, lines=2)
            if label:
                if label.lower() in labels:
                    self.problems.append(f"{where}: {labels[label.lower()]} already has the label {label!r}; "
                                         "give each participant its own name")
                labels[label.lower()] = pid
            ptype = p.get("type")
            if ptype is not None and ptype not in TYPES:
                self.problems.append(f"{where}: `type` is one of {', '.join(TYPES)}, or left out for a box; "
                                     f"not {ptype!r}")
            group = p.get("group")
            if group is not None and (not isinstance(group, str) or not group.strip()
                                      or len(group) > MAX_PARTICIPANT):
                self.problems.append(f"{where}: `group` is a short name, at most {MAX_PARTICIPANT} characters")
                group = None
            group = group.strip() if group else None
            if group and groups and group in groups and groups[-1] != group:
                self.problems.append(f"{where}: the participants in group {group!r} aren't next to each other; "
                                     "move them together in the list")
            groups.append(group)
            self.participants[pid] = {"label": label, "type": ptype, "group": group}
            self.order.append(pid)
        if len(self.order) < 2:
            self.problems.append(f"the flow has {plural(len(self.order), 'participant')}; a sequence diagram "
                                 "shows at least two talking to each other")
        elif len(self.order) > MAX_PARTICIPANTS:
            self.problems.append(f"{len(self.order)} participants is more than fit across a board "
                                 f"({MAX_PARTICIPANTS} at most): group some together, or chart part of the flow")
        elif len(self.order) > WARN_PARTICIPANTS:
            self.warnings.append(f"{len(self.order)} participants make a wide diagram; see if some can be "
                                 "one (the services of one team, say)")

    def participant(self, pid, where, what):
        if pid not in self.participants:
            if self.order:                 # without participants, that's already said
                self.problems.append(f"{where}: `{what}` is {pid!r}, which isn't a participant; "
                                     f"they are {', '.join(self.order)}")
            return False
        self.used.add(pid)
        return True

    def check_steps(self, steps, where, depth, caller=None):
        """A list of steps. `caller` is the participant whose `calls` these are, if any."""
        self.depth = max(self.depth, depth)
        if not isinstance(steps, list) or not steps:
            self.problems.append(f"{where}: needs `steps`, a list of what happens")
            return
        returned = None
        for i, step in enumerate(steps):
            here = f"{where}[{i}]"
            if not isinstance(step, dict):
                self.problems.append(f"{here}: a step is an object: a message, a note or a block")
                continue
            kind = step_kind(step)
            if kind is None:
                self.problems.append(f"{here}: a step is one of a message (from, to, label), a note "
                                     f"(note, over) or a block ({', '.join(BLOCKS)})")
                continue
            if returned is not None:
                self.warnings.append(f"{here}: comes after the return at {returned} in the same list, so it "
                                     "can't happen; move it, or put the return in a block")
                returned = None
            if kind == "message":
                self.check_message(step, here, depth, caller)
                if step.get("return") is True:
                    returned = here
            elif kind == "note":
                self.check_note(step, here)
            else:
                self.check_block(step, kind, here, depth, caller)

    def check_message(self, m, where, depth, caller):
        unknown(m, MESSAGE_FIELDS, where, self.problems)
        a, b = m.get("from"), m.get("to")
        ok = self.participant(a, where, "from") & self.participant(b, where, "to")
        label = text(m.get("label"), where, "a `label`, what the message says", MAX_LABEL, self.problems,
                     lines=MAX_LABEL_LINES)
        if ok:
            where = f"{where} ({a} > {b}: {label[:30]!r})"
        self.counts["messages"] += 1
        self.style(label, where)
        if caller and ok and a != caller:
            self.warnings.append(f"{where}: it's in the calls to {caller}, but starts from {a}; steps in "
                                 "`calls` are what the receiver does before it replies")
        is_return = m.get("return", False)
        if not isinstance(is_return, bool):
            self.problems.append(f"{where}: `return` is true or false")
            is_return = False
        if is_return:
            self.counts["returns"] += 1
            if "reply" in m or "calls" in m:
                self.problems.append(f"{where}: a `return` is itself the answer; it has no `reply` or `calls`")
        if "reply" in m:
            reply = text(m["reply"], where, "a `reply`, what comes back", MAX_LABEL, self.problems,
                         lines=MAX_LABEL_LINES)
            self.style(reply, f"{where}, its reply")
            self.counts["replies"] += 1
            if ok and a == b:
                self.problems.append(f"{where}: a message to the same participant is work it does itself; "
                                     "it has no `reply`. Put the work in `calls`")
        self.check_ref(m.get("ref"), where)
        if "ref" not in m and self.kind in TRACED:
            self.untraced.append(f"{label[:40]!r}" if label else where)
        if "calls" in m:
            self.check_steps(m["calls"], f"{where}, its calls", depth + 1, caller=b if ok else None)

    def check_note(self, n, where):
        unknown(n, NOTE_FIELDS, where, self.problems)
        self.counts["notes"] += 1
        text(n.get("note"), where, "the `note`'s text", MAX_NOTE, self.problems, lines=3)
        over = n.get("over")
        if not isinstance(over, list) or not 1 <= len(over) <= 2:
            self.problems.append(f"{where}: `over` lists the one or two participants the note goes over")
            return
        for pid in over:
            if pid not in self.participants:
                self.problems.append(f"{where}: `over` names {pid!r}, which isn't a participant")
        side = n.get("side")
        if side is not None and (side not in SIDES or len(over) != 1):
            self.problems.append(f"{where}: `side` is left or right, beside one participant; "
                                 "over two, leave it out")

    def check_block(self, block, kind, where, depth, caller):
        unknown(block, BLOCK_FIELDS | {kind}, where, self.problems)
        self.counts["blocks"] += 1
        if kind in BRANCHED:
            if "steps" in block:
                self.problems.append(f"{where}: an {kind}'s steps go in its branches: "
                                     f"{{\"{kind}\": [{{\"when\": ..., \"steps\": [...]}}, ...]}}")
            branches = block[kind]
            if not isinstance(branches, list) or len(branches) < 2:
                self.problems.append(f"{where}: an {kind} has two or more branches, each {{when, steps}}; "
                                     + ("for one, use opt" if kind == "alt" else "for one, leave out the par"))
                branches = branches if isinstance(branches, list) else []
            for i, branch in enumerate(branches):
                here = f"{where}.{kind}[{i}]"
                if not isinstance(branch, dict):
                    self.problems.append(f"{here}: a branch is {{when, steps}}")
                    continue
                unknown(branch, BRANCH_FIELDS, here, self.problems)
                when = text(branch.get("when"), here, "a `when`, the case it's for", MAX_BLOCK, self.problems)
                if when:
                    here = f"{here} ({when!r})"
                self.check_steps(branch.get("steps"), here, depth + 1, caller)
        else:
            label = text(block[kind], where, f"a label for the {kind}, like "
                         + {"opt": "`Has a coupon`", "loop": "`For each item`", "break": "`Out of stock`"}[kind],
                         MAX_BLOCK, self.problems)
            if label:
                where = f"{where} ({kind} {label!r})"
            self.check_steps(block.get("steps"), where, depth + 1, caller)

    def check_ref(self, ref, where):
        if ref is None:
            return
        if not isinstance(ref, dict):
            self.problems.append(f"{where}: `ref` is an object: file, lines, section")
            return
        unknown(ref, REF_FIELDS, f"{where}, its ref", self.problems)
        lines = span(ref.get("lines"), f"{where}, its ref", self.problems)
        if "section" in ref and (not isinstance(ref["section"], str) or not ref["section"].strip()):
            self.problems.append(f"{where}: a ref's `section` is the heading it comes from")
        file = ref.get("file", self.source.get("file"))
        if "file" in ref and (not isinstance(ref["file"], str) or not ref["file"].strip()):
            self.problems.append(f"{where}: a ref's `file` is a path")
            return
        if not lines:
            return
        if not file:
            self.warnings.append(f"{where}: its ref gives lines but no file, and `source` has none")
            return
        length = self.file_length(file)
        if length is None:
            self.warnings.append(f"{where}: can't find {file}, so its lines aren't checked; give its path "
                                 "from the folder you were started in")
        elif lines[1] > length:
            self.problems.append(f"{where}: its ref ends at line {lines[1]}, but {file} has {length}")

    def file_length(self, file):
        if file not in self.files:
            length = None
            for path in (Path(file), Path(self.folder or ".") / file):
                if path.is_file():
                    with contextlib.suppress(OSError):
                        length = len(path.read_text(encoding="utf-8", errors="replace").splitlines())
                    break
            self.files[file] = length
        return self.files[file]

    def check_skipped(self):
        raw = self.seq.get("skipped") or []
        if not isinstance(raw, list):
            self.problems.append("`skipped` is a list of {what, why}")
            return
        for i, skip in enumerate(raw):
            where = f"skipped[{i}]"
            if not isinstance(skip, dict):
                self.problems.append(f"{where}: an entry is {{what, why}}")
                continue
            unknown(skip, SKIP_FIELDS, where, self.problems)
            text(skip.get("what"), where, "`what` was left out", MAX_LABEL, self.problems)
            text(skip.get("why"), where, "`why` it was left out", MAX_LABEL, self.problems)
            self.check_ref(skip.get("ref"), where)

    def style(self, label, where):
        if not label:
            return
        if CODE_LIKE.search(label):
            self.warnings.append(f"{where}: {label!r} reads like code; say it in words, or as the API call it is")
        elif len(label) > WARN_LABEL:
            self.warnings.append(f"{where}: a {len(label)}-character label makes a wide arrow; shorten it")


def check_sequence(seq, folder=None):
    """Every problem with a sequence, and what's worth knowing about it.

    Returns (problems, warnings, facts). Problems stop it being drawn; warnings are for the agent
    to look at; facts sum it up, and hold what `build` needs.
    """
    checker = Checker(seq, folder)
    problems, warnings = checker.run()
    facts = {"participants": checker.participants, "order": checker.order, "counts": checker.counts,
             "source": checker.source}
    return problems, warnings, facts


def checked(path):
    seq = load(path)
    problems, warnings, facts = check_sequence(seq, Path(path).parent)
    if problems:
        fail(f"{path} has {plural(len(problems), 'problem')}; fix them and check again:\n  - "
             + "\n  - ".join(problems))
    return seq, warnings, facts


# --- the outline, for the agent to read back ------------------------------------------------------

def outline(steps, names, indent=1):
    """The flow as indented lines: what the agent wrote, in the order it will be drawn."""
    pad = "  " * indent
    out = []
    for step in steps:
        kind = step_kind(step)
        if kind == "message":
            a, b = names[step["from"]], names[step["to"]]
            arrow = "-->" if step.get("return") else ">"
            out.append(f"{pad}{a} {arrow} {b}: {step['label'].strip()}")
            out += outline(step.get("calls") or [], names, indent + 1)
            if "reply" in step:
                out.append(f"{pad}{b} --> {a}: {step['reply'].strip()}")
        elif kind == "note":
            where = f"{step['side']} of" if step.get("side") else "over"
            out.append(f"{pad}Note {where} {', '.join(names[p] for p in step['over'])}: {step['note'].strip()}")
        elif kind in BRANCHED:
            for i, branch in enumerate(step[kind]):
                word = kind if i == 0 else ("else" if kind == "alt" else "and")
                out.append(f"{pad}{word} [{branch['when'].strip()}]")
                out += outline(branch["steps"], names, indent + 1)
        else:
            out.append(f"{pad}{kind} [{step[kind].strip()}]")
            out += outline(step["steps"], names, indent + 1)
    return out


def summary(seq, facts):
    c, parts = facts["counts"], facts["participants"]
    head = [plural(len(facts["order"]), "participant"), plural(c["messages"], "message")]
    for key, word in (("replies", "reply"), ("blocks", "block"), ("notes", "note")):
        if c[key]:
            head.append(plural(c[key], word) if word != "reply" else f"{c[key]} repl{'y' if c[key] == 1 else 'ies'}")
    names = {pid: parts[pid]["label"].replace("\n", " ") for pid in facts["order"]}
    people = []
    for pid in facts["order"]:
        p = parts[pid]
        extra = [x for x in (p["type"], p["group"] and f"in {p['group']}") if x]
        people.append(names[pid] + (f" ({', '.join(extra)})" if extra else ""))
    return [f"{seq.get('title') or 'The flow'}: {', '.join(head)}",
            "Participants, left to right: " + "; ".join(people),
            "The flow:"] + outline(seq["steps"], names) + [
            f"Skipped: {s['what']} ({s['why']})" for s in seq.get("skipped") or []]


# --- building the diagram -------------------------------------------------------------------------

def one_line(label):
    return "<br/>".join(part.strip() for part in label.strip().split("\n"))


def ref_text(ref, source):
    if not ref:
        return ""
    if ref.get("lines"):
        lines = ref["lines"] if isinstance(ref["lines"], list) else [ref["lines"], ref["lines"]]
        at = f"L{lines[0]}" if lines[0] == lines[1] else f"L{lines[0]}-{lines[1]}"
        file = ref.get("file")
        if file and file != source.get("file"):
            at = f"{Path(file).name}:{at[1:]}"
        return at
    return ref.get("section", "")


class Builder:
    def __init__(self, seq, facts, numbers=False, refs=False):
        self.seq, self.facts, self.refs = seq, facts, refs
        self.ids = {pid: f"p{i + 1}" for i, pid in enumerate(facts["order"])}
        self.lines = ["sequenceDiagram"] + (["autonumber"] if numbers else [])
        self.used = {"reply": False, "return": False, "activation": False, "self": False}

    def build(self):
        group = None
        for pid in self.facts["order"]:
            p = self.facts["participants"][pid]
            if p["group"] != group:
                if group:
                    self.lines.append("end")
                if p["group"]:
                    # A box's first word is read as its colour if it is one ("Red team"), so give it one.
                    self.lines.append(f"box transparent {one_line(p['group'])}")
                group = p["group"]
            pad = "  " if group else ""
            label = one_line(p["label"])
            if p["type"] == "actor":
                self.lines.append(f"{pad}actor {self.ids[pid]} as {label}")
            elif p["type"]:
                self.lines.append(f'{pad}participant {self.ids[pid]}@{{"type":"{p["type"]}"}} as {label}')
            else:
                self.lines.append(f"{pad}participant {self.ids[pid]} as {label}")
        if group:
            self.lines.append("end")
        self.steps(self.seq["steps"], 0)
        return {"diagram": "\n".join(self.lines)}

    def label(self, m, text_):
        label = one_line(text_)
        if self.refs:
            at = ref_text(m.get("ref"), self.facts["source"])
            if at:
                label += f"<br/>{at}"
        return label

    def steps(self, steps, depth):
        pad = "  " * depth
        for step in steps:
            kind = step_kind(step)
            if kind == "message":
                a, b = self.ids[step["from"]], self.ids[step["to"]]
                if step.get("return"):
                    self.used["return"] = True
                    self.lines.append(f"{pad}{a} -->> {b}: {self.label(step, step['label'])}")
                    continue
                # A bar on the receiver's lifeline while it answers. Not for a call holding other
                # steps: its long bar would cover the tags of the blocks drawn along that lifeline.
                busy = "reply" in step and a != b and not step.get("calls")
                if a == b:
                    self.used["self"] = True
                self.lines.append(f"{pad}{a} ->> {'+' if busy else ''}{b}: {self.label(step, step['label'])}")
                self.steps(step.get("calls") or [], depth)
                if "reply" in step:
                    self.used["reply"] = True
                    self.used["activation"] |= busy
                    self.lines.append(f"{pad}{b} -->> {'-' if busy else ''}{a}: {one_line(step['reply'])}")
            elif kind == "note":
                over = [self.ids[p] for p in step["over"]]
                where = f"{step['side']} of {over[0]}" if step.get("side") else f"over {','.join(over)}"
                self.lines.append(f"{pad}Note {where}: {one_line(step['note'])}")
            elif kind in BRANCHED:
                for i, branch in enumerate(step[kind]):
                    word = kind if i == 0 else ("else" if kind == "alt" else "and")
                    self.lines.append(f"{pad}{word} {one_line(branch['when'])}")
                    self.steps(branch["steps"], depth + 1)
                self.lines.append(f"{pad}end")
            else:
                self.lines.append(f"{pad}{kind} {one_line(step[kind])}")
                self.steps(step["steps"], depth + 1)
                self.lines.append(f"{pad}end")


def build_diagram(seq, facts, numbers=False, refs=False):
    """The `data` of an add_board_content sequence_diagram call, and the text to put above it."""
    builder = Builder(seq, facts, numbers, refs)
    data = builder.build()
    return data, note(seq, facts, builder.used)


def note(seq, facts, used):
    """The text above the diagram: what it is, where it came from, and a key to the arrows used."""
    source = facts["source"]
    name = seq.get("title") or source.get("entry") or "This flow"
    where = []
    if source.get("entry") and source.get("entry") != name:
        where.append(f"`{source['entry']}`")
    if source.get("file"):
        where.append(f"in `{source['file']}`")
    if source.get("lines"):
        a, b = span(source["lines"], "", [])
        where.append(f"line {a}" if a == b else f"lines {a} to {b}")
    if source.get("commit"):
        where.append(f"at commit {source['commit']}")
    first = f"**{name}**" + (f", from {', '.join(where)}" if where else "")
    key = ["Solid arrows: calls and messages"]
    if used["reply"] or used["return"]:
        key.append("Dashed: replies")
    if used["activation"]:
        key.append("A bar on a lifeline: busy answering")
    lines = [first, ". ".join(key) + "."]
    if source.get("url"):
        lines.append(source["url"])
    return "\n".join(lines)


# --- command line -----------------------------------------------------------------------------------

def cmd_check(args):
    seq, warnings, facts = checked(args.sequence)
    print("\n".join(summary(seq, facts)))
    for w in warnings:
        print(f"Warning: {w}")
    print("OK" if not warnings else f"OK, with {plural(len(warnings), 'warning')} to look at")


def cmd_build(args):
    seq, warnings, facts = checked(args.sequence)
    data, text_ = build_diagram(seq, facts, args.numbers, args.refs)
    out = Path(args.out) if args.out else Path(args.sequence).with_suffix(".diagram.json")
    out.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    c = facts["counts"]
    print(f"Wrote {out}: {plural(len(facts['order']), 'participant')}, "
          f"{plural(c['messages'] + c['replies'], 'message')} (replies included)")
    print(f"Board title: {seq.get('title') or facts['source'].get('entry') or 'Flow'} sequence diagram")
    print("Text above the diagram:\n" + "\n".join("  " + line for line in text_.split("\n")))
    print(f"Check: fetch with the diagram's scope should say {plural(len(facts['order']), 'participant')}, "
          f"{plural(c['messages'] + c['replies'], 'message')}")
    for w in warnings:
        print(f"Warning: {w}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("check", help="check a sequence.json, and print the flow as it will be drawn")
    p.add_argument("sequence")
    p.set_defaults(func=cmd_check)
    p = sub.add_parser("build", help="write the diagram to send to Whimsical")
    p.add_argument("sequence")
    p.add_argument("--out", help="where to write it (default: next to sequence.json, as <name>.diagram.json)")
    p.add_argument("--numbers", action="store_true", help="number the messages")
    p.add_argument("--refs", action="store_true", help="add each message's lines or section under its label")
    p.set_defaults(func=cmd_build)
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
