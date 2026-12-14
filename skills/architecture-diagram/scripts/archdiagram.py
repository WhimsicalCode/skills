#!/usr/bin/env python3
"""Turn your reading of a system into an architecture diagram for a Whimsical board.

    python3 archdiagram.py scan [<folder>]
    python3 archdiagram.py check <architecture.json>
    python3 archdiagram.py build <architecture.json> [--out <chart.json>] [--context] [--focus <boundary>]
                                 [--refs] [--direction left-right|top-down]

`scan` lists what in a folder describes the deployed system: infrastructure as code, compose and
Kubernetes files, platform configs, Dockerfiles, CI, the services' dependencies, and the names
(never the values) set in env files. It also lists the files not to open because they can hold
secrets.

architecture.json is the contract (references/architecture-format.md): the system's parts, the
boundaries they run in, and the links between them. `check` checks it, refuses anything that
looks like a secret, and lists the icons to confirm with the Whimsical MCP. `build` writes the
flowchart Whimsical draws: the `data` of an add_board_content call, each part in its boundary,
each link labelled with what flows and how. It also prints the text to put above the chart.

The script never calls Whimsical or the network, and reads nothing but the folder it scans,
architecture.json and the files its refs name.
"""

import argparse
import contextlib
import json
import os
import re
import sys
from collections import Counter, OrderedDict
from pathlib import Path

# --- what a diagram is made of ----------------------------------------------------------------------

# Each kind of part, and how it's drawn when it has no provider icon: (shape, colour, deco, icon).
KINDS = OrderedDict([
    ("person", ("rect", None, None, "single-01")),
    ("client", ("rect", "purple", "outline", None)),
    ("gateway", ("hexagon", "purple", "outline", None)),
    ("service", ("rect", "blue", "outline", None)),
    ("job", ("rect", "blue", "dashes", None)),
    ("queue", ("pill", "orange", "outline", None)),
    ("database", ("cylinder", "green", "outline", None)),
    ("cache", ("cylinder", "yellow", "outline", None)),
    ("storage", ("cylinder", "silver", "outline", None)),
    ("external", ("rect", "silver", "dashes", None)),
])
OUTSIDE = {"person", "external"}          # never part of the system itself (folded out in --context)
LEFT = ("person", "client")               # drawn first, at the left
BOUNDARY_KINDS = OrderedDict([            # each kind of boundary, and its colour
    ("cloud", "orange"), ("region", "silver"), ("network", "green"), ("subnet", "blue"),
    ("cluster", "purple"), ("namespace", "blue"), ("host", "silver"), ("system", "silver"), ("zone", "yellow"),
])
SOURCE_KINDS = ("repo", "folder", "doc", "mermaid", "description")
TRACED = {"repo", "folder"}               # sources whose parts should each say where they're defined

TOP_FIELDS = {"title", "source", "boundaries", "parts", "links", "skipped"}
SOURCE_FIELDS = {"kind", "path", "commit", "url", "files"}
BOUNDARY_FIELDS = {"id", "label", "kind", "in", "collapsed"}
PART_FIELDS = {"id", "label", "kind", "tech", "icon", "in", "count", "ref"}
LINK_FIELDS = {"from", "to", "label", "protocol", "async", "both", "main", "ref"}
REF_FIELDS = {"file", "lines"}
SKIP_FIELDS = {"what", "why", "ref"}

MAX_LABEL, MAX_TECH, MAX_LINK, MAX_PROTOCOL, MAX_BOUNDARY = 40, 40, 40, 24, 60
MAX_PARTS, WARN_PARTS = 80, 30
MAX_WORD = 18                             # a longer word in a part's label breaks across lines
WARN_LINKS = 60
ID = re.compile(r"[A-Za-z_][A-Za-z0-9_-]*\Z")
ICON = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
CODE_LIKE = re.compile(r"[{}$]|\w\.\w+\(|=>|&&|\|\||==")

# Icons Whimsical has: confirmed with its MCP's icon lookup, aliases included. Others need a lookup.
KNOWN_ICONS = set("""
aws-lambda aws-s3 aws-ec2 aws-rds aws-dynamodb aws-sqs aws-sns aws-ecs aws-eks aws-cloudfront aws-cloudwatch aws-
route-53 aws-api-gateway aws-elasticache aws-cognito aws-aurora aws-athena aws-kinesis aws-eventbridge aws-
documentdb aws-efs aws-ecr aws-elastic-load-balancing aws-fargate aws-step-functions aws-secrets-manager aws-app-
runner aws-amplify aws-appsync aws-batch aws-waf aws-elastic-beanstalk aws-glue aws-key-management-service aws-
identity-and-access-management aws-systems-manager aws-transit-gateway aws-backup amazon-simple-storage-service
amazon-ec2 amazon-rds amazon-dynamodb amazon-simple-queue-service amazon-simple-notification-service amazon-elastic-
container-service amazon-elastic-kubernetes-service amazon-cloudfront amazon-cloudwatch amazon-route-53 amazon-api-
gateway amazon-elasticache amazon-cognito amazon-aurora amazon-athena amazon-kinesis amazon-eventbridge amazon-
documentdb amazon-efs amazon-elastic-container-registry amazon-simple-email-service amazon-opensearch-service
amazon-redshift amazon-managed-streaming-for-apache-kafka amazon-mq amazon-memorydb amazon-sagemaker amazon-bedrock
amazon-elastic-block-store amazon-timestream amazon-neptune gcp-cloud-run gcp-cloud-sql gcp-cloud-storage gcp-pubsub
gcp-cloud-functions gcp-compute-engine gcp-google-kubernetes-engine gcp-bigquery gcp-firestore gcp-memorystore gcp-
cloud-load-balancing gcp-cloud-cdn gcp-app-engine gcp-cloud-spanner gcp-bigtable gcp-cloud-tasks gcp-cloud-scheduler
gcp-secret-manager gcp-artifact-registry gcp-cloud-dns gcp-cloud-api-gateway gcp-dataflow gcp-cloud-armor azure-
function-apps azure-app-services azure-sql-database azure-storage-accounts azure-cosmos-db azure-service-bus azure-
kubernetes-services azure-container-instances azure-cache-redis azure-front-door-and-cdn-profiles azure-application-
gateways azure-load-balancers azure-virtual-machine azure-virtual-networks azure-key-vaults azure-event-hubs azure-
event-grid-topics azure-api-management-services azure-database-postgresql-server azure-database-mysql-server azure-
blob-block azure-storage-queue azure-openai azure-static-apps azure-container-registries azure-monitor azure-cdn-
profiles cloudflare-workers cloudflare-r2 cloudflare-d1 cloudflare-kv cloudflare-queues cloudflare-pages cloudflare-
durable-objects cloudflare-waf cloudflare-dns cloudflare-tunnel cloudflare-load-balancing cloudflare-cache
cloudflare-pub-sub cloudflare-hyperdrive cloudflare-workers-ai cloudflare-images cloudflare-stream cloudflare-access
kubernetes-pod kubernetes-deployment kubernetes-service kubernetes-ingress kubernetes-stateful-set kubernetes-
daemon-set kubernetes-cron-job kubernetes-job kubernetes-config-map kubernetes-secret kubernetes-persistent-volume
kubernetes-persistent-volume-claim kubernetes-namespace kubernetes-node kubernetes-horizontal-pod-autoscaler
kubernetes-replica-set kubernetes-control-plane kubernetes-api-server kubernetes-etcd kubernetes-network-policy
kubernetes-storage-class kubernetes-service-account single-01 users-mm smartphone desktop globe server database api
mail email credit-card lock cloud sql firewall browser-chrome
""".split())  # noqa: SIM905

