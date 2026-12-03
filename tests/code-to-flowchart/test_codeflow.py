import ast
import json

import codeflow
import pytest
from conftest import DEMO, FIXTURES, ROOT, demo_flow, run_script, tiny_flow


def check(flow, folder=ROOT):
    return codeflow.check_flow(flow, folder)


def problems_of(flow):
    return check(flow)[0]


def warnings_of(flow):
    return check(flow)[1]


# ---------------------------------------------------------------- the demo


def test_the_demo_parses():
    ast.parse(DEMO.read_text())


@pytest.mark.parametrize("name", ["place_order", "price_order"])
def test_the_demo_flows_check_clean(name):
    problems, warnings, _ = check(demo_flow(name), FIXTURES)
    assert problems == [] and warnings == []


def test_the_demo_finds_the_happy_path_and_the_loops():
    _, _, facts = check(demo_flow(), FIXTURES)
    assert facts["main"][0] == "start" and facts["main"][-1] == "placed"
    assert {"items", "anything", "price", "attempts", "charge", "save"} <= set(facts["main"])
    assert not {"raise_empty", "refuse_blocked", "trim", "wait"} & set(facts["main"])
    back = {(facts["links"][i]["from"], facts["links"][i]["to"]) for i in facts["back"]}
    assert back == {("sold_out", "items"), ("add", "items"), ("wait", "attempts")}


def test_the_demo_charts_every_branch_of_the_code():
    flow = demo_flow()
    flow["links"] = [{k: v for k, v in link.items() if k != "lines"} for link in flow["links"]]
    flow["skipped"] = []
    [warning] = check(flow, FIXTURES)[1]
    for line in (75, 87, 89, 93, 100, 101, 104):
        assert f"line {line}:" in warning
    assert "7 branches" in warning


# ---------------------------------------------------------------- check


def test_a_tiny_flow_is_fine():
    assert check(tiny_flow())[:2] == ([], [])


@pytest.mark.parametrize("change, expected", [
    ({"steps": []}, "`steps` is a list"),
    ({"extra": 1}, "unknown field 'extra'"),
    ({"direction": "left-right"}, "unknown field 'direction'"),
])
def test_the_top_level_is_checked(change, expected):
    assert any(expected in p for p in problems_of(tiny_flow(**change)))


def edit_step(chart, sid, **fields):
    for step in chart["steps"]:
        if step["id"] == sid:
            step.update(fields)
    return chart


@pytest.mark.parametrize("fields, expected", [
    ({"kind": "process"}, "`kind` is one of"),
    ({"label": ""}, "needs a `label`"),
    ({"label": "x" * 81}, "keep it to 80"),
    ({"label": "a\nb\nc\nd"}, "keep it to 80 on 3"),
    ({"colour": "red"}, "unknown field 'colour'"),
    ({"lines": [9, 3]}, "first <= last"),
    ({"failure": True}, "`failure: true` only goes on an end"),
    ({"flow": "other.json"}, "`flow` only goes on a call"),
])
def test_a_step_is_checked(fields, expected):
    flow = edit_step(tiny_flow(), "old", **fields)
    assert any(expected in p for p in problems_of(flow)), problems_of(flow)


def test_ids_are_unique_and_simple():
    flow = tiny_flow()
    flow["steps"].append({"id": "old", "kind": "step", "label": "Again"})
    flow["steps"].append({"id": "two words", "kind": "step", "label": "Bad id"})
    problems = problems_of(flow)
    assert any("used twice" in p for p in problems) and any("letters, digits" in p for p in problems)


def test_one_start_and_some_end():
    flow = tiny_flow()
    flow["steps"].append({"id": "start2", "kind": "start", "label": "Again"})
    assert any("2 start steps" in p for p in problems_of(flow))
    flow = tiny_flow()
    for step in flow["steps"][2:]:
        step["kind"] = "step"
    assert any("no end or error" in p for p in problems_of(flow))


def test_links_name_real_steps_once():
    flow = tiny_flow()
    flow["links"] += [{"from": "old", "to": "nowhere", "label": "Maybe"}, {"from": "start", "to": "old"}]
    problems = problems_of(flow)
    assert any("no step 'nowhere'" in p for p in problems) and any("listed twice" in p for p in problems)


def test_nothing_links_back_to_the_start():
    flow = tiny_flow()
    flow["links"][1] = {"from": "old", "to": "start", "label": "Yes"}
    assert any("nothing links back to the start" in p for p in problems_of(flow))


