import copy
import json

import procmap
import pytest
from conftest import DEMOS, EXAMPLES, FIXTURES, ROOT, demo, run_script, tiny


def check(process, folder=ROOT):
    return procmap.check_process(process, folder)


def problems_of(process):
    return check(process)[0]


def warnings_of(process):
    return check(process)[1]


def facts_of(process):
    problems, _, facts = check(process)
    assert problems == []
    return facts


def chart(process, **options):
    return procmap.build_chart(facts_of(process), **options)[0]["mermaid"].split("\n")


def with_source(tmp_path, text, **changes):
    """A tiny process whose source is `text`, saved in tmp_path."""
    (tmp_path / "source.md").write_text(text)
    process = tiny(source={"kind": "doc", "file": "source.md"}, **changes)
    return process, tmp_path


# ---------------------------------------------------------------- the demos


@pytest.mark.parametrize("name", DEMOS)
def test_the_demos_check_clean(name):
    problems, warnings, _ = check(demo(name))
    assert problems == [] and warnings == []


@pytest.mark.parametrize("name", DEMOS)
def test_the_demos_read_the_example_sources(name):
    process = demo(name)
    file = ROOT / process["source"]["file"]
    assert file.parent == EXAMPLES and file.is_file()


@pytest.mark.parametrize("name, step, expected", [
    ("purchase-requests", "form", "fills in the purchase request form"),
    ("purchase-requests", "rejects", "If they reject it"),
    ("purchase-requests", "over_25k", "over 25,000 EUR"),
    ("purchase-requests", "wait_invoice", "Finance waits for the supplier's invoice"),
    ("purchase-requests", "corrected", "asks the supplier for a corrected invoice"),
    ("refund-thread", "dispute", "open payment dispute"),
    ("refund-thread", "age", "less than 30 days old"),
    ("refund-thread", "under_1k", "Under 1,000 EUR"),
    ("onboarding-kickoff", "book", "within 3 working days"),
    ("onboarding-kickoff", "low_usage", "under 40 percent of seats"),
    ("onboarding-kickoff", "answer", "within 10 working days"),
])
def test_the_demos_lines_point_at_the_source(name, step, expected):
    process = demo(name)
    text = (ROOT / process["source"]["file"]).read_text().splitlines()
    lines = next(s["lines"] for s in process["steps"] if s["id"] == step)
    a, b = (lines, lines) if isinstance(lines, int) else lines
    assert expected in " ".join(line.strip() for line in text[a - 1:b])


def test_the_demos_say_what_their_sources_leave_unclear():
    assert facts_of(demo("purchase-requests"))["questions"] == [
        "Not said what the requester does with it then",
        "Not said what happens if the CFO doesn't approve",
        "What happens if the requester doesn't confirm the delivery within 5 working days?",
    ]
    assert any("Who tells the customer" in q for q in facts_of(demo("refund-thread"))["questions"])
    assert any("old boards" in q for q in facts_of(demo("onboarding-kickoff"))["questions"])


def test_the_purchase_requests_demo():
    facts = facts_of(demo())
    assert len(facts["order"]) == 23 and len(facts["handoffs"]) == 15
    links = facts["links"]
    assert {(links[i]["from"], links[i]["to"]) for i in facts["back"]} == {("edit", "route"),
                                                                         ("corrected", "wait_invoice")}
    assert facts["lane_of"]["cfo_no"] == "cfo"          # a gap without a lane sits with the step before it


def test_the_onboarding_demo_has_two_starts_and_work_at_once():
    facts = facts_of(demo("onboarding-kickoff"))
    assert [s for s in facts["order"] if facts["steps"][s]["kind"] == "start"] == ["signed", "questionnaire"]
    assert [facts["links"][i]["to"] for i in facts["out"]["guide"]] == ["wait_metadata", "training"]


# ---------------------------------------------------------------- checking