# Secrets: refused anywhere in the file, since a board is shared. Each is (what it is, pattern).
SECRETS = [
    ("a private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY")),
    ("a JWT", re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}")),
    ("a bearer or basic token", re.compile(r"\b(?:Bearer|Basic)\s+[A-Za-z0-9._~+/=-]{12,}")),
    ("an API key", re.compile(
        r"\b(?:(?:sk|pk|rk)_(?:live|test)_[A-Za-z0-9]{8,}|AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{20,}"
        r"|github_pat_[A-Za-z0-9_]{20,}|xox[abprs]-[A-Za-z0-9-]{10,}|AIza[0-9A-Za-z_-]{30,})")),
    ("a connection string with a password", re.compile(r"\b[a-z][a-z0-9+.-]*://[^/\s:@]+:(?![<{$*])[^@\s/]+@")),
    ("a password or token written out", re.compile(
        r"(?i)\b(?:password|passwd|pwd|secret|token|api[_-]?key|access[_-]?key|client[_-]?secret)"
        r"\s*[=:]\s*[\"']?(?![<{$*])[^\s\"'<>{}$*]{6,}")),
]
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
ACCOUNT = re.compile(r"(?<![\d.])\d{12}(?![\d.])")
IP = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
RANDOM = re.compile(r"[A-Za-z0-9+/=_-]{24,}")


def fail(message):
    sys.exit(f"archdiagram: {message}")


def plural(n, word):
    if n == 1:
        return f"1 {word}"
    if word.endswith("y") and not word.endswith(("ay", "ey", "oy")):
        return f"{n} {word[:-1]}ies"
    return f"{n} {word}es" if word.endswith(("ch", "sh", "s", "x")) else f"{n} {word}s"


def unknown(fields, allowed, where, problems):
    extra = sorted(set(fields) - allowed)
    if extra:
        problems.append(f"{where}: unknown field {', '.join(map(repr, extra))}; "
                        f"it takes {', '.join(sorted(allowed))}")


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


# --- what mustn't reach the board -----------------------------------------------------------------

def strings(value, path="architecture.json"):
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


def exposures(arch):
    """Problems for what looks like a secret, warnings for what might be private.

    Each says where it is and what kind of thing it looks like, never the value: the point is
    to keep it from being repeated.
    """
    problems, warnings = [], []
    for where, value in strings(arch):
        kind = next((what for what, pattern in SECRETS if pattern.search(value)), None)
        if kind:
            problems.append(f"{where}: looks like {kind}; a board is shared, so write what it is "
                            "(the database's password, <token>) instead")
            continue
        if where.endswith((".file", ".path", ".url")) or ".files[" in where:
            continue                  # paths and links: long names and digits are normal there
        if EMAIL.search(value):
            warnings.append(f"{where}: holds an email address; keep it only if it belongs on a shared board")
        if ACCOUNT.search(value):
            warnings.append(f"{where}: holds what looks like a cloud account number; leave it out unless the "
                            "board needs it (name the account instead: production, staging)")
        if IP.search(value):
            warnings.append(f"{where}: holds an IP address or range; keep it only if readers need it")
        if any((re.search(r"\d", run) and re.search(r"[a-z]", run) and re.search(r"[A-Z]", run)
                and not re.fullmatch(r"[A-Za-z]+(?:[_-][A-Za-z0-9]+)+", run))
               or re.fullmatch(r"[0-9a-f]{32,}", run) for run in RANDOM.findall(value)):
            warnings.append(f"{where}: holds what looks like a key, a token or an id; write what it is instead")
    return problems, warnings


# --- reading and checking ---------------------------------------------------------------------------

def load(path):
    try:
        arch = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        fail(f"{path}: no such file")
    except json.JSONDecodeError as e:
        fail(f"{path}: not valid JSON ({e.msg}, line {e.lineno}); fix it and check again")
    if not isinstance(arch, dict):
        fail(f"{path}: it holds a JSON object with `parts` and `links`; see references/architecture-format.md")
    return arch