def test_decisions_have_labelled_branches():
    flow = tiny_flow()
    del flow["links"][2]["label"]
    assert any("label its links to no" in p for p in problems_of(flow))
    flow = tiny_flow()
    flow["links"].pop()
    assert any("two or more links out" in p for p in problems_of(flow))


def test_a_plain_step_has_one_way_out_and_an_end_none():
    flow = tiny_flow()
    flow["links"].append({"from": "start", "to": "yes"})
    flow["links"].append({"from": "yes", "to": "no"})
    problems = problems_of(flow)
    assert any("a start has one link out, not 2" in p for p in problems)
    assert any("an end step is where the function stops" in p for p in problems)


def test_a_loop_has_one_or_two_ways_out_labelled():
    flow = tiny_flow(steps=[
        {"id": "start", "kind": "start", "label": "f(xs)"},
        {"id": "each", "kind": "loop", "label": "For each x"},
        {"id": "work", "kind": "step", "label": "Use it"},
        {"id": "done", "kind": "end", "label": "Return"},
    ], links=[
        {"from": "start", "to": "each"},
        {"from": "each", "to": "work"},
        {"from": "each", "to": "done"},
        {"from": "work", "to": "each"},
    ])
    assert any("label its two links" in p for p in problems_of(flow))
    flow["links"][1]["label"], flow["links"][2]["label"] = "Next", "Done"
    problems, warnings, facts = check(flow)
    assert problems == [] and warnings == []
    assert facts["main"] == ["start", "each", "work", "done"]


def test_every_step_is_reached():
    flow = tiny_flow()
    flow["steps"].append({"id": "orphan", "kind": "end", "label": "Never"})
    assert any("doesn't lead to orphan" in p for p in problems_of(flow))


def test_steps_that_never_reach_an_end_are_flagged():
    flow = tiny_flow(steps=[
        {"id": "start", "kind": "start", "label": "serve()"},
        {"id": "up", "kind": "decision", "label": "Config ok?"},
        {"id": "bad", "kind": "error", "label": "Raise ConfigError"},
        {"id": "forever", "kind": "loop", "label": "Forever"},
        {"id": "handle", "kind": "step", "label": "Handle a request"},
    ], links=[
        {"from": "start", "to": "up"},
        {"from": "up", "to": "forever", "label": "Yes"},
        {"from": "up", "to": "bad", "label": "No"},
        {"from": "forever", "to": "handle"},
        {"from": "handle", "to": "forever"},
    ])
    problems, warnings, _ = check(flow)
    assert problems == []
    assert any("no end or error can be reached from forever, handle" in w for w in warnings)


def test_groups_nest_or_stay_apart():
    flow = tiny_flow(groups=[{"id": "a", "label": "A", "steps": ["start", "old"]},
                             {"id": "b", "label": "B", "steps": ["old", "yes"]}])
    assert any("neither holds the other" in p for p in problems_of(flow))
    flow["groups"][1]["steps"] = ["old"]
    assert problems_of(flow) == []
    flow["groups"].append({"id": "old", "label": "Clash", "steps": ["yes"]})
    assert any("no step or other group has" in p for p in problems_of(flow))


def test_too_many_steps():
    steps = [{"id": "start", "kind": "start", "label": "f()"}]
    steps += [{"id": f"s{i}", "kind": "step", "label": f"Step {i}"} for i in range(85)]
    steps.append({"id": "end", "kind": "end", "label": "Return"})
    ids = [s["id"] for s in steps]
    flow = tiny_flow(steps=steps, links=[{"from": a, "to": b} for a, b in zip(ids, ids[1:])])
    assert any("80 at most" in p for p in problems_of(flow))
    flow["steps"] = steps[:45] + [steps[-1]]
    ids = [s["id"] for s in flow["steps"]]
    flow["links"] = [{"from": a, "to": b} for a, b in zip(ids, ids[1:])]
    assert any("a lot to read" in w for w in warnings_of(flow))


def test_labels_that_read_like_code():
    flow = edit_step(tiny_flow(), "old", label="age >= 18 && verified")
    assert any("reads like code" in w for w in warnings_of(flow))
    flow = edit_step(tiny_flow(), "start", label="is_adult(age) => bool")
    assert warnings_of(flow) == []


def test_a_long_question():
    flow = edit_step(tiny_flow(), "old", label="Is the person old enough to buy this in their country?")
    assert any("big diamond" in w for w in warnings_of(flow))


# ---------------------------------------------------------------- coverage