def test_a_tiny_process_is_fine():
    problems, warnings, facts = check(tiny())
    assert problems == [] and warnings == []
    assert facts["handoffs"] == [1, 2, 3]


@pytest.mark.parametrize("change, expected", [
    ({"title": ""}, "`title` is what the process is called"),
    ({"colour": "blue"}, "unknown field 'colour'"),
    ({"source": {"kind": "video"}}, "`kind` is one of doc, thread, transcript, text"),
    ({"source": {"path": "x.md"}}, "unknown field 'path'"),
    ({"lanes": []}, "`lanes` lists who does the work"),
    ({"steps": []}, "`steps` lists what happens"),
    ({"links": {}}, "`links` is a list of arrows"),
    ({"unclear": [{"about": "ask"}]}, "say `what` the source leaves unclear"),
    ({"unclear": [{"what": "Who?", "about": "nope"}]}, "there's no step 'nope'"),
    ({"skipped": [{"why": "chat"}]}, "needs the `lines` left out"),
    ({"skipped": [{"lines": 3}]}, "say `why`"),
])
def test_the_top_level_is_checked(change, expected):
    assert any(expected in p for p in problems_of(tiny(**change))), problems_of(tiny(**change))


@pytest.mark.parametrize("lanes, expected", [
    ([{"id": "employee"}, {"id": "manager", "label": "Manager"}], "needs a `label`"),
    ([{"id": "employee", "label": "Employee"}, {"id": "employee", "label": "Boss"}], "the id is used twice"),
    ([{"id": "employee", "label": "Employee"}, {"id": "manager", "label": "employee"}], "another lane is called"),
    ([{"id": "employee", "label": "E" * 41}, {"id": "manager", "label": "Manager"}], "one line of 40"),
    ([{"id": "2nd", "label": "Employee"}], "`id` is a short name"),
    ([{"id": "employee", "label": "Employee"}, {"id": "manager", "label": "Manager"},
      {"id": "hr", "label": "HR"}], "lane hr: no step is in it"),
])
def test_lanes_are_checked(lanes, expected):
    assert any(expected in p for p in problems_of(tiny(lanes=lanes))), problems_of(tiny(lanes=lanes))


def step_change(sid, **fields):
    process = tiny()
    step = next(s for s in process["steps"] if s["id"] == sid)
    step.update(fields)
    for key, value in fields.items():
        if value is None:
            del step[key]
    return process


@pytest.mark.parametrize("sid, fields, expected", [
    ("ask", {"kind": "task"}, "`kind` is one of start, step"),
    ("ask", {"label": ""}, "needs a `label`"),
    ("ask", {"label": "x" * 81}, "keep it to 80 on 3"),
    ("ask", {"label": "one\ntwo\nthree\nfour"}, "keep it to 80 on 3"),
    ("ask", {"lane": "hr"}, "there's no lane 'hr'"),
    ("ask", {"failure": True}, "`failure: true` only goes on an end"),
    ("ask", {"lines": [5, 2]}, "`lines` is a line number or [first, last]"),
    ("ask", {"owner": "Ann"}, "unknown field 'owner'"),
    ("ask", {"id": "has space"}, "`id` is a short name"),
])
def test_steps_are_checked(sid, fields, expected):
    process = step_change(sid, **fields)
    assert any(expected in p for p in problems_of(process)), problems_of(process)


def test_a_process_needs_a_start_and_an_end():
    process = tiny()
    process["steps"][0]["kind"] = "step"
    assert any("no start step" in p for p in problems_of(process))
    process = tiny()
    for step in process["steps"][3:]:
        step["kind"] = "gap"
    assert any("no end step" in p for p in problems_of(process))


