import copy
import json

import pytest
import seqdiagram
from conftest import DEMO, FIXTURES, ROOT, demo, run_script, tiny


def check(seq, folder=ROOT):
    return seqdiagram.check_sequence(seq, folder)


def problems_of(seq):
    return check(seq)[0]


def warnings_of(seq):
    return check(seq)[1]


def diagram(seq, **options):
    problems, _, facts = check(seq)
    assert problems == []
    return seqdiagram.build_diagram(seq, facts, **options)[0]["diagram"].split("\n")


# ---------------------------------------------------------------- the demo


@pytest.mark.parametrize("name", ["place-order", "refunds"])
def test_the_demo_checks_clean(name):
    problems, warnings, _ = check(demo(name))
    assert problems == [] and warnings == []


@pytest.mark.parametrize("ref, expected", [
    ({"lines": 11}, "db.customers.findById"),
    ({"lines": 16}, "db.carts.findOpen"),
    ({"lines": 21}, "reserveStock"),
    ({"lines": 30}, "releaseStock"),
    ({"lines": 44}, "emailQueue.publish"),
    ({"file": "inventory.ts", "lines": 8}, "lockRow"),
    ({"file": "inventory.ts", "lines": 16}, "reservations.create"),
    ({"file": "payments.ts", "lines": 8}, "fetch("),
])
def test_the_demo_refs_point_at_the_code(ref, expected):
    text = (DEMO / ref.get("file", "orders.ts")).read_text().splitlines()
    assert expected in text[ref["lines"] - 1]


def test_the_demo_refs_are_the_fixture_refs():
    """Every ref in the fixture points at a line that does what the message says, checked above or here."""
    refs = []

    def walk(steps):
        for step in steps:
            if "ref" in step:
                refs.append(step["ref"])
            walk(step.get("calls") or [])
            walk(step.get("steps") or [])
            for kind in ("alt", "par"):
                for branch in step.get(kind) or []:
                    walk(branch["steps"])
    walk(demo()["steps"])
    assert len(refs) == 16
    for ref in refs:
        file = DEMO / (ref["file"].rsplit("/", 1)[-1] if "file" in ref else "orders.ts")
        lines = ref["lines"] if isinstance(ref["lines"], list) else [ref["lines"]] * 2
        assert lines[1] <= len(file.read_text().splitlines())


def test_the_demo_counts_what_whimsical_will_report():
    _, _, facts = check(demo())
    assert len(facts["order"]) == 5
    assert facts["counts"]["messages"] + facts["counts"]["replies"] == 23


def test_the_demo_diagram():
    lines = diagram(demo())
    assert lines[:8] == [
        "sequenceDiagram",
        "participant p1 as Web app",
        "box transparent Acme backend",
        "  participant p2 as Orders API",
        '  participant p3@{"type":"database"} as Postgres',
        '  participant p4@{"type":"queue"} as Email queue',
        "end",
        "participant p5 as Globex Pay",
    ]
    # The outer call holds other steps: no bar, which would cover the blocks' tags.
    assert lines[8] == "p1 ->> p2: POST /orders"
    assert lines[-1] == "p2 -->> p1: 201 Created, with the order's id"
    assert "p2 ->> +p3: Find the open cart" in lines and "p3 -->> -p2: The cart" in lines
    assert "Note right of p5: Waits 0.5 s longer after each failure" in lines
    assert sum(line.strip() == "end" for line in lines) == 1 + 9     # the box, and every block
    assert [line.strip() for line in lines if line.strip().startswith(("alt ", "else ", "par ", "and "))] == [
        "alt Declined", "else Failed 3 times", "par Confirm by email", "and Close the cart"]


# ---------------------------------------------------------------- check


def test_a_tiny_sequence_is_fine():
    assert check(tiny())[:2] == ([], [])


@pytest.mark.parametrize("change, expected", [
    ({"steps": []}, "`steps` is a list"),
    ({"extra": 1}, "unknown field 'extra'"),
    ({"title": ""}, "`title` is text"),
    ({"source": {"kind": "slack"}}, "`kind` is one of"),
    ({"source": {"lines": [5, 2]}}, "first <= last"),
    ({"participants": [{"id": "app", "label": "App"}]}, "at least two"),
])
def test_the_top_level_is_checked(change, expected):
    assert any(expected in p for p in problems_of(tiny(**change)))


def edit_participant(seq, pid, **fields):
    for p in seq["participants"]:
        if p["id"] == pid:
            p.update(fields)
    return seq