class Checker:
    """Walks architecture.json once, collecting problems, warnings and what `build` needs."""

    def __init__(self, arch, folder=None):
        self.arch, self.folder = arch, folder
        self.problems, self.warnings = [], []
        self.boundaries, self.parts, self.links = OrderedDict(), OrderedDict(), []
        self.files = {}

    def run(self):
        arch, problems = self.arch, self.problems
        unknown(arch, TOP_FIELDS, "architecture.json", problems)
        title = arch.get("title")
        if not isinstance(title, str) or not title.strip():
            problems.append("`title` is text: the system's name, like `Acme Shop`")
        self.check_source()
        self.check_boundaries()
        self.check_parts()
        self.check_links()
        self.check_skipped()
        self.check_shape()
        refused, flagged = exposures(arch)
        problems.extend(refused)
        self.warnings.extend(flagged)
        return problems, self.warnings

    # -- the parts

    def check_source(self):
        source = self.arch.get("source") or {}
        if not isinstance(source, dict):
            self.problems.append("`source` is an object: kind, path, commit, url, files")
            source = {}
        unknown(source, SOURCE_FIELDS, "source", self.problems)
        kind = source.get("kind")
        if kind is not None and kind not in SOURCE_KINDS:
            self.problems.append(f"source: `kind` is one of {', '.join(SOURCE_KINDS)}, not {kind!r}")
        for key in ("path", "commit", "url"):
            if key in source and (not isinstance(source[key], str) or not source[key].strip()):
                self.problems.append(f"source: `{key}` is text")
        files = source.get("files", [])
        if not isinstance(files, list) or not all(isinstance(f, str) and f.strip() for f in files):
            self.problems.append("source: `files` is a list of the paths you read")
            files = []
        missing = [f for f in files if self.file_length(f) is None and not any(ch in f for ch in "*?")]
        if missing:
            self.warnings.append(f"source: can't find {', '.join(missing[:5])}"
                                 + (f" and {len(missing) - 5} more" if len(missing) > 5 else "")
                                 + "; give paths from the folder you were started in")
        if kind in TRACED and not files:
            self.warnings.append("source: list the files you read in `files`, so the board says where it comes from")
        self.source, self.kind = source, kind

    def check_boundaries(self):
        raw = self.arch.get("boundaries") or []
        if not isinstance(raw, list):
            self.problems.append("`boundaries` is a list of {id, label, kind, in}")
            raw = []
        for i, b in enumerate(raw):
            where = f"boundary {i + 1}"
            if not isinstance(b, dict):
                self.problems.append(f"{where}: a boundary is an object with id, label and kind")
                continue
            bid = b.get("id")
            if not isinstance(bid, str) or not ID.match(bid):
                self.problems.append(f"{where}: `id` is a short name of letters, digits, _ and -, like prod_vpc")
                continue
            where = f"boundary {bid}"
            unknown(b, BOUNDARY_FIELDS, where, self.problems)
            if bid in self.boundaries:
                self.problems.append(f"{where}: the id is used twice; give each boundary its own")
                continue
            label = text(b.get("label"), where, "a `label`, what it is (`AWS account: production`)",
                         MAX_BOUNDARY, self.problems)
            kind = b.get("kind")
            if kind not in BOUNDARY_KINDS:
                self.problems.append(f"{where}: `kind` is one of {', '.join(BOUNDARY_KINDS)}, not {kind!r}")
            collapsed = b.get("collapsed", False)
            if not isinstance(collapsed, bool):
                self.problems.append(f"{where}: `collapsed` is true or false")
                collapsed = False
            self.boundaries[bid] = {"label": label, "kind": kind, "in": b.get("in"), "collapsed": collapsed}
        for bid, b in self.boundaries.items():
            parent = b["in"]
            if parent is None:
                continue
            if parent not in self.boundaries:
                self.problems.append(f"boundary {bid}: `in` is {parent!r}, which isn't a boundary")
                b["in"] = None
                continue
            seen, at = {bid}, parent
            while at is not None:
                if at in seen:
                    self.problems.append(f"boundary {bid}: its `in` goes round in a circle; a boundary sits in "
                                         "one bigger than itself")
                    b["in"] = None
                    break
                seen.add(at)
                at = self.boundaries[at]["in"]

    def check_parts(self):
        raw = self.arch.get("parts")
        if not isinstance(raw, list) or not raw:
            self.problems.append("`parts` is a list of the system's parts, each {id, label, kind}")
            raw = []
        labels = {}
        for i, p in enumerate(raw):
            where = f"part {i + 1}"
            if not isinstance(p, dict):
                self.problems.append(f"{where}: a part is an object with id, label and kind")
                continue
            pid = p.get("id")
            if not isinstance(pid, str) or not ID.match(pid):
                self.problems.append(f"{where}: `id` is a short name of letters, digits, _ and -, like orders_api")
                continue
            where = f"part {pid}"
            unknown(p, PART_FIELDS, where, self.problems)
            if pid in self.parts or pid in self.boundaries:
                self.problems.append(f"{where}: the id is used twice; give each part and boundary its own")
                continue
            label = text(p.get("label"), where, "a `label`, its name on the diagram", MAX_LABEL, self.problems,
                         lines=2)
            if label:
                long_words = [w for w in re.split(r"[\s/]+", label) if len(w) > MAX_WORD]
                if long_words:
                    self.warnings.append(f"{where}: {long_words[0]!r} is too long to fit across a box, so it breaks "
                                         "mid-word; write the name as people say it (`Recommendation service`), "
                                         "or with spaces or hyphens")
                key = (label.lower(), str(p.get("tech", "")).lower())
                if key in labels:
                    self.problems.append(f"{where}: {labels[key]} has the same label; give each part its own name")
                labels[key] = pid
                self.style(label, where)
            kind = p.get("kind")
            if kind not in KINDS:
                self.problems.append(f"{where}: `kind` is one of {', '.join(KINDS)}, not {kind!r}")
            tech = p.get("tech")
            if tech is not None:
                tech = text(tech, where, "`tech`, what it runs on (`Node.js on ECS`)", MAX_TECH, self.problems)
            icon = p.get("icon")
            if icon is not None and (not isinstance(icon, str) or not ICON.match(icon)):
                self.problems.append(f"{where}: `icon` is a Whimsical icon name, lowercase words joined by hyphens "
                                     "(aws-lambda); leave it out to draw the part by its kind")
                icon = None
            parent = p.get("in")
            if parent is not None and parent not in self.boundaries:
                self.problems.append(f"{where}: `in` is {parent!r}, which isn't a boundary"
                                     + (f"; they are {', '.join(self.boundaries)}" if self.boundaries else ""))
                parent = None
            if parent and kind in OUTSIDE:
                self.warnings.append(f"{where}: a {kind} is outside the system, but it's in {parent}; "
                                     "leave out its `in` unless it really runs there")
            count = p.get("count")
            if count is not None and (not isinstance(count, int) or isinstance(count, bool) or count < 2):
                self.problems.append(f"{where}: `count` is how many alike this part stands for, 2 or more")
                count = None
            self.check_ref(p.get("ref"), where)
            self.parts[pid] = {"label": label, "kind": kind, "tech": tech or None, "icon": icon, "in": parent,
                               "count": count, "ref": p.get("ref")}
        if self.kind in TRACED:
            untraced = [pid for pid, p in self.parts.items() if not p["ref"] and p["kind"] not in OUTSIDE]
            if untraced:
                shown = ", ".join(untraced[:8]) + (", ..." if len(untraced) > 8 else "")
                self.warnings.append(f"{plural(len(untraced), 'part')} with no `ref`: {shown}. Give each the file "
                                     "that defines it")

    def check_links(self):
        raw = self.arch.get("links")
        if not isinstance(raw, list):
            self.problems.append("`links` is a list of {from, to, label}")
            raw = []
        seen = set()
        for i, link in enumerate(raw):
            where = f"link {i + 1}"
            if not isinstance(link, dict):
                self.problems.append(f"{where}: a link is an object with from, to and label")
                continue
            unknown(link, LINK_FIELDS, where, self.problems)
            a, b = link.get("from"), link.get("to")
            ok = True
            for end, what in ((a, "from"), (b, "to")):
                if end not in self.parts:
                    ok = False
                    if end in self.boundaries:
                        self.problems.append(f"{where}: `{what}` is the boundary {end!r}; links join parts, so "
                                             "name the part inside it that's called")
                    elif self.parts:
                        self.problems.append(f"{where}: `{what}` is {end!r}, which isn't a part")
            if ok:
                where = f"link {a} > {b}"
                if a == b:
                    self.problems.append(f"{where}: a part linked to itself; leave it out")
                    ok = False
            label = link.get("label")
            if label is not None:
                label = text(label, where, "a `label`, what flows (`orders`, `order placed`)", MAX_LINK,
                             self.problems)
                self.style(label, where)
            protocol = link.get("protocol")
            if protocol is not None:
                protocol = text(protocol, where, "a `protocol` (`HTTPS`, `SQL`, `gRPC`)", MAX_PROTOCOL,
                                self.problems)
            if not label and not protocol and "label" not in link:
                self.warnings.append(f"{where}: no `label` or `protocol`; say what flows, or how")
            flags = {}
            for key in ("async", "both", "main"):
                value = link.get(key, False)
                if not isinstance(value, bool):
                    self.problems.append(f"{where}: `{key}` is true or false")
                    value = False
                flags[key] = value
            self.check_ref(link.get("ref"), where)
            if not ok:
                continue
            key = (a, b, (label or "").lower())
            if key in seen:
                self.problems.append(f"{where}: the same link is there twice; keep one")
                continue
            seen.add(key)
            self.links.append({"from": a, "to": b, "label": label or None, "protocol": protocol or None, **flags})

    def check_skipped(self):
        raw = self.arch.get("skipped") or []
        if not isinstance(raw, list):
            self.problems.append("`skipped` is a list of {what, why}")
            return
        for i, skip in enumerate(raw):
            where = f"skipped[{i}]"
            if not isinstance(skip, dict):
                self.problems.append(f"{where}: an entry is {{what, why}}")
                continue
            unknown(skip, SKIP_FIELDS, where, self.problems)
            text(skip.get("what"), where, "`what` was left out", 80, self.problems)
            text(skip.get("why"), where, "`why` it was left out", 80, self.problems)
            self.check_ref(skip.get("ref"), where)

    def check_shape(self):
        """What only shows once everything is read: empty boundaries, loose parts, size, the main path."""
        if any(p.startswith(("`parts`", "`links`")) for p in self.problems):
            return
        held = Counter()
        for p in self.parts.values():
            at = p["in"]
            while at:
                held[at] += 1
                at = self.boundaries[at]["in"]
        for bid in self.boundaries:
            if not held[bid]:
                self.problems.append(f"boundary {bid}: no part is in it; put the parts that run there in it "
                                     "(`in`), or leave it out")
        linked = {end for link in self.links for end in (link["from"], link["to"])}
        loose = [pid for pid in self.parts if pid not in linked]
        if loose and len(self.parts) > 1:
            self.warnings.append(f"nothing links to {', '.join(loose)}; link "
                                 f"{'it' if len(loose) == 1 else 'each'} to what it talks to, or leave "
                                 f"{'it' if len(loose) == 1 else 'them'} out and say why in `skipped`")
        n = len(self.parts)
        if n > MAX_PARTS:
            self.problems.append(f"{n} parts is more than a diagram can show readably ({MAX_PARTS} at most): fold "
                                 "alike parts into one with `count`, or collapse boundaries (see the format)")
        elif n > WARN_PARTS:
            self.warnings.append(f"{n} parts is a lot to read: fold alike parts into one with `count`, collapse "
                                 "some boundaries, or draw an overview and offer each boundary on its own (--focus)")
        if len(self.links) > WARN_LINKS:
            self.warnings.append(f"{len(self.links)} links is a lot to follow; merge links between the same parts")
        self.check_main()

    def check_main(self):
        main = [link for link in self.links if link["main"]]
        if not main:
            if len(self.links) > 6:
                self.warnings.append("no link is `main`; mark the path of the system's main request, from whoever "
                                     "starts it to where it ends, so the layout keeps it straight")
            return
        outs, ins = Counter(link["from"] for link in main), Counter(link["to"] for link in main)
        for pid in sorted(set(outs) | set(ins)):
            if outs[pid] > 1 or ins[pid] > 1:
                self.problems.append(f"part {pid}: has {outs[pid]} main links out and {ins[pid]} in; the main path "
                                     "is one line, so mark at most one of each")

    # -- helpers

    def check_ref(self, ref, where):
        if ref is None:
            return
        if not isinstance(ref, dict):
            self.problems.append(f"{where}: `ref` is an object: file, lines")
            return
        unknown(ref, REF_FIELDS, f"{where}, its ref", self.problems)
        file = ref.get("file")
        if not isinstance(file, str) or not file.strip():
            self.problems.append(f"{where}: a ref's `file` is the path of the file that defines it")
            return
        lines = span(ref.get("lines"), f"{where}, its ref", self.problems)
        length = self.file_length(file)
        if length is None:
            self.warnings.append(f"{where}: can't find {file}; give its path from the folder you were started in")
        elif lines and lines[1] > length:
            self.problems.append(f"{where}: its ref ends at line {lines[1]}, but {file} has {length}")

    def file_length(self, file):
        if file not in self.files:
            length = None
            for path in (Path(file), Path(self.folder or ".") / file):
                if path.is_file():
                    with contextlib.suppress(OSError):
                        length = len(path.read_text(encoding="utf-8", errors="replace").splitlines())
                    break
                if path.is_dir():
                    length = 0
                    break
            self.files[file] = length
        return self.files[file]

    def style(self, label, where):
        if label and CODE_LIKE.search(label):
            self.warnings.append(f"{where}: {label!r} reads like code or a template; say it in words")