@pytest.mark.parametrize("links, expected", [
    ([{"from": "start", "to": "nope"}], "there's no step 'nope'"),
    ([{"from": "start", "to": "ask"}] * 2, "listed twice"),
    ([{"from": "ask", "to": "start"}], "nothing links into a start"),
    ([{"from": "start", "to": "ask", "label": ""}], "a `label` is text"),
    ([{"from": "start", "to": "ask", "label": "x" * 41}], "one line of 40"),
    ([{"from": "start", "to": "ask", "go": 1}], "unknown field 'go'"),
])
def test_links_are_checked(links, expected):
    process = tiny()
    process["links"] = links + process["links"][1:]
    assert any(expected in p for p in problems_of(process)), problems_of(process)


def test_a_decision_needs_two_labelled_answers():
    process = tiny()
    process["links"][3].pop("label")
    assert any("label its links to refused" in p for p in problems_of(process))
    process["links"].pop(3)
    assert any("a decision has two or more links out" in p for p in problems_of(process))


def test_steps_lead_somewhere_and_ends_stop():
    process = tiny()
    process["links"].append({"from": "booked", "to": "ask"})
    assert any("an end is where the process stops" in p for p in problems_of(process))
    process = tiny()
    process["links"] = process["links"][1:]
    assert any("step start: leads nowhere" in p for p in problems_of(process))


def test_a_gap_has_at_most_one_way_on():
    process = tiny()
    process["steps"].append({"id": "gap", "kind": "gap", "label": "Not said"})
    process["links"][3]["to"] = "gap"
    process["links"] += [{"from": "gap", "to": "booked"}, {"from": "gap", "to": "refused"}]
    assert any("a gap has at most one link out" in p for p in problems_of(process))


def test_every_step_is_reached_from_a_start():
    process = tiny()
    process["steps"].append({"id": "lost", "kind": "step", "lane": "manager", "label": "File it"})
    process["links"].append({"from": "lost", "to": "booked"})
    assert any("no start leads to lost" in p for p in problems_of(process))


def test_too_much_is_refused():
    process = tiny()
    process["steps"] += [{"id": f"s{i}", "kind": "step", "lane": "manager", "label": f"Step {i}"} for i in range(60)]
    assert any("more than a map can show readably" in p for p in problems_of(process))
    process = tiny(lanes=[{"id": f"l{i}", "label": f"Lane {i}"} for i in range(16)])
    assert any("16 lanes is more than" in p for p in problems_of(process))


def test_a_step_without_a_lane_goes_in_its_own_lane_and_asks_who():
    process = step_change("ask", lane=None)
    facts = facts_of(process)
    assert facts["lane_of"]["ask"] is None
    assert facts["questions"] == ["Who does this: Ask for leave in the HR tool?"]
    assert '  subgraph lane__unsaid["Not said who"]' in chart(process)


def test_a_decision_without_a_lane_is_a_warning():
    process = step_change("ok", lane=None)
    assert any("belongs in the lane that has the work" in w for w in warnings_of(process))


def test_loops_without_a_way_out_are_a_warning():
    process = tiny()
    process["steps"].insert(2, {"id": "nag", "kind": "step", "lane": "employee", "label": "Remind the manager"})
    process["links"] += [{"from": "ok", "to": "nag", "label": "Not yet"}, {"from": "nag", "to": "nag"}]
    assert any("no end can be reached from nag" in w for w in warnings_of(process))


@pytest.mark.parametrize("label, expected", [
    ("Approve it", "end it with ?"),
    ("Is the amount over the limit set for this team?", "makes a big diamond"),
])
def test_decision_labels_are_looked_at(label, expected):
    assert any(expected in w for w in warnings_of(step_change("ok", label=label)))


def test_answers_out_of_a_step_are_a_warning():
    process = tiny()
    process["links"][1]["label"] = "Yes"
    process["links"].append({"from": "ask", "to": "refused", "label": "No"})
    assert any("make the choice a decision step" in w for w in warnings_of(process))


def test_work_at_once_is_fine():
    process = tiny()
    process["links"].append({"from": "ask", "to": "booked", "label": "A copy"})
    assert warnings_of(process) == []