@pytest.mark.parametrize("fields, expected", [
    ({"id": "auth service"}, "`id` is a short name"),
    ({"id": "app"}, "used twice"),
    ({"label": ""}, "needs a `label`"),
    ({"label": "x" * 41}, "keep it to 40"),
    ({"label": "APP"}, "already has the label"),
    ({"type": "server"}, "`type` is one of"),
    ({"group": ""}, "`group` is a short name"),
    ({"colour": "red"}, "unknown field 'colour'"),
])
def test_participants_are_checked(fields, expected):
    assert any(expected in p for p in problems_of(edit_participant(tiny(), "auth", **fields)))


def test_a_group_is_next_to_each_other():
    seq = tiny(participants=[
        {"id": "a", "label": "A", "group": "Backend"},
        {"id": "b", "label": "B"},
        {"id": "c", "label": "C", "group": "Backend"},
    ], steps=[{"from": "a", "to": "b", "label": "x"}, {"from": "b", "to": "c", "label": "y"}])
    assert any("aren't next to each other" in p for p in problems_of(seq))


def test_every_participant_takes_part():
    seq = tiny()
    seq["participants"].append({"id": "db", "label": "Database", "type": "database"})
    assert any("no message goes to or from db" in p for p in problems_of(seq))


def message(**fields):
    m = {"from": "app", "to": "auth", "label": "POST /login"}
    m.update(fields)
    return m


@pytest.mark.parametrize("step, expected", [
    (message(to="db"), "'db', which isn't a participant"),
    (message(label=""), "needs a `label`"),
    (message(label="x" * 81), "keep it to 80"),
    (message(label="a\nb\nc"), "keep it to 80 on 2"),
    (message(reply=""), "needs a `reply`"),
    (message(**{"return": True, "reply": "x"}), "has no `reply` or `calls`"),
    (message(**{"return": "yes"}), "`return` is true or false"),
    (message(to="app", reply="x"), "work it does itself"),
    (message(calls=[]), "needs `steps`"),
    (message(ref={"line": 3}), "unknown field 'line'"),
    (message(ref="orders.ts:3"), "`ref` is an object"),
    ({"from": "app", "to": "auth", "label": "x", "note": "y", "over": ["app"]}, "a step is one of"),
    ({"label": "x"}, "a step is one of"),
    ("x", "a step is an object"),
])
def test_messages_are_checked(step, expected):
    assert any(expected in p for p in problems_of(tiny(steps=[step])))


@pytest.mark.parametrize("step, expected", [
    ({"loop": "", "steps": [message()]}, "a label for the loop"),
    ({"opt": "Has a coupon"}, "needs `steps`"),
    ({"opt": "Has a coupon", "steps": [message()], "when": "x"}, "unknown field 'when'"),
    ({"alt": [{"when": "Yes", "steps": [message()]}]}, "for one, use opt"),
    ({"par": [{"when": "A", "steps": [message()]}]}, "two or more branches"),
    ({"alt": [{"when": "Yes", "steps": [message()]}, {"steps": [message()]}]}, "needs a `when`"),
    ({"alt": [{"when": "Yes", "steps": [message()]}, {"when": "No", "steps": []}]}, "needs `steps`"),
    ({"alt": [{"when": "Yes", "steps": [message()]}, {"when": "No", "steps": [message()]}], "steps": []},
     "steps go in its branches"),
    ({"note": "x", "over": ["db"]}, "'db', which isn't a participant"),
    ({"note": "x", "over": ["app", "auth", "app"]}, "one or two participants"),
    ({"note": "x", "over": ["app", "auth"], "side": "right"}, "over two, leave it out"),
    ({"note": "x", "over": ["app"], "side": "top"}, "`side` is left or right"),
    ({"note": "x" * 121, "over": ["app"]}, "keep it to 120"),
])
def test_blocks_and_notes_are_checked(step, expected):
    assert any(expected in p for p in problems_of(tiny(steps=[message(), step])))


def test_too_much_is_refused():
    many = tiny(steps=[message(reply="ok")] * 51)
    assert any("more than a diagram can show" in p for p in problems_of(many))
    some = tiny(steps=[message(reply="ok")] * 26)
    assert any("a lot to read" in w for w in warnings_of(some))
    wide = tiny(participants=[{"id": f"p{i}", "label": f"P{i}"} for i in range(21)],
                steps=[{"from": f"p{i}", "to": f"p{i + 1}", "label": "x"} for i in range(20)])
    assert any("more than fit across a board" in p for p in problems_of(wide))