def check_architecture(arch, folder=None):
    """Every problem with an architecture, and what's worth knowing about it.

    Returns (problems, warnings, model). Problems stop it being drawn; warnings are for the agent
    to look at; the model holds what `build` needs.
    """
    checker = Checker(arch, folder)
    problems, warnings = checker.run()
    model = {"title": (arch.get("title") or "").strip() if isinstance(arch.get("title"), str) else "",
             "source": checker.source, "boundaries": checker.boundaries, "parts": checker.parts,
             "links": checker.links}
    return problems, warnings, model


def checked(path):
    arch = load(path)
    problems, warnings, model = check_architecture(arch, Path(path).parent)
    if problems:
        fail(f"{path} has {plural(len(problems), 'problem')}; fix them and check again:\n  - "
             + "\n  - ".join(problems))
    return arch, warnings, model


def icons_to_confirm(model):
    """Icon names not in KNOWN_ICONS: an unknown name makes Whimsical refuse the whole chart."""
    return sorted({p["icon"] for p in model["parts"].values() if p["icon"] and p["icon"] not in KNOWN_ICONS})


# --- views: the whole system, a boundary, or its context -----------------------------------------

def ancestors(model, bid):
    out = []
    while bid:
        out.append(bid)
        bid = model["boundaries"][bid]["in"]
    return out


def view(model, context=False, focus=None):
    """What to draw: {boundaries, nodes, links}, with collapsed boundaries folded into one node each,
    the system folded into one for --context, or only one boundary and its neighbours for --focus.

    Nodes are {id, label, kind, tech, icon, in, count, collapsed}; links are merged where folding
    makes several join the same two nodes.
    """
    parts, bounds = model["parts"], model["boundaries"]
    if focus is not None and focus not in bounds:
        fail(f"--focus {focus}: there's no boundary with that id; they are {', '.join(bounds) or 'none'}")
    if context and focus:
        fail("--context draws the whole system as one box, and --focus one boundary of it: choose one")

    where = {}                     # part id -> the node it's drawn as
    nodes = OrderedDict()
    kept = OrderedDict()           # boundaries drawn as groups
    if context:
        system = "system"
        inside = [pid for pid, p in parts.items() if p["kind"] not in OUTSIDE]
        if not inside:
            fail("--context folds the system's own parts into one box, and every part here is a person or external")
        nodes[system] = {"id": system, "label": model["title"], "kind": "collapsed", "tech": None, "icon": None,
                         "in": None, "count": None, "collapsed": len(inside), "bkind": "system"}
        for pid in inside:
            where[pid] = system
        for pid, p in parts.items():
            if pid not in where:
                nodes[pid] = {"id": pid, **p, "in": None, "collapsed": None}
                where[pid] = pid
    else:
        inside_focus = None
        if focus:
            inside_focus = {pid for pid, p in parts.items() if focus in ancestors(model, p["in"])}
            near = {end for link in model["links"] for end in (link["from"], link["to"])
                    if {link["from"], link["to"]} & inside_focus}
        for pid, p in parts.items():
            if inside_focus is not None and pid not in inside_focus and pid not in near:
                continue
            chain = ancestors(model, p["in"]) if (inside_focus is None or pid in inside_focus) else []
            if focus:
                chain = chain[:chain.index(focus) + 1] if focus in chain else []
            # The outermost collapsed boundary it's in, if any, below the focus.
            folded = next((bid for bid in reversed(chain) if bounds[bid]["collapsed"] and bid != focus), None)
            if folded:
                where[pid] = folded
                if folded not in nodes:
                    b = bounds[folded]
                    nodes[folded] = {"id": folded, "label": b["label"], "kind": "collapsed", "tech": None,
                                     "icon": None, "in": None, "count": None, "collapsed": 0, "bkind": b["kind"]}
                nodes[folded]["collapsed"] += 1
                chain = chain[chain.index(folded) + 1:]
            else:
                where[pid] = pid
                nodes[pid] = {"id": pid, **p, "collapsed": None}
            nodes[where[pid]]["in"] = chain[0] if chain else None
            for bid in chain:
                kept[bid] = bounds[bid]
        kept = OrderedDict((bid, b) for bid, b in bounds.items() if bid in kept)

    merged = OrderedDict()
    for link in model["links"]:
        a, b = where.get(link["from"]), where.get(link["to"])
        if a is None or b is None or a == b:
            continue
        key = (a, b, link["async"])
        if key not in merged:
            merged[key] = {"from": a, "to": b, "labels": [], "protocols": [], "async": link["async"],
                           "both": link["both"], "main": link["main"], "count": 0}
        m = merged[key]
        m["count"] += 1
        m["main"] = m["main"] or link["main"]
        m["both"] = m["both"] and link["both"]
        if link["label"] and link["label"] not in m["labels"]:
            m["labels"].append(link["label"])
        if link["protocol"] and link["protocol"] not in m["protocols"]:
            m["protocols"].append(link["protocol"])
    links = list(merged.values())
    # Folding can join main links: keep the main path only while it's still one line.
    outs = Counter(m["from"] for m in links if m["main"])
    ins = Counter(m["to"] for m in links if m["main"])
    if any(v > 1 for v in outs.values()) or any(v > 1 for v in ins.values()):
        for m in links:
            m["main"] = False
    return {"boundaries": kept, "nodes": nodes, "links": links}


# --- the outline, for the agent to read back ------------------------------------------------------

def node_text(node):
    name = node["label"].replace("\n", " ")
    extra = [x for x in (node.get("tech"), node["count"] and f"x{node['count']}") if x]
    return name + (f" ({', '.join(extra)})" if extra else "")


def link_text(link, names):
    arrow = "<->" if link["both"] else ("~>" if link["async"] else "->")
    what = "; ".join(link["labels"])
    how = ", ".join(link["protocols"])
    tail = ": " + what if what else ""
    tail += f" [{how}]" if how else ""
    tail += " (main)" if link["main"] else ""
    return f"  {names[link['from']]} {arrow} {names[link['to']]}{tail}"