@pytest.mark.parametrize("label", ["Email ann@acme.example", "Call +44 20 7946 0958"])
def test_contact_details_are_a_warning(label):
    assert any("a board is shared" in w or "phone number" in w for w in warnings_of(step_change("ask", label=label)))


def test_lines_past_the_end_of_the_source_are_refused(tmp_path):
    process, folder = with_source(tmp_path, "one\ntwo\n")
    process["steps"][1]["lines"] = 5
    assert any("line 5 is past the end" in p for p in check(process, folder)[0])


def test_a_source_it_cant_read_is_a_warning(tmp_path):
    process = tiny(source={"file": "missing.md"})
    assert any("can't read missing.md" in w for w in check(process, tmp_path)[1])


def test_lines_that_mention_a_decision_are_listed_until_covered(tmp_path):
    text = ("Leave\n"
            "Ask for leave in the HR tool.\n"
            "If the manager approves it, it's booked.\n"
            "Wait two days before you chase.\n"
            "Otherwise it's refused.\n")
    process, folder = with_source(tmp_path, text)
    process["steps"][1]["lines"] = 2
    warning = next(w for w in check(process, folder)[1] if "mention a decision" in w)
    assert "line 3: If the manager approves it" in warning
    assert "line 4: Wait two days" in warning
    assert "line 5: Otherwise" in warning
    process["steps"][2]["lines"] = 3
    process["links"][3]["lines"] = 5
    process["unclear"] = [{"what": "Who chases?", "lines": 4}]
    assert check(process, folder)[1] == []


def test_no_lines_at_all_is_a_warning(tmp_path):
    process, folder = with_source(tmp_path, "Ask for leave.\n")
    assert any("nothing ties the map to the source" in w for w in check(process, folder)[1])


def test_labels_far_from_the_source_wording_are_listed(tmp_path):
    process, folder = with_source(tmp_path, "Ask for leave in the HR tool.\nThe manager approves it.\n")
    process["steps"][1]["lines"] = 1
    process["steps"][2].update(lines=2, label="Sign-off granted?")
    warning = next(w for w in check(process, folder)[1] if "share no word" in w)
    assert "ok ('Sign-off granted?', line 2)" in warning and "ask" not in warning.split("\n", 1)[1]


def test_numbers_count_as_the_source_wording(tmp_path):
    process, folder = with_source(tmp_path, "Ask for leave.\nAnything above 5,000 EUR goes to the CFO.\n")
    process["steps"][1]["lines"] = 1
    process["steps"][2].update(lines=2, label="Over 5,000?")
    assert check(process, folder)[1] == []


# ---------------------------------------------------------------- building


def test_a_tiny_chart():
    assert chart(tiny()) == [
        "swimlane-beta LR",
        '  subgraph lane_employee["Employee"]',
        '    s_start(["Needs a day off"]):::start',
        '    s_ask["Ask for leave in the HR tool"]:::step',
        '    s_booked(["Leave booked"]):::end',
        '    s_refused(["Leave refused"]):::failure',
        "  end",
        '  subgraph lane_manager["Manager"]',
        '    s_ok{"Approve it?"}:::decision',
        "  end",
        "  s_start --> s_ask",
        '  s_ask -->|"The request"| s_ok',
        '  s_ok -->|"Yes"| s_booked',
        '  s_ok -->|"No"| s_refused',
        "  linkStyle 3 stroke:#e03131",
        "  classDef start fill:#e3cff3,stroke:#730fc3",
        "  classDef step fill:#ffffff,stroke:#b0b8c1",
        "  classDef decision fill:#fff3bf,stroke:#fab005",
        "  classDef end fill:#d3f9d8,stroke:#2f9e44",
        "  classDef failure fill:#ffe3e3,stroke:#e03131",
    ]