def source_flow(tmp_path, code, **changes):
    (tmp_path / "f.js").write_text(code)
    return tiny_flow(source={"file": str(tmp_path / "f.js"), "lines": [1, len(code.splitlines())]}, **changes)


JS = """function isAdult(age) {
  // if this is old code, return early
  if (age >= 18) {
    return true;
  } else {
    return false;
  }
}
"""


def test_branches_left_out_are_listed(tmp_path):
    [warning] = warnings_of(source_flow(tmp_path, JS))
    assert "3 branches" in warning
    assert "line 3: if (age >= 18) {" in warning and "line 4: return true;" in warning
    assert "line 6: return false;" in warning
    assert "line 2" not in warning and "line 5" not in warning      # a comment; else alone


def test_branches_covered_by_steps_links_and_skips(tmp_path):
    flow = source_flow(tmp_path, JS)
    edit_step(flow, "old", lines=3)
    edit_step(flow, "yes", lines=4)
    flow["links"][2]["lines"] = [5, 6]
    assert warnings_of(flow) == []
    edit_step(flow, "yes", lines=None)
    flow["skipped"] = [{"lines": 4, "why": "the same as the default"}]
    assert warnings_of(flow) == []


def test_steps_stay_inside_the_source(tmp_path):
    flow = edit_step(source_flow(tmp_path, JS), "old", lines=[3, 12])
    assert any("outside the source's 1 to 8" in p for p in problems_of(flow))


def test_a_source_that_cant_be_read(tmp_path):
    flow = tiny_flow(source={"file": "nowhere.py", "lines": [1, 4]})
    assert any("can't read nowhere.py" in w for w in warnings_of(flow))
    flow = source_flow(tmp_path, JS)
    flow["source"]["lines"] = [1, 99]
    assert any("has 8 lines" in w for w in warnings_of(flow))


@pytest.mark.parametrize("line", ["} else if (x) {", "elif x:", "case 'a':", "default:", "except KeyError:",
                                  "} catch (e) {", "throw new Error()", "raise", "while (true) {", "for x in y:",
                                  "match x:", "when 1 then", "guard let x else {", "yield item", "break;"])
def test_branch_words(line):
    assert codeflow.BRANCH.match("    " + line)


@pytest.mark.parametrize("line", ["else:", "} else {", "try:", "finally:", "x = format(y)", "returned = 1",
                                  "iffy()", "for_each(xs)"])
def test_not_branch_words(line):
    assert not codeflow.BRANCH.match("    " + line)


# ---------------------------------------------------------------- build


def build(flow, **kw):
    _, _, facts = check(flow, FIXTURES)
    return codeflow.build_chart(flow, facts, **kw)


def test_the_demo_builds_what_whimsical_takes():
    data, _ = build(demo_flow())
    assert data["direction"] == "left-right"
    assert len(data["nodes"]) == 34 and len(data["edges"]) == 38
    shapes = {"rect", "diamond", "ellipse", "pill", "hexagon", "cylinder", "parallelogram"}
    colors = {"blue", "red", "green", "orange", "purple", "yellow", "silver", "none"}
    for node in data["nodes"]:
        assert set(node) in ({"id", "label", "shape", "color", "deco"}, {"id", "label", "shape"})
        assert node["shape"] in shapes
        assert node.get("color", "blue") in colors - {"none"}
        assert node.get("deco", "fill") in {"fill", "outline", "dashes"}
    ids = {n["id"] for n in data["nodes"]}
    for edge in data["edges"]:
        assert edge["from"] in ids and edge["to"] in ids
        assert set(edge) <= {"from", "to", "label", "style", "color", "bg_deco"}
    assert {g["id"]: len(g["nodes"]) for g in data["groups"]} == {"stock_check": 6, "retry": 5}
    json.dumps(data)


def test_the_main_path_comes_first():
    data, _ = build(demo_flow())
    _, _, facts = check(demo_flow(), FIXTURES)
    main = facts["main"]
    assert [n["id"] for n in data["nodes"][:len(main)]] == main
    links = {(e["from"], e["to"]) for e in data["edges"]}
    on_main = [pair for pair in zip(main, main[1:]) if pair in links]
    assert ("add", "anything") not in links and len(on_main) == len(main) - 2      # out of the loop, from its head
    assert [(e["from"], e["to"]) for e in data["edges"][:len(on_main)]] == on_main