def summary(model, drawn):
    nodes, bounds = drawn["nodes"], drawn["boundaries"]
    async_ = sum(1 for link in drawn["links"] if link["async"])
    head = f"{model['title']}: {plural(len(model['parts']), 'part')}"
    if bounds:
        head += f" in {plural(len(bounds), 'boundary')}"
    head += f", {plural(len(drawn['links']), 'link')}" + (f" ({async_} async)" if async_ else "")
    names = {nid: n["label"].replace("\n", " ") for nid, n in nodes.items()}
    out = [head]

    def tree(parent, depth):
        """The nodes in a boundary (None: in none), then the boundaries in it, each with its own."""
        pad = "  " * (depth + 1)
        lines = []
        for n in nodes.values():
            if n["in"] != parent:
                continue
            if n["kind"] == "collapsed":
                lines.append(f"{pad}{n['label']}: folded into one box, {plural(n['collapsed'], 'part')}")
            else:
                lines.append(f"{pad}{node_text(n)}: {n['kind']}" + (f", icon {n['icon']}" if n["icon"] else ""))
        for bid, b in bounds.items():
            if (b["in"] if b["in"] in bounds else None) == parent:
                lines.append(f"{pad}[{b['label']}] ({b['kind']})")
                lines += tree(bid, depth + 1)
        return lines

    out.append("Parts, by where they run ([boundaries] in brackets):")
    out += tree(None, 0)
    out.append("Links:")
    out += [link_text(link, names) for link in drawn["links"]]
    return out


# --- building the chart -----------------------------------------------------------------------------

def node_label(node, refs=False):
    first = node["label"].strip()
    if node["count"]:
        first += f" ×{node['count']}"
    lines = [first]
    if node["kind"] == "collapsed":
        lines.append(plural(node["collapsed"], "part"))
    elif node.get("tech"):
        lines.append(node["tech"])
    if refs and node.get("ref"):
        ref = node["ref"]
        at = Path(ref["file"]).name
        if ref.get("lines"):
            first_line = ref["lines"][0] if isinstance(ref["lines"], list) else ref["lines"]
            at += f":{first_line}"
        lines.append(at)
    return "\n".join(lines)


def link_label(link):
    what = link["labels"]
    label = what[0] if len(what) == 1 else (", ".join(what) if len(", ".join(what)) <= MAX_LINK
                                             else f"{what[0]} and {len(what) - 1} more")
    how = ", ".join(link["protocols"])
    if label and how:
        return f"{label} ({how})" if len(label) + len(how) <= 28 else f"{label}\n{how}"
    return label or how


def order_nodes(drawn):
    """People and clients first, then the system boundary by boundary, then what's outside it."""
    nodes, bounds = drawn["nodes"], drawn["boundaries"]
    rank = {bid: i for i, bid in enumerate(bounds)}
    first = [n for n in nodes.values() if n["kind"] in LEFT and n["in"] is None]
    last = [n for n in nodes.values() if n["kind"] == "external" and n["in"] is None]
    middle = [n for n in nodes.values() if n not in first and n not in last]
    middle.sort(key=lambda n: (rank.get(n["in"], -1) if n["in"] else -1))
    return first + middle + last


def order_links(drawn):
    """The main path first, from its start to its end, then the rest as given."""
    main = [link for link in drawn["links"] if link["main"]]
    by_from = {link["from"]: link for link in main}
    targets = {link["to"] for link in main}
    path = []
    for start in [link["from"] for link in main if link["from"] not in targets]:
        at = start
        while at in by_from and by_from[at] not in path:
            path.append(by_from[at])
            at = by_from[at]["to"]
    path += [link for link in main if link not in path]       # a main loop: keep it, in order given
    return path + [link for link in drawn["links"] if not link["main"]]


def build_chart(model, drawn, refs=False, direction="left-right"):
    """The `data` of an add_board_content flowchart call."""
    bounds = drawn["boundaries"]
    nodes = []
    for n in order_nodes(drawn):
        node = {"id": n["id"], "label": node_label(n, refs)}
        if n["kind"] == "collapsed":
            node.update(shape="rect", color=BOUNDARY_KINDS[n["bkind"]], deco="fill")
        else:
            shape, color, deco, icon = KINDS[n["kind"]]
            if n["icon"] or icon:
                node["icon"] = n["icon"] or icon
            else:
                node["shape"] = shape
                if color:
                    node["color"] = color
                if deco and deco != "outline":
                    node["deco"] = deco
        nodes.append(node)
    edges = []
    for link in order_links(drawn):
        edge = {"from": link["from"], "to": link["to"]}
        label = link_label(link)
        if label:
            edge["label"] = label
        if link["async"]:
            edge["style"] = "dotted-arrow"
        if link["both"]:
            edge["from_endpoint"] = "arrow"
        if link["main"]:
            edge["main"] = True
        edges.append(edge)
    groups, into = OrderedDict(), {}
    # Outer boundaries first. Whimsical needs a group inside another to hold less than it, so a
    # boundary holding just what the one around it holds (a cluster with one namespace) joins it.
    for bid in sorted(bounds, key=lambda b: len(ancestors_in(drawn, b))):
        b = bounds[bid]
        members = [n["id"] for n in drawn["nodes"].values() if bid in ancestors_in(drawn, n["in"])]
        if not members:
            continue
        outer = into.get(b["in"])
        if outer and set(groups[outer]["nodes"]) == set(members):
            groups[outer]["label"] += f" / {b['label']}"
            into[bid] = outer
            continue
        into[bid] = bid
        groups[bid] = {"id": bid, "label": b["label"], "nodes": members, "color": BOUNDARY_KINDS[b["kind"]],
                       "style": "outline"}
    groups = list(groups.values())
    data = {"direction": direction, "nodes": nodes, "edges": edges}
    if groups:
        data["groups"] = groups
    return data


def ancestors_in(drawn, bid):
    out = []
    while bid and bid in drawn["boundaries"]:
        out.append(bid)
        bid = drawn["boundaries"][bid]["in"]
    return out


def read_from(files, root=None):
    """The files read, short: grouped by folder, without the repository's own folder in front."""
    prefix = (root.strip("/") + "/") if root and root.strip("/") not in (".", "") else None
    folders = OrderedDict()
    for f in files:
        f = f[2:] if f.startswith("./") else f
        if prefix and f.startswith(prefix):
            f = f[len(prefix):]
        folder = str(Path(f).parent)
        folders.setdefault(folder, []).append(f)
    items = []
    for folder, names in folders.items():
        if folder == "." or len(names) == 1:
            items += [f"`{n}`" for n in names]
        else:
            items.append(f"`{folder}/` ({len(names)} files)")
    return ", ".join(items[:4]) + (f" and {len(items) - 4} more" if len(items) > 4 else "")


def board_title(model, context=False, focus=None):
    if context:
        return f"{model['title']} system context"
    if focus:
        return f"{model['title']} architecture: {model['boundaries'][focus]['label']}"
    return f"{model['title']} architecture"


def note(model, drawn, context=False, focus=None):
    """The text above the chart: what it is, where it came from, and a key to what's drawn."""
    source = model["source"]
    name = model["title"]
    if context:
        name += ": system context"
    elif focus:
        name += f": {model['boundaries'][focus]['label']}"
    where = []
    if source.get("path"):
        where.append(f"`{source['path']}`")
    if source.get("commit"):
        where.append(f"at commit {source['commit']}")
    files = source.get("files") or []
    if files:
        where.append("read from " + read_from(files, source.get("path")))
    lines = [f"**{name}**" + (f", from {', '.join(where)}" if where else "")]
    if source.get("url"):
        lines.append(source["url"])
    kinds = {n["kind"] for n in drawn["nodes"].values() if not n["icon"]}
    key = ["Solid arrows: requests, in the direction they're made"]
    if any(link["async"] for link in drawn["links"]):
        key.append("dashed: messages and events nobody waits on")
    shapes = [what for kind, what in (("database", "cylinders: where data is kept"),
                                      ("queue", "pills: queues and topics"),
                                      ("external", "dashed boxes: services outside the system"),
                                      ("collapsed", "the filled box: the system itself" if context
                                       else "filled boxes: boundaries folded into one box"))
              if kind in kinds or (kind == "database" and kinds & {"cache", "storage"})]
    lines.append("Key: " + "; ".join(key + shapes) + ".")
    return "\n".join(lines)


# --- scan: what in a folder describes the system ---------------------------------------------------

SKIP_DIRS = {".git", "node_modules", "vendor", ".terraform", "dist", "build", ".venv", "venv", "env",
             "__pycache__", "target", ".next", ".nuxt", "coverage", ".cache", "bower_components", "Pods",
             ".tox", ".mypy_cache", ".pytest_cache", ".ruff_cache", ".gradle", ".idea", ".vscode",
             ".serverless", "cdk.out", ".aws-sam", ".pulumi", "site-packages", ".svelte-kit", ".turbo",
             ".yarn", ".pnpm-store", "tmp", "log", "logs"}