def test_each_kind_has_its_shape():
    lines = chart(demo())
    assert '    s_wait_invoice{{"Wait for the supplier\'s invoice"}}:::wait' in lines
    assert '    s_setup[["Set up the supplier in the ERP:<br>supplier onboarding"]]:::subprocess' in lines
    assert '    s_cfo_no["Not said what happens if the CFO doesn\'t approve"]:::gap' in lines
    assert '    s_over_5k{"Over 5,000 EUR?"}:::decision' in lines


def test_ways_back_are_dotted_and_dead_ends_red():
    lines = chart(demo())
    assert '  s_edit -.->|"Submits it again"| s_route' in lines
    assert "  s_corrected -.-> s_wait_invoice" in lines
    edges = [line for line in lines if line.startswith("  s_")]
    red = [i for i, line in enumerate(edges) if line.endswith(("s_after_send_back", "s_cfo_no"))]
    assert f"  linkStyle {','.join(map(str, red))} stroke:#e03131" in lines


def test_labels_are_safe_for_mermaid():
    process = tiny()
    process["lanes"][0]["label"] = 'Ops "night" & co'
    process["steps"][1]["label"] = 'Ask for "leave" <b> #12; [x] {y} | z'
    process["links"][1]["label"] = 'If "ok"'
    lines = chart(process)
    assert '  subgraph lane_employee["Ops #quot;night#quot; &amp; co"]' in lines
    assert '    s_ask["Ask for #quot;leave#quot; &lt;b&gt; #35;12; [x] {y} | z"]:::step' in lines
    assert '  s_ask -->|"If #quot;ok#quot;"| s_ok' in lines


def test_ids_cant_clash_with_mermaid_words():
    process = tiny()
    process["steps"][3]["id"] = "end"
    process["links"][2]["to"] = "end"
    lines = chart(process)
    assert '    s_end(["Leave booked"]):::end' in lines and '  s_ok -->|"Yes"| s_end' in lines


def test_lanes_keep_their_order_and_steps_theirs():
    process = tiny(lanes=[{"id": "manager", "label": "Manager"}, {"id": "employee", "label": "Employee"}])
    lines = chart(process)
    assert lines.index('  subgraph lane_manager["Manager"]') < lines.index('  subgraph lane_employee["Employee"]')


def test_direction_and_lines():
    process = step_change("ask", lines=[3, 4])
    lines = chart(process, direction="top-down", with_lines=True)
    assert lines[0] == "swimlane-beta TB"
    assert '    s_ask["Ask for leave in the HR tool<br>L3-4"]:::step' in lines


def test_the_note_above_says_where_it_comes_from_and_what_is_unclear():
    _, text = procmap.build_chart(facts_of(demo("refund-thread")))
    lines = text.split("\n")
    assert lines[0] == ("**Refunds**, from the #support-ops thread, `docs/examples/process-map/refund-thread.txt`, "
                        "4 December 2026")
    assert lines[1] == "19 steps across 4 lanes, 8 hand-offs between them."
    assert "Orange: a wait" in lines[2] and "Red: it ends without the outcome" in lines[2]
    assert "Dashed blue" not in lines[2] and "dotted arrow" not in lines[2]
    assert lines[3] == "Not said in the source:"
    assert lines[4] == "1. Not said what the Finance lead does with it"


def test_building_leaves_the_contract_alone():
    process = demo()
    before = copy.deepcopy(process)
    procmap.build_chart(facts_of(process))
    procmap.build_sop(facts_of(process))
    assert process == before


# ---------------------------------------------------------------- the SOP


def test_the_sop_numbers_the_steps_in_the_order_they_are_followed():
    sop = procmap.build_sop(facts_of(tiny()), "https://whimsical.com/abc")
    assert sop == "\n".join([
        "Process map: https://whimsical.com/abc",
        "",
        "Who takes part: Employee, Manager.",
        "",
        "## Steps",
        "",
        "1. **Starts** (Employee): Needs a day off.",
        "2. **Employee**: Ask for leave in the HR tool. (The request)",
        "3. **Manager**: Approve it?",
        "   - Yes: step 4.",
        "   - No: go to step 5.",
        "4. **Ends** (Employee): Leave booked.",
        "5. **Ends** (Employee): Leave refused.",
    ]) + "\n"