def test_each_kind_has_its_look():
    data, _ = build(demo_flow())
    look = {n["id"]: (n["shape"], n.get("color"), n.get("deco")) for n in data["nodes"]}
    assert look["start"] == ("pill", "purple", "fill")
    assert look["empty"] == ("diamond", "yellow", "fill")
    assert look["items"] == ("hexagon", "orange", "outline")
    assert look["price"] == ("rect", "blue", "dashes")
    assert look["stock"] == ("parallelogram", "blue", "outline")
    assert look["placed"] == ("pill", "green", "fill")
    assert look["refuse_blocked"] == ("pill", "red", "outline")
    assert look["raise_empty"] == ("pill", "red", "fill")
    assert look["draft"] == ("rect", None, None)        # Whimsical's default; `none` has no border


def test_loops_go_back_dotted_and_errors_are_red():
    data, _ = build(demo_flow())
    edges = {(e["from"], e["to"]): e for e in data["edges"]}
    assert edges[("wait", "attempts")]["style"] == "dotted-arrow"
    assert edges[("wait", "attempts")]["color"] == "orange"
    assert edges[("empty", "raise_empty")]["color"] == "red"
    assert edges[("release_declined", "refuse_declined")]["color"] == "red"
    assert "color" not in edges[("email", "placed")]
    assert edges[("empty", "blocked")] == {"from": "empty", "to": "blocked", "label": "No", "bg_deco": "white"}


def test_line_numbers_on_request():
    data, _ = build(demo_flow(), with_lines=True)
    labels = {n["id"]: n["label"] for n in data["nodes"]}
    assert labels["trim"] == "Order what's left\nand note it\nL77-78"
    assert labels["empty"] == "Cart empty?\nL64"
    assert labels["result"] == "Did it go through?"


def test_the_note_credits_the_code_and_keys_what_is_used():
    _, text = build(demo_flow())
    first, key = text.split("\n")
    assert first == "**place_order()**, from `docs/examples/code-to-flowchart/checkout.py`, lines 62 to 113"
    assert key.startswith("Pink: where it starts. Yellow: a decision.") and "Red:" in key
    _, text = build(tiny_flow(source={"symbol": "isAdult", "commit": "4f2a9c1", "url": "https://example.com/f"}))
    assert text.split("\n") == ["**isAdult**, from at commit 4f2a9c1", text.split("\n")[1], "https://example.com/f"]
    assert "Orange" not in text and "Red:" in text


# ---------------------------------------------------------------- command line


def test_check_from_the_command_line():
    out = run_script("check", FIXTURES / "place_order.json").stdout
    assert "place_order: 34 steps, 38 links, 2 groups" in out
    assert "Back to a loop: sold_out > items, add > items, wait > attempts" in out
    assert "Skipped: line 68, logging" in out and out.rstrip().endswith("OK")


def test_build_from_the_command_line(tmp_path):
    out = run_script("build", FIXTURES / "price_order.json", "--out", tmp_path / "chart.json").stdout
    data = json.loads((tmp_path / "chart.json").read_text())
    assert len(data["nodes"]) == 9 and "Board title: price_order flowchart" in out
    assert "Text above the chart:\n  **price_order()**" in out


def test_build_writes_next_to_the_flow_by_default(tmp_path):
    path = tmp_path / "is_adult.json"
    path.write_text(json.dumps(tiny_flow()))
    run_script("build", path)
    assert (tmp_path / "is_adult.chart.json").is_file()


def test_problems_stop_it_with_what_to_do(tmp_path):
    path = tmp_path / "flow.json"
    path.write_text(json.dumps(tiny_flow(links=[])))
    result = run_script("check", path, check=False)
    assert result.returncode == 1
    assert "problems; fix them and check again" in result.stderr and "leads nowhere" in result.stderr
    path.write_text("{not json")
    assert "not valid JSON" in run_script("build", path, check=False).stderr


def test_script_runs_on_python_3_9():
    # Users run it with whatever python3 they have; macOS ships 3.9. Check the syntax against it.
    from conftest import SCRIPT
    ast.parse(SCRIPT.read_text(), feature_version=(3, 9))


def test_top_down_on_request(tmp_path):
    data, _ = build(demo_flow(), direction="top-down")
    assert data["direction"] == "top-down"
    out = run_script("build", FIXTURES / "price_order.json", "--direction", "top-down",
                     "--out", tmp_path / "chart.json").stdout
    assert json.loads((tmp_path / "chart.json").read_text())["direction"] == "top-down" and "top-down" in out
    assert run_script("build", FIXTURES / "price_order.json", "--direction", "sideways", check=False).returncode == 2