MAX_FILES, MAX_PEEK, MAX_SHOWN = 50000, 128 * 1024, 12
ENV_EXAMPLE = re.compile(r"\.env(?:\.[\w.-]+)?\.(?:example|sample|template|dist|defaults|tpl)\Z|"
                         r"(?:example|sample|template)\.env\Z", re.I)
NEVER_READ = [
    (re.compile(r"\.env(?:\.[\w.-]+)?\Z"), "an env file: values can be secrets"),
    (re.compile(r"\.tfstate(?:\.backup)?\Z|\.tfstate\.\d+"), "Terraform state: holds every secret it manages"),
    (re.compile(r"\.(?:pem|key|p12|pfx|jks|keystore|crt)\Z|\Aid_(?:rsa|dsa|ecdsa|ed25519)"), "a key or certificate"),
    (re.compile(r"\A(?:credentials|\.npmrc|\.pypirc|\.netrc|\.htpasswd|kubeconfig)"
                r"(?:\.(?:json|ya?ml|toml))?\Z"), "credentials"),
    (re.compile(r"\.kubeconfig\Z"), "credentials"),
]
CARE = [(re.compile(r"\.tfvars(?:\.json)?\Z"), "Terraform variables: can hold secrets; read names, not values"),
        (re.compile(r"\Asecrets?\.(?:ya?ml|json|toml)\Z|\.secrets?\.(?:ya?ml|json)\Z"),
         "a secrets file: read its names, never its values")]
PLATFORMS = OrderedDict([
    ("fly.toml", "Fly.io"), ("render.yaml", "Render"), ("vercel.json", "Vercel"), ("now.json", "Vercel"),
    ("netlify.toml", "Netlify"), ("Procfile", "Heroku or a Procfile host"), ("app.json", "Heroku (app.json)"),
    ("railway.json", "Railway"), ("railway.toml", "Railway"), ("wrangler.toml", "Cloudflare Workers"),
    ("wrangler.json", "Cloudflare Workers"), ("wrangler.jsonc", "Cloudflare Workers"), ("firebase.json", "Firebase"),
    ("amplify.yml", "AWS Amplify"), ("apprunner.yaml", "AWS App Runner"), ("Dockerrun.aws.json", "Elastic Beanstalk"),
    ("cloudbuild.yaml", "Google Cloud Build"), ("cloudbuild.yml", "Google Cloud Build"), ("app.yaml", "App Engine"),
    ("app.yml", "App Engine"), ("skaffold.yaml", "Skaffold"), ("Tiltfile", "Tilt"), ("Pulumi.yaml", "Pulumi"),
    ("cdk.json", "AWS CDK"), ("serverless.yml", "Serverless Framework"), ("serverless.yaml", "Serverless Framework"),
    ("serverless.ts", "Serverless Framework"), ("serverless.js", "Serverless Framework"),
    ("samconfig.toml", "AWS SAM"), ("nixpacks.toml", "Nixpacks"), ("appspec.yml", "AWS CodeDeploy"),
    ("appspec.yaml", "AWS CodeDeploy"),
    ("kustomization.yaml", "Kustomize"), ("kustomization.yml", "Kustomize"), ("helmfile.yaml", "Helmfile"),
])
CI = [re.compile(p) for p in (r"\A\.github/workflows/[^/]+\.ya?ml\Z", r"(?:\A|/)\.gitlab-ci\.ya?ml\Z",
                              r"\A\.circleci/config\.ya?ml\Z", r"(?:\A|/)Jenkinsfile\Z",
                              r"\Abitbucket-pipelines\.ya?ml\Z", r"\Aazure-pipelines\.ya?ml\Z",
                              r"\A\.buildkite/[^/]+\.ya?ml\Z", r"\A\.drone\.ya?ml\Z", r"\A\.travis\.ya?ml\Z")]
DOCS = re.compile(r"(?i)(?:\A|/)(?:architecture|arch|system[-_]design|design)[^/]*\.(?:md|mdx|rst|txt|adoc)\Z|"
                  r"\.(?:mmd|mermaid|puml|plantuml|drawio|dsl|c4)\Z|\Adocs?/adr/|\A(?:ADR|adr)s?/")