def test_the_sop_of_the_demo():
    sop = procmap.build_sop(facts_of(demo())).split("\n")
    assert sop[0] == ("Written from the purchase requests SOP, `docs/examples/process-map/purchase-requests.md`, "
                      "reviewed 3 November 2026.")
    assert "5. **Line manager**: Reject it?" in sop
    assert "   - Yes, with the reason: go to step 23." in sop
    assert "18. **Finance**: Ask the supplier for a corrected invoice. Then go back to step 14." in sop
    assert ("19. **Procurement**: Set up the supplier in the ERP: supplier onboarding (a process of its own). "
            "Then go to step 11.") in sop
    assert "20. *Not said what happens if the CFO doesn't approve.*" in sop
    assert sop[-6:] == ["## Not said in the source", "",
                        "- Not said what the requester does with it then",
                        "- Not said what happens if the CFO doesn't approve",
                        "- What happens if the requester doesn't confirm the delivery within 5 working days?", ""]


def test_the_sop_says_what_happens_at_once():
    sop = procmap.build_sop(facts_of(demo("onboarding-kickoff")))
    assert "**Solutions**: Send their IT team the setup guide. Then, at the same time: step" in sop
    assert "**Starts** (Customer): Sends a security questionnaire after the kickoff." in sop


# ---------------------------------------------------------------- the command line


def test_check_prints_the_process():
    out = run_script("check", FIXTURES / "purchase-requests.json").stdout
    assert out.startswith("Purchase requests: 23 steps in 7 lanes, 27 links, 15 hand-offs\n")
    assert "  Finance > Supplier: po > deliver, Purchase order\n" in out
    assert "Back to an earlier step: edit > route, corrected > wait_invoice\n" in out
    assert "Not said in the source (3):\n" in out
    assert out.endswith("OK\n")


def test_check_fails_with_every_problem(tmp_path):
    path = tmp_path / "process.json"
    process = tiny()
    process["steps"][2]["kind"] = "choice"
    process["links"].append({"from": "nope", "to": "ask"})
    path.write_text(json.dumps(process))
    result = run_script("check", path, check=False)
    assert result.returncode != 0
    assert "has 2 problems" in result.stderr and "`kind` is one of" in result.stderr and "'nope'" in result.stderr


def test_check_says_when_the_file_isnt_json(tmp_path):
    path = tmp_path / "process.json"
    path.write_text("{")
    result = run_script("check", path, check=False)
    assert result.returncode != 0 and "not valid JSON" in result.stderr


def test_build_writes_the_chart_and_its_mermaid(tmp_path):
    path = tmp_path / "process.json"
    path.write_text((FIXTURES / "refund-thread.json").read_text())
    out = run_script("build", path).stdout
    data = json.loads((tmp_path / "process.chart.json").read_text())
    assert list(data) == ["mermaid"] and data["mermaid"].startswith("swimlane-beta LR\n")
    assert (tmp_path / "process.mmd").read_text() == data["mermaid"] + "\n"
    assert "Whimsical should report 23 objects (19 steps and 4 lanes) and 19 connectors" in out
    assert "Board title: Refunds process map" in out
    assert "  1. Not said what the Finance lead does with it" in out


def test_sop_writes_the_procedure(tmp_path):
    path = tmp_path / "process.json"
    path.write_text((FIXTURES / "onboarding-kickoff.json").read_text())
    out = run_script("sop", path, "--board-url", "https://whimsical.com/abc").stdout
    sop = (tmp_path / "process.sop.md").read_text()
    assert "Process map: https://whimsical.com/abc" in sop
    assert "Doc title: Enterprise onboarding SOP" in out