def test_a_ref_past_the_end_of_its_file_is_refused():
    seq = demo()
    seq["steps"][0]["ref"] = {"lines": 400}
    assert any("has 49" in p for p in problems_of(seq))


def test_a_ref_to_a_file_it_cant_find_is_a_warning():
    seq = tiny(source={"kind": "code", "file": "src/nowhere.ts"}, steps=[message(ref={"lines": 3})])
    assert any("can't find src/nowhere.ts" in w for w in warnings_of(seq))


# ---------------------------------------------------------------- secrets


@pytest.mark.parametrize("label, expected", [
    ("Authorization: Bearer abcdef1234567890XYZ", "a bearer or basic token"),
    ("Basic dXNlcjpwYXNzd29yZA==", "a bearer or basic token"),
    ("Cookie eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjMifQ", "a JWT"),
    ("Charge with sk_live_51Hc8aBcDeFgHiJ", "an API key"),
    ("Key AKIAIOSFODNN7EXAMPLE", "an API key"),
    ("password=hunter22", "a password or token written out"),
    ("GET /me?token=9f8e7d6c5b", "a password or token written out"),
    ("Pay with 4242 4242 4242 4242", "a card number"),
])
def test_secrets_are_refused(label, expected):
    found = [p for p in problems_of(tiny(steps=[message(label=label)])) if expected in p]
    assert found
    assert label[-6:] not in found[0]                  # never repeated, even in part


def test_secrets_are_refused_anywhere_in_the_file():
    seq = tiny(source={"kind": "code", "url": "https://acme.example/orders?api_key=abc123def456"})
    assert any("source.url" in p and "written out" in p for p in problems_of(seq))


@pytest.mark.parametrize("label", [
    "Exchange the code for a token",
    "Authorization: Bearer <token>",
    "Bearer ${process.env.GLOBEX_PAY_KEY}",
    "Send the password reset email",
    "token: <the session token>",
    "POST /v1/charges",
    "order-confirmation event",
    "Order 1234 placed",
])
def test_ordinary_labels_pass(label):
    problems, warnings, _ = check(tiny(steps=[message(label=label)]))
    assert problems == [] and warnings == []


@pytest.mark.parametrize("label, expected", [
    ("Email ada@acme.example", "holds an email address"),
    ("Look up 9b2cF4kQ7xLm2PzR8vWn3TyH", "looks like a key"),
    ("Commit 3f9a1c2e4b5d6f708192a3b4c5d6e7f8", "looks like a key"),
])
def test_what_might_be_personal_or_a_key_is_a_warning(label, expected):
    [warning] = warnings_of(tiny(steps=[message(label=label)]))
    assert expected in warning and label.split()[-1][:4] not in warning


# ---------------------------------------------------------------- warnings


def test_messages_from_code_without_a_ref_are_listed():
    seq = demo()
    del seq["steps"][0]["calls"][0]["ref"]
    [warning] = warnings_of(seq)
    assert "1 message from code with no `ref`" in warning and "Find the signed-in customer" in warning
    refunds = demo("refunds")
    del refunds["steps"][0]["ref"]
    assert warnings_of(refunds) == []                 # a doc's refs are welcome, not required


def test_calls_start_from_the_receiver():
    seq = tiny(participants=[{"id": "app", "label": "App"}, {"id": "auth", "label": "Auth"},
                             {"id": "db", "label": "DB"}],
               steps=[message(calls=[{"from": "app", "to": "db", "label": "x"}], reply="ok")])
    assert any("in the calls to auth, but starts from app" in w for w in warnings_of(seq))


def test_steps_after_a_return_are_flagged():
    seq = tiny(steps=[message(calls=[{"from": "auth", "to": "app", "label": "401", "return": True},
                                     {"from": "auth", "to": "app", "label": "200", "return": True}])])
    assert any("can't happen" in w for w in warnings_of(seq))


@pytest.mark.parametrize("label, expected", [
    ("db.carts.findOpen(id)", "reads like code"),
    ("x => x.id", "reads like code"),
    ("A label that goes on and on about what the service does here", "makes a wide arrow"),
])
def test_labels_are_looked_at(label, expected):
    assert any(expected in w for w in warnings_of(tiny(steps=[message(label=label)])))


def test_deep_blocks_are_flagged():
    step = message()
    for _ in range(5):
        step = {"opt": "Again", "steps": [step]}
    assert any("5 deep" in w for w in warnings_of(tiny(steps=[step])))


# ---------------------------------------------------------------- build