MANIFESTS = OrderedDict([
    ("package.json", "Node.js"), ("pyproject.toml", "Python"), ("requirements.txt", "Python"),
    ("Pipfile", "Python"), ("setup.py", "Python"), ("go.mod", "Go"), ("Gemfile", "Ruby"), ("Cargo.toml", "Rust"),
    ("composer.json", "PHP"), ("pom.xml", "Java"), ("build.gradle", "Java/Kotlin"), ("build.gradle.kts", "Kotlin"),
    ("mix.exs", "Elixir"), ("deno.json", "Deno"), ("pubspec.yaml", "Dart"), ("Package.swift", "Swift"),
])
# What a dependency says the code talks to. Names are matched in lowercase, whole.
DEPENDENCIES = OrderedDict([
    ("PostgreSQL", "pg postgres pg-promise postgres.js psycopg psycopg2 psycopg2-binary asyncpg github.com/lib/pq "
                   "github.com/jackc/pgx github.com/jackc/pgx/v5 github.com/jackc/pgx/v4 tokio-postgres "
                   "@neondatabase/serverless @vercel/postgres"),
    ("MySQL", "mysql mysql2 mysqlclient pymysql aiomysql github.com/go-sql-driver/mysql"),
    ("SQLite", "sqlite3 better-sqlite3 rusqlite github.com/mattn/go-sqlite3 @libsql/client"),
    ("MongoDB", "mongodb mongoose pymongo motor mongoid go.mongodb.org/mongo-driver"),
    ("Redis", "redis ioredis @redis/client @upstash/redis github.com/redis/go-redis/v9 "
              "github.com/go-redis/redis/v8 redis-py aioredis"),
    ("a job queue on Redis", "bull bullmq bee-queue sidekiq rq resque"),
    ("Celery (a task queue)", "celery"),
    ("Elasticsearch or OpenSearch", "@elastic/elasticsearch elasticsearch @opensearch-project/opensearch "
                                    "opensearch-py github.com/elastic/go-elasticsearch/v8"),
    ("Kafka", "kafkajs kafka-python confluent-kafka aiokafka github.com/segmentio/kafka-go "
              "github.com/confluentinc/confluent-kafka-go rdkafka ruby-kafka"),
    ("RabbitMQ", "amqplib amqp-connection-manager pika aio-pika github.com/rabbitmq/amqp091-go "
                 "github.com/streadway/amqp bunny lapin"),
    ("NATS", "nats nats-py github.com/nats-io/nats.go"),
    ("Amazon S3", "@aws-sdk/client-s3 @aws-sdk/lib-storage"),
    ("Amazon SQS", "@aws-sdk/client-sqs"),
    ("Amazon SNS", "@aws-sdk/client-sns"),
    ("Amazon DynamoDB", "@aws-sdk/client-dynamodb @aws-sdk/lib-dynamodb dynamoose"),
    ("Amazon SES", "@aws-sdk/client-ses @aws-sdk/client-sesv2"),
    ("Amazon EventBridge", "@aws-sdk/client-eventbridge"),
    ("Amazon Kinesis", "@aws-sdk/client-kinesis"),
    ("AWS Lambda (invoked)", "@aws-sdk/client-lambda"),
    ("AWS Secrets Manager", "@aws-sdk/client-secrets-manager"),
    ("the AWS SDK", "aws-sdk boto3 aioboto3 github.com/aws/aws-sdk-go github.com/aws/aws-sdk-go-v2 aws-sdk-s3"),
    ("Google Cloud Storage", "@google-cloud/storage google-cloud-storage"),
    ("Google Pub/Sub", "@google-cloud/pubsub google-cloud-pubsub"),
    ("Firestore or Firebase", "@google-cloud/firestore google-cloud-firestore firebase-admin firebase"),
    ("BigQuery", "@google-cloud/bigquery google-cloud-bigquery"),
    ("Azure Blob Storage", "@azure/storage-blob azure-storage-blob"),
    ("Azure Service Bus", "@azure/service-bus azure-servicebus"),
    ("Azure Cosmos DB", "@azure/cosmos azure-cosmos"),
    ("Supabase", "@supabase/supabase-js supabase"),
    ("Stripe", "stripe @stripe/stripe-js github.com/stripe/stripe-go/v76 github.com/stripe/stripe-go/v78"),
    ("PayPal", "@paypal/checkout-server-sdk paypalrestsdk"),
    ("Twilio", "twilio"),
    ("SendGrid", "@sendgrid/mail sendgrid"),
    ("Mailgun", "mailgun.js mailgun-js mailgun"),
    ("Postmark", "postmark postmarker"),
    ("Resend", "resend"),
    ("Amazon SES (email)", "nodemailer-ses-transport"),
    ("an SMTP server", "nodemailer"),
    ("Slack", "@slack/web-api @slack/bolt slack_sdk slack-sdk"),
    ("OpenAI", "openai @ai-sdk/openai"),
    ("Anthropic", "@anthropic-ai/sdk anthropic @ai-sdk/anthropic"),
    ("Auth0", "auth0 @auth0/nextjs-auth0 auth0-python"),
    ("Clerk", "@clerk/nextjs @clerk/clerk-sdk-node @clerk/backend"),
    ("Okta", "@okta/okta-sdk-nodejs okta"),
    ("Algolia", "algoliasearch"),
    ("Sentry", "@sentry/node @sentry/nextjs @sentry/react @sentry/browser sentry-sdk github.com/getsentry/sentry-go"),
    ("Datadog", "dd-trace ddtrace datadog"),
    ("Segment", "@segment/analytics-node analytics-python"),
    ("PostHog", "posthog-node posthog-js posthog"),
    ("Pusher", "pusher pusher-js"),
    ("gRPC", "@grpc/grpc-js grpcio google.golang.org/grpc tonic"),
    ("GraphQL", "@apollo/server apollo-server graphql-yoga graphene strawberry-graphql github.com/99designs/gqlgen"),
    ("WebSockets", "socket.io ws websockets channels"),
    ("Prisma (an ORM: its schema names the database)", "@prisma/client prisma"),
    ("Temporal", "@temporalio/client @temporalio/worker temporalio go.temporal.io/sdk"),
])
DEP_INDEX = {name: what for what, names in DEPENDENCIES.items() for name in names.split()}
K8S_KIND = re.compile(r"^kind:\s*([A-Za-z]+)\s*$", re.M)
CFN = re.compile(r"AWSTemplateFormatVersion|AWS::Serverless|^\s+Type:\s*['\"]?AWS::|\"Type\"\s*:\s*\"AWS::", re.M)
ENV_NAME = re.compile(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=", re.M)


def peek(path):
    with contextlib.suppress(OSError), open(path, "rb") as f:
        return f.read(MAX_PEEK).decode("utf-8", errors="replace")
    return ""


def dependency_names(path, name, content):
    """The names of what a manifest depends on, at run time where the format says."""
    names = []
    if name in ("package.json", "composer.json"):
        with contextlib.suppress(ValueError, AttributeError):
            data = json.loads(content)
            for key in ("dependencies", "require", "optionalDependencies"):
                names += list((data.get(key) or {}).keys())
    elif name.startswith("requirements") or name == "Pipfile":
        names = [re.split(r"[\s\[<>=~!;@]", line.strip(), maxsplit=1)[0] for line in content.splitlines()
                 if line.strip() and not line.strip().startswith(("#", "-", "["))]
    elif name == "pyproject.toml":
        for block in re.findall(r"(?ms)^\s*dependencies\s*=\s*\[(.*?)\]\s*$", content):
            names += [re.split(r"[\s\[<>=~!;@]", s, maxsplit=1)[0] for s in re.findall(r"[\"']([^\"']+)[\"']", block)]
        poetry = re.search(r"(?ms)^\[tool\.poetry\.dependencies\]\s*$(.*?)(?=^\[|\Z)", content)
        if poetry:
            names += re.findall(r"(?m)^([A-Za-z0-9_.-]+)\s*=", poetry.group(1))
    elif name == "go.mod":
        names = re.findall(r"(?m)^\s*(?:require\s+)?([a-z0-9.-]+\.[a-z]{2,}/[^\s]+)\s+v", content)
    elif name == "Gemfile":
        names = re.findall(r"(?m)^\s*gem\s+['\"]([^'\"]+)['\"]", content)
    elif name == "Cargo.toml":
        block = re.search(r"(?ms)^\[dependencies\]\s*$(.*?)(?=^\[|\Z)", content)
        names = re.findall(r"(?m)^([A-Za-z0-9_-]+)\s*=", block.group(1)) if block else []
    return [n.lower() for n in names if n]


def scan(folder):
    """What in a folder describes the system, as printable lines."""
    root = Path(folder)
    if not root.is_dir():
        fail(f"{folder} isn't a folder")
    found = {"terraform": Counter(), "compose": [], "k8s": OrderedDict(), "helm": [], "cfn": [], "bicep": [],
             "platform": [], "docker": [], "ci": [], "docs": [], "manifests": OrderedDict(), "env": OrderedDict(),
             "never": [], "care": [], "copilot": []}
    files = dirs = 0
    skipped = Counter()
    truncated = False
    for here, subdirs, names in os.walk(root):
        rel_dir = Path(here).relative_to(root)
        keep = []
        for d in sorted(subdirs):
            if d in SKIP_DIRS or (d.startswith(".") and d not in (".github", ".circleci", ".buildkite", ".copilot")):
                skipped[d] += 1
            else:
                keep.append(d)
        subdirs[:] = keep
        dirs += 1
        for name in sorted(names):
            files += 1
            if files > MAX_FILES:
                truncated = True
                break
            rel = (rel_dir / name).as_posix()
            path = Path(here) / name
            classify(found, rel, name, path)
        if truncated:
            break
    return report(root, found, files, dirs, skipped, truncated)


def classify(found, rel, name, path):
    lower = name.lower()
    if ENV_EXAMPLE.search(lower):
        found["env"][rel] = ENV_NAME.findall(peek(path))
        return
    for pattern, why in NEVER_READ:
        if pattern.search(name):
            found["never"].append((rel, why))
            if why.startswith("an env file"):
                found["env"][rel] = ENV_NAME.findall(peek(path))
            return
    for pattern, why in CARE:
        if pattern.search(lower):
            if re.search(r"(?m)^kind:\s*Secret\s*$", peek(path)):
                found["never"].append((rel, "a Kubernetes Secret: read its names, never its data"))
            else:
                found["care"].append((rel, why))
            return
    folder = str(Path(rel).parent)
    if lower.endswith((".tf", ".tf.json", ".tofu")):
        found["terraform"][folder] += 1
    elif re.fullmatch(r"(?:docker-)?compose(?:[.-][\w.-]+)?\.ya?ml", lower):
        found["compose"].append(rel)
    elif lower == "chart.yaml":
        found["helm"].append(folder)
    elif lower.endswith(".bicep") or lower in ("azuredeploy.json", "main.bicepparam"):
        found["bicep"].append(rel)
    elif lower == "dockerfile" or lower.startswith("dockerfile.") or lower.endswith(".dockerfile"):
        found["docker"].append(rel)
    elif any(p.search(rel) for p in CI):
        found["ci"].append(rel)
    elif name in PLATFORMS:
        # app.yaml and app.json are common names: count them only when they look like App Engine's or Heroku's.
        content = peek(path) if name.startswith("app.") else ""
        generic = (name == "app.json" and not re.search(r'"(?:formation|buildpacks|addons)"', content)) or (
            name in ("app.yaml", "app.yml") and not re.search(r"(?m)^runtime:", content))
        if not generic:
            found["platform"].append((rel, PLATFORMS[name]))
    elif re.search(r"(?:\A|/)copilot/[^/]+/manifest\.ya?ml\Z", rel):
        found["copilot"].append(rel)
    elif name in MANIFESTS or re.fullmatch(r"requirements[\w.-]*\.txt", lower):
        language = MANIFESTS.get(name, "Python")
        deps = dependency_names(path, "requirements.txt" if lower.startswith("requirements") else name, peek(path))
        hints = OrderedDict()
        for dep in deps:
            what = DEP_INDEX.get(dep)
            if what is None and dep.startswith("@aws-sdk/client-"):
                what = "the AWS SDK"
            if what:
                hints.setdefault(what, []).append(dep)
        found["manifests"][rel] = (language, hints)
    if DOCS.search(rel):
        found["docs"].append(rel)
    if lower.endswith((".yaml", ".yml", ".json", ".template")) and not lower.startswith(("package", "tsconfig")) \
            and not lower.endswith(("-lock.json", ".lock.json")):
        content = peek(path)
        if "apiVersion:" in content:
            kinds = K8S_KIND.findall(content)
            if kinds and set(kinds) == {"Secret"}:
                found["never"].append((rel, "a Kubernetes Secret: read its names, never its data"))
            elif kinds:
                found["k8s"][rel] = [k for k in kinds if k != "Secret"]
                if "Secret" in kinds:
                    found["care"].append((rel, "holds a Kubernetes Secret among the rest: skip the Secret's data"))
        elif CFN.search(content):
            found["cfn"].append(rel)


def shown(items, limit=MAX_SHOWN):
    items = list(items)
    return ", ".join(items[:limit]) + (f", and {len(items) - limit} more" if len(items) > limit else "")


def report(root, found, files, dirs, skipped, truncated):
    out = [f"Scanned {root}: {plural(files, 'file')} in {plural(dirs, 'folder')}"
           + (f", leaving out {shown(sorted(skipped), 8)}" if skipped else "")]
    if truncated:
        out.append(f"Stopped after {MAX_FILES} files: scan a smaller folder, such as the one with the infrastructure")
    iac = []
    if found["terraform"]:
        t = found["terraform"]
        iac.append(f"Terraform or OpenTofu, {plural(sum(t.values()), 'file')}: "
                   + shown(f"{d}/ ({n})" if d != "." else f"./ ({n})" for d, n in t.most_common()))
    if found["cfn"]:
        iac.append("CloudFormation or SAM: " + shown(found["cfn"]))
    if found["bicep"]:
        iac.append("Azure Bicep or ARM: " + shown(found["bicep"]))
    if found["compose"]:
        iac.append("Docker Compose: " + shown(found["compose"]))
    if found["k8s"]:
        kinds = Counter(k for ks in found["k8s"].values() for k in ks)
        folders = Counter(str(Path(f).parent) for f in found["k8s"])
        iac.append(f"Kubernetes manifests, {plural(len(found['k8s']), 'file')}, in "
                   + shown(f"{d}/ ({n})" for d, n in folders.most_common()) + ": "
                   + ", ".join(f"{k} {n}" for k, n in kinds.most_common(12)))
    if found["helm"]:
        iac.append("Helm charts: " + shown(f"{d}/" for d in found["helm"]))
    if found["copilot"]:
        iac.append("AWS Copilot services: " + shown(found["copilot"]))
    platforms = OrderedDict()
    for rel, what in found["platform"]:
        platforms.setdefault(what, []).append(rel)
    for what, rels in platforms.items():
        iac.append(f"{what}: {shown(rels, 6)}")
    out.append("Infrastructure and deployment:" if iac else "Infrastructure and deployment: none found")
    out += ["  " + line for line in iac]
    if found["docker"]:
        out.append(f"Dockerfiles ({len(found['docker'])}): " + shown(found["docker"]))
    if found["manifests"]:
        out.append("Code, by manifest, with what its dependencies talk to (check each in the code):")
        for i, (rel, (language, hints)) in enumerate(found["manifests"].items()):
            if i == 30:
                out.append(f"  and {len(found['manifests']) - 30} more manifests")
                break
            talk = "; ".join(f"{what} ({', '.join(deps[:3])})" for what, deps in hints.items())
            out.append(f"  {rel}: {language}" + (f": {talk}" if talk else ""))
    if found["env"]:
        out.append("Names set in env files, which hint at what the code connects to (values never read here):")
        for rel, names in list(found["env"].items())[:12]:
            what = "an example, fine to open" if ENV_EXAMPLE.search(Path(rel).name.lower()) else "don't open"
            out.append(f"  {rel} ({what}): " + (shown(dict.fromkeys(names), 30) if names else "no names"))
    if found["ci"]:
        out.append("CI and deploys: " + shown(found["ci"]))
    if found["docs"]:
        out.append("Docs about the architecture: " + shown(found["docs"]))
    if found["never"]:
        out.append("Don't open these (they can hold secrets):")
        out += [f"  {rel}: {why}" for rel, why in found["never"][:20]]
        if len(found["never"]) > 20:
            out.append(f"  and {len(found['never']) - 20} more")
    if found["care"]:
        out.append("Read with care, names only:")
        out += [f"  {rel}: {why}" for rel, why in found["care"][:20]]
    return out


# --- command line -----------------------------------------------------------------------------------

def cmd_scan(args):
    print("\n".join(scan(args.folder)))


def cmd_check(args):
    arch, warnings, model = checked(args.architecture)
    drawn = view(model)
    print("\n".join(summary(model, drawn)))
    confirm = icons_to_confirm(model)
    if confirm:
        print("Icons to confirm with the Whimsical MCP's icon lookup before you build (an unknown name makes "
              "Whimsical refuse the whole chart): " + ", ".join(confirm))
    for w in warnings:
        print(f"Warning: {w}")
    print("OK" if not warnings else f"OK, with {plural(len(warnings), 'warning')} to look at")


def cmd_build(args):
    arch, warnings, model = checked(args.architecture)
    drawn = view(model, context=args.context, focus=args.focus)
    data = build_chart(model, drawn, refs=args.refs, direction=args.direction)
    suffix = ".context" if args.context else (f".{args.focus}" if args.focus else "")
    out = Path(args.out) if args.out else Path(args.architecture).with_name(
        Path(args.architecture).stem + suffix + ".chart.json")
    out.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    title = board_title(model, args.context, args.focus)
    print(f"Wrote {out}: {plural(len(data['nodes']), 'node')}, {plural(len(data['edges']), 'link')}, "
          f"{plural(len(data.get('groups', [])), 'boundary')}")
    print(f"Board title: {title}")
    print("Text above the chart:\n" + "\n".join("  " + line for line in note(model, drawn, args.context,
                                                                               args.focus).split("\n")))
    confirm = icons_to_confirm(model)
    if confirm:
        print("Icons not yet confirmed: " + ", ".join(confirm) + ". Look them up before sending the chart")
    if len(data["nodes"]) > WARN_PARTS:
        print(f"Warning: {len(data['nodes'])} nodes is a big chart; offer an overview with boundaries collapsed")
    for w in warnings:
        print(f"Warning: {w}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("scan", help="list what in a folder describes the system")
    p.add_argument("folder", nargs="?", default=".")
    p.set_defaults(func=cmd_scan)
    p = sub.add_parser("check", help="check an architecture.json, and print it as it will be drawn")
    p.add_argument("architecture")
    p.set_defaults(func=cmd_check)
    p = sub.add_parser("build", help="write the chart to send to Whimsical")
    p.add_argument("architecture")
    p.add_argument("--out", help="where to write it (default: next to architecture.json, as <name>.chart.json)")
    p.add_argument("--context", action="store_true", help="draw the system as one box, with its people and "
                                                          "outside services (a C4 system context)")
    p.add_argument("--focus", metavar="BOUNDARY", help="draw only this boundary, and the parts it talks to")
    p.add_argument("--refs", action="store_true", help="add the file that defines each part under its label")
    p.add_argument("--direction", choices=("left-right", "top-down"), default="left-right")
    p.set_defaults(func=cmd_build)
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