def test_a_tiny_diagram():
    assert diagram(tiny()) == [
        "sequenceDiagram",
        "participant p1 as App",
        "participant p2 as Auth service",
        "p1 ->> +p2: POST /login",
        "p2 -->> -p1: A session",
    ]


def test_participant_types_and_labels_are_safe_for_the_syntax():
    seq = tiny(participants=[{"id": "end", "label": "Red team", "type": "actor", "group": "Red"},
                             {"id": "b", "label": "Note: over\nyou", "type": "collections"}],
               steps=[{"from": "end", "to": "b", "label": "end\nloop", "reply": "%% ok"}])
    assert diagram(seq) == [
        "sequenceDiagram",
        "box transparent Red",
        "  actor p1 as Red team",
        "end",
        'participant p2@{"type":"collections"} as Note: over<br/>you',
        "p1 ->> +p2: end<br/>loop",
        "p2 -->> -p1: %% ok",
    ]


def test_numbers_and_refs():
    seq = demo()
    lines = diagram(seq, numbers=True, refs=True)
    assert lines[1] == "autonumber"
    assert "p2 ->> +p3: Find the open cart<br/>L16" in lines
    assert "  p2 ->> +p3: Lock its stock row<br/>inventory.ts:7-8" in lines
    assert "  p2 ->> +p5: POST /v1/charges<br/>payments.ts:8-12" in lines
    refunds = diagram(demo("refunds"), refs=True)
    assert "p1 ->> p2: Asks for a refund, with the order number<br/>Asking for a refund" in refunds


def test_the_note_above_says_where_it_comes_from_and_what_the_arrows_mean():
    seq = demo()
    seq["source"]["commit"] = "4f2a9c1"
    _, _, facts = check(seq)
    _, text = seqdiagram.build_diagram(seq, facts)
    assert text.split("\n") == [
        "**Place an order**, from `POST /orders`, in `docs/examples/sequence-diagram/orders.ts`, lines 10 to 49, "
        "at commit 4f2a9c1",
        "Solid arrows: calls and messages. Dashed: replies. A bar on a lifeline: busy answering.",
    ]
    plain = tiny(steps=[message()])
    _, _, facts = check(plain)
    assert seqdiagram.build_diagram(plain, facts)[1] == "**Log in**\nSolid arrows: calls and messages."


def test_building_leaves_the_contract_alone():
    seq = demo()
    before = copy.deepcopy(seq)
    diagram(seq, numbers=True, refs=True)
    assert seq == before


# ---------------------------------------------------------------- the command line


def test_check_prints_the_flow(tmp_path):
    out = run_script("check", FIXTURES / "place-order.json").stdout
    assert out.startswith("Place an order: 5 participants, 16 messages, 7 replies, 9 blocks, 1 note\n")
    assert "  Web app > Orders API: POST /orders\n" in out
    assert "      Orders API --> Web app: 402 Your card was declined\n" in out
    assert "    Note right of Globex Pay: Waits 0.5 s longer after each failure\n" in out
    assert out.endswith("OK\n")


def test_build_writes_the_data_for_whimsical(tmp_path):
    out = tmp_path / "x.diagram.json"
    printed = run_script("build", FIXTURES / "place-order.json", "--out", out).stdout
    data = json.loads(out.read_text())
    assert list(data) == ["diagram"] and data["diagram"].startswith("sequenceDiagram\n")
    assert "Board title: Place an order sequence diagram" in printed
    assert "should say 5 participants, 23 messages" in printed


def test_build_writes_next_to_the_contract_by_default(tmp_path):
    path = tmp_path / "sequence.json"
    path.write_text(json.dumps(tiny()))
    run_script("build", path, cwd=tmp_path)
    assert (tmp_path / "sequence.diagram.json").is_file()


def test_problems_stop_it_with_every_one_listed(tmp_path):
    path = tmp_path / "sequence.json"
    path.write_text(json.dumps(tiny(steps=[message(to="db", label="")])))
    result = run_script("build", path, check=False)
    assert result.returncode != 0 and not (tmp_path / "sequence.diagram.json").exists()
    assert "3 problems" in result.stderr and "'db'" in result.stderr and "needs a `label`" in result.stderr


@pytest.mark.parametrize("content, expected", [
    ("{", "not valid JSON"),
    ("[]", "a JSON object"),
])
def test_unreadable_files_say_so(tmp_path, content, expected):
    path = tmp_path / "sequence.json"
    path.write_text(content)
    assert expected in run_script("check", path, check=False).stderr
