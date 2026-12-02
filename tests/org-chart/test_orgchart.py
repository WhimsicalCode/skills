import json

import orgchart
import pytest
from conftest import ACME_COLUMNS, FIXTURES, run_script, write_csv, write_people

# ---------------------------------------------------------------- import


def import_acme():
    return orgchart.import_people(FIXTURES / "acme.csv", ACME_COLUMNS, ["Employment status=Active"],
                                  "Acme HR export", "2026-12-02")


def test_the_acme_export_imports_whole():
    doc, report = import_acme()
    people = doc["people"]
    assert report["rows"] == 75 and report["people"] == 74 == len(people)
    assert report["left_out"] == {"Employment status is Terminated": 1}
    assert not report["not_found"] and not report["ambiguous"]
    assert all(p["manager"] is None or p["manager"] in people for p in people.values())
    assert sum(p["manager"] is None for p in people.values()) == 1
    assert sum(p.get("type") == "contractor" for p in people.values()) == 2
    assert doc["source"] == {"name": "Acme HR export", "as_of": "2026-12-02"}
    orgchart.check_people(doc)


def test_a_manager_typed_differently_still_matches():
    doc, _ = import_acme()
    vp = next(pid for pid, p in doc["people"].items() if p.get("title") == "VP Engineering")
    managers = [p for p in doc["people"].values() if p.get("title", "").startswith("Engineering Manager")]
    assert managers and all(p["manager"] == vp for p in managers)


def test_ids_are_lower_case_emails(tmp_path):
    path = write_csv(tmp_path, "Name,Email,Manager\nAda Park,Ada.Park@Acme.example,\n"
                               "Ben Ortiz,ben@acme.example,ADA.PARK@acme.example\n")
    doc, report = orgchart.import_people(path, {"name": ["Name"], "id": "Email", "manager": "Manager"})
    assert doc["people"]["ben@acme.example"]["manager"] == "ada.park@acme.example"
    assert report["matched_by_name"] == 0


def test_first_and_last_name_columns_and_last_comma_first_managers(tmp_path):
    path = write_csv(tmp_path, "First,Last,Reports to\nAda,Park,\nBen,Ortiz,\"Park, Ada\"\n")
    doc, _ = orgchart.import_people(path, {"name": ["First", "Last"], "manager": "Reports to"})
    assert doc["people"] == {"ada-park": {"name": "Ada Park", "manager": None},
                             "ben-ortiz": {"name": "Ben Ortiz", "manager": "ada-park"}}


def test_semicolons_and_a_byte_order_mark_are_read(tmp_path):
    path = write_csv(tmp_path, "\ufeffName;Manager\nAda Park;\nBen Ortiz;Ada Park\n")
    doc, _ = orgchart.import_people(path, {"name": ["Name"], "manager": "Manager"})
    assert doc["people"]["ben-ortiz"]["manager"] == "ada-park"


def test_windows_1252_is_read(tmp_path):
    path = write_csv(tmp_path, "Name,Manager\nZoë Park,\nBen Ortiz,Zoë Park\n", encoding="cp1252")
    doc, _ = orgchart.import_people(path, {"name": ["Name"], "manager": "Manager"})
    assert doc["people"]["ben-ortiz"]["manager"] == "zoë-park"


def test_a_manager_who_isnt_there_is_kept_and_reported(tmp_path):
    path = write_csv(tmp_path, "Name,Manager\nAda Park,Wendy Torres\nBen Ortiz,Ada Park\n")
    doc, report = orgchart.import_people(path, {"name": ["Name"], "manager": "Manager"})
    assert report["not_found"] == {"Wendy Torres": ["ada-park"]}
    assert doc["people"]["ada-park"]["manager"] == "Wendy Torres"
    with pytest.raises(SystemExit, match="manager 'Wendy Torres' isn't anyone's id"):
        orgchart.check_people(doc)


def test_a_manager_name_two_people_share_is_reported(tmp_path):
    path = write_csv(tmp_path, "Name,Email,Manager\nSam Lee,sam1@x.example,\nSam Lee,sam2@x.example,\n"
                               "Ben Ortiz,ben@x.example,Sam Lee\n")
    _, report = orgchart.import_people(path, {"name": ["Name"], "id": "Email", "manager": "Manager"})
    assert report["ambiguous"] == {"Sam Lee": {"people": ["sam1@x.example", "sam2@x.example"],
                                               "their_reports": ["ben@x.example"]}}


@pytest.mark.parametrize("csv_text,cols,message", [
    ("Name,Manager\nAda,\n", {"name": ["Full name"], "manager": "Manager"}, "no column 'Full name'.*Name, Manager"),
    ("Name,Email,Manager\nAda,,\n", {"name": ["Name"], "id": "Email", "manager": "Manager"}, "row 2 .* no 'Email'"),
    ("Name,Email,Manager\nAda,a@x,\nAl,A@X,\n", {"name": ["Name"], "id": "Email", "manager": "Manager"},
     "rows 2 and 3 have the same id"),
])
def test_bad_exports_fail_with_a_reason(tmp_path, csv_text, cols, message):
    with pytest.raises(SystemExit, match=message):
        orgchart.import_people(write_csv(tmp_path, csv_text), cols)


def test_import_never_overwrites(tmp_path):
    (tmp_path / "people.json").write_text("{}")
    result = run_script("import", FIXTURES / "acme.csv", "--name", "Employee name", "--manager", "Manager",
                        "--out", "people.json", cwd=tmp_path, check=False)
    assert result.returncode != 0 and "already exists" in result.stderr
    assert (tmp_path / "people.json").read_text() == "{}"


# ---------------------------------------------------------------- check


@pytest.mark.parametrize("people,message", [
    ({"a": {"name": "Ada", "manager": None, "salary": 1}}, "a has salary: take them out"),
    ({"a": {"manager": None}}, "a has no name"),
    ({"a": ("Ada", "a")}, "a is their own manager"),
    ({"a": ("Ada", "zed")}, "manager 'zed' isn't anyone's id"),
    ({"a": {"name": "Ada", "manager": None, "type": "intern"}}, "use employee or contractor"),
    ({"a": {"name": "Ada", "manager": None, "url": "rippling.com/a"}}, "https:// address"),
])
def test_bad_people_fail_with_a_reason(tmp_path, people, message):
    with pytest.raises(SystemExit, match=message):
        orgchart.load_people(write_people(tmp_path, people))


def test_every_problem_is_listed_at_once(tmp_path):
    path = write_people(tmp_path, {"a": {"manager": None}, "b": ("Ben", "zed")})
    with pytest.raises(SystemExit, match="2 problems"):
        orgchart.load_people(path)


def test_a_loop_is_named(tmp_path):
    path = write_people(tmp_path, {"top": ("Ada", None), "a": ("Ben", "c"), "b": ("Cleo", "a"), "c": ("Dev", "b")})
    with pytest.raises(SystemExit, match="a loop: (Ben|Cleo|Dev) -> .* -> .* -> \\1"):
        orgchart.load_people(path)


def test_the_summary(tmp_path):
    doc, _ = import_acme()
    summary = orgchart.Org(doc).summary()
    assert summary["people"] == 74 and summary["levels"] == 5 and len(summary["top"]) == 1
    assert summary["contractors"] == 2 and "note" not in summary
    assert list(summary["departments"])[:2] == ["Engineering", "Sales"]


def test_several_people_at_the_top_are_pointed_out(tmp_path):
    org = orgchart.Org(orgchart.load_people(write_people(tmp_path, {"a": ("Ada", None), "b": ("Ben", None)})))
    assert "2 people report to nobody" in org.summary()["note"]


# ---------------------------------------------------------------- layout


@pytest.fixture
def acme(tmp_path):
    doc, _ = import_acme()
    path = tmp_path / "people.json"
    path.write_text(json.dumps(doc))
    return path


def cards(plan, people):
    return {op["temp_id"]: op for op in plan["calls"][0] if op.get("type") == "shape" and op["temp_id"] in people}


def overlap(a, b):
    return (a["x"] < b["x"] + b["width"] and b["x"] < a["x"] + a["width"]
            and a["y"] < b["y"] + b["height"] and b["y"] < a["y"] + a["height"])


def test_everyone_gets_one_card_and_no_two_overlap(acme):
    people = json.loads(acme.read_text())["people"]
    plan = orgchart.layout(acme)
    placed = cards(plan, people)
    assert set(placed) == set(people)
    boxes = list(placed.values())
    assert not [(a["temp_id"], b["temp_id"]) for i, a in enumerate(boxes) for b in boxes[i + 1:] if overlap(a, b)]
    assert plan["summary"]["people"] == 74 and len(plan["calls"]) == 1 and len(plan["calls"][0]) <= orgchart.MAX_OPS


def test_one_line_from_each_manager_to_each_report(acme):
    people = json.loads(acme.read_text())["people"]
    lines = [(op["from_id"], op["to_id"]) for op in orgchart.layout(acme)["calls"][0] if op.get("type") == "conn"]
    assert sorted(lines) == sorted((p["manager"], pid) for pid, p in people.items() if p["manager"])


def test_reports_stand_below_their_manager_and_a_column_right_of_it(acme):
    people = json.loads(acme.read_text())["people"]
    plan = orgchart.layout(acme)
    placed = cards(plan, people)
    for op in plan["calls"][0]:
        if op.get("type") != "conn":
            continue
        boss, report = placed[op["from_id"]], placed[op["to_id"]]
        assert report["y"] >= boss["y"] + boss["height"]
        if op["to_rel"] == {"rx": 0, "ry": 0.5}:               # a column
            assert report["x"] == boss["x"] + orgchart.INDENT


def test_the_same_people_make_the_same_plan(acme):
    assert orgchart.layout(acme) == orgchart.layout(acme)


def test_depth_leaves_people_off_and_says_how_many(acme):
    people = json.loads(acme.read_text())["people"]
    plan = orgchart.layout(acme, depth=2)
    placed = cards(plan, people)
    assert plan["summary"]["people"] == len(placed) == 7
    assert plan["summary"]["left_off"] == 74 - 7
    more = [op["text"] for op in placed.values() if "more*" in op["text"]]
    assert len(more) == 5 and sum(int(t.split("+")[1].split()[0]) for t in more) == 74 - 7


def test_root_draws_one_part(acme):
    people = json.loads(acme.read_text())["people"]
    cto = next(pid for pid, p in people.items() if p.get("title") == "Chief Technology Officer")
    placed = cards(orgchart.layout(acme, root=cto), people)
    assert len(placed) == 1 + sum(1 for p in people if p != cto and reports_to(people, p, cto))
    assert placed[cto]["y"] == 0


def reports_to(people, pid, boss):
    while people[pid]["manager"]:
        pid = people[pid]["manager"]
        if pid == boss:
            return True
    return False


def test_contractors_are_dashed_and_open_roles_empty(tmp_path):
    path = write_people(tmp_path, {
        "a": {"name": "Ada", "manager": None, "department": "Eng"},
        "b": {"name": "Ben", "manager": "a", "department": "Eng", "type": "contractor"},
        "c": {"name": "Open role", "title": "Staff Engineer", "manager": "a", "department": "Eng", "vacant": True},
    })
    plan = orgchart.layout(path)
    placed = {op["temp_id"]: op for op in plan["calls"][0] if op.get("temp_id") in ("a", "b", "c")}
    assert (placed["a"]["color"], placed["a"]["deco"]) == ("blue", "fill")
    assert (placed["b"]["color"], placed["b"]["deco"]) == ("blue", "dashes")
    assert (placed["c"]["color"], placed["c"]["deco"]) == ("none", "dashes")
    labels = [op["text"] for op in plan["calls"][0] if op.get("temp_id", "").endswith("-label")]
    assert labels == ["Eng", "Contractor", "Open role"]


def test_the_key_credits_the_source(acme):
    title = orgchart.layout(acme)["calls"][0][0]
    assert title["text"] == "From Acme HR export · as of 2026-12-02 · 74 people"


def test_departments_past_the_palette_share_other(tmp_path):
    people = {"top": {"name": "Ada", "manager": None, "department": "D0"}}
    for i in range(1, 10):
        people[f"p{i}"] = {"name": f"P{i}", "manager": "top", "department": f"D{i}"}
    plan = orgchart.layout(write_people(tmp_path, people))
    labels = [op["text"] for op in plan["calls"][0] if op.get("temp_id", "").endswith("-label")]
    assert len(labels) == len(orgchart.PALETTE) + 1 and labels[-1] == "Other"


def test_a_chart_too_big_for_one_call_says_what_to_do(tmp_path):
    people = {"top": ("Ada", None)}
    people.update({f"m{i}": (f"M{i}", "top") for i in range(10)})
    people.update({f"p{i}": (f"P{i}", f"m{i % 10}") for i in range(300)})
    with pytest.raises(SystemExit, match="--root .* --depth"):
        orgchart.layout(write_people(tmp_path, people))


def test_the_command_line_writes_the_plan(acme, tmp_path):
    result = run_script("layout", acme, "--depth", "3", "--out", "plan.json", cwd=tmp_path)
    assert json.loads(result.stdout)["people"] == 22
    assert len(json.loads((tmp_path / "plan.json").read_text())["calls"][0]) > 22


def test_the_command_line_makes_the_folders_it_writes_to(tmp_path):
    run_script("import", FIXTURES / "acme.csv", "--name", "Employee name", "--id", "Work email", "--manager",
               "Manager", "--out", "org-charts/acme/people.json", cwd=tmp_path)
    run_script("layout", "org-charts/acme/people.json", "--out", "org-charts/acme/plan.json", cwd=tmp_path)
    assert (tmp_path / "org-charts" / "acme" / "plan.json").exists()


def test_no_date_unless_one_is_given(tmp_path):
    doc, _ = orgchart.import_people(write_csv(tmp_path, "Name,Manager\nAda Park,\n"),
                                    {"name": ["Name"], "manager": "Manager"})
    assert doc["source"] == {"name": "export.csv"}
    path = tmp_path / "people.json"
    path.write_text(json.dumps(doc))
    assert orgchart.layout(path)["calls"][0][0]["text"] == "From export.csv · 1 person"


# ---------------------------------------------------------------- photos


def photo_people(tmp_path, photos=("a", "b")):
    people = {
        "a": {"name": "Ada Park", "manager": None, "department": "Eng"},
        "b": {"name": "Ben Ortiz", "title": "Senior Software Engineer, Payments", "manager": "a", "department": "Eng"},
        "c": {"name": "Cleo Sato", "manager": "a", "department": "Eng"},
        "d": {"name": "Open role", "manager": "a", "department": "Eng", "vacant": True},
    }
    for pid in photos:
        people[pid]["photo"] = f"https://photos.example/{pid}.png"
    return write_people(tmp_path, people)


def test_without_photos_nothing_changes(tmp_path):
    plan = orgchart.layout(photo_people(tmp_path, photos=()))
    assert len(plan["calls"]) == 1
    assert all(op.get("type") != "image" and op.get("deco") != "outline" for op in plan["calls"][0])


def test_with_photos_every_card_has_its_text_beside_the_photo(tmp_path):
    plan = orgchart.layout(photo_people(tmp_path))
    cards = {op["temp_id"]: op for op in plan["calls"][0] if op.get("type") == "shape" and op["temp_id"] in "abcd"}
    texts = {op["temp_id"]: op for op in plan["calls"][0] if op.get("temp_id", "").endswith("-text")}
    assert set(texts) == {"a-text", "b-text", "c-text", "d-text"}
    for pid, card in cards.items():
        assert card["text"] == "" and card["height"] == orgchart.PHOTO_CARD_H
        text = texts[f"{pid}-text"]
        assert text["x"] >= card["x"] + orgchart.PHOTO_PAD + orgchart.PHOTO
        assert text["x"] + text["width"] <= card["x"] + card["width"]
    assert texts["b-text"]["text"] == "**Ben Ortiz**\nSenior Software Engineer, Payments"
    assert cards["a"]["deco"] == "outline" and cards["d"]["deco"] == "dashes"


def test_every_card_gets_initials_under_its_photo(tmp_path):
    plan = orgchart.layout(photo_people(tmp_path))
    chart, circles, *photo_calls = plan["calls"]
    assert sorted(op["text"] for op in circles) == ["", "AP", "BO", "CS"]       # an open role's is empty
    images = [op for call in photo_calls for op in call]
    assert [op["url"] for op in images] == ["https://photos.example/a.png", "https://photos.example/b.png"]
    by_place = {(op["x"], op["y"]) for op in circles}
    assert all((op["x"], op["y"]) in by_place and op["width"] == orgchart.PHOTO for op in images)
    assert plan["summary"]["expect"]["attachment"] == 2 and len(plan["calls"]) == 3
    assert [c.split(",")[0] for c in plan["summary"]["calls"]] == \
        ["0: the chart: key", "1: initials circles", "2: photos"]


def test_photos_go_ten_a_call(tmp_path):
    people = {"top": {"name": "Ada", "manager": None, "photo": "https://photos.example/top.png"}}
    people.update({f"p{i}": {"name": f"P{i}", "manager": "top", "photo": f"https://photos.example/{i}.png"}
                   for i in range(24)})
    plan = orgchart.layout(write_people(tmp_path, people))
    assert [len(c) for c in plan["calls"][1:]] == [25, 10, 10, 5]
    assert all(op["type"] == "image" for call in plan["calls"][2:] for op in call)


def test_a_photo_must_be_an_https_address(tmp_path):
    path = write_people(tmp_path, {"a": {"name": "Ada", "manager": None, "photo": "file:///me.png"}})
    with pytest.raises(SystemExit, match="photo 'file:///me.png'"):
        orgchart.load_people(path)


def test_initials():
    assert [orgchart.initials(n) for n in ("Ada Park", "Mary-Jane van der Berg", "Cher", "李 小龙")] == \
        ["AP", "MB", "C", "李小"]


def test_import_reads_a_photo_column(tmp_path):
    path = write_csv(tmp_path, "Name,Manager,Photo\nAda Park,,https://photos.example/ada.png\nBen Ortiz,Ada Park,\n")
    doc, _ = orgchart.import_people(path, {"name": ["Name"], "manager": "Manager", "photo": "Photo"})
    assert doc["people"]["ada-park"]["photo"] == "https://photos.example/ada.png"
    assert "photo" not in doc["people"]["ben-ortiz"]


def test_the_acme_export_has_a_photo_for_most_people_and_each_is_in_the_repo():
    cols = dict(ACME_COLUMNS, photo="Photo")
    doc, _ = orgchart.import_people(FIXTURES / "acme.csv", cols, ["Employment status=Active"])
    photos = [p["photo"] for p in doc["people"].values() if "photo" in p]
    assert 60 < len(photos) < len(doc["people"])          # a few left without, to show their initials
    avatars = FIXTURES.parents[2] / "docs" / "examples" / "org-chart" / "avatars"
    assert all((avatars / url.rsplit("/", 1)[1]).is_file() for url in photos)


# ---------------------------------------------------------------- columns, calls and counts


def test_columns_shows_few_values_and_hides_many(tmp_path):
    path = write_csv(tmp_path, "Name,Status,Salary\nAda Park,Active,100\nBen Ortiz,Active,90\nCleo Sato,Left,80\n")
    cols = orgchart.columns(path)["columns"]
    assert cols["Status"] == {"filled": 3, "values": {"Active": 2, "Left": 1}}
    assert orgchart.columns(FIXTURES / "acme.csv")["columns"]["Employee name"] == {"filled": 75, "different": 75}
    assert "values" not in orgchart.columns(FIXTURES / "acme.csv")["columns"]["Work email"]


def test_the_expected_counts_match_the_calls(acme):
    doc = json.loads(acme.read_text())
    for pid, p in doc["people"].items():
        if len(pid) % 3:
            p["photo"] = f"https://photos.example/{len(pid)}.png"
    acme.write_text(json.dumps(doc))
    plan = orgchart.layout(acme)
    ops = [op for call in plan["calls"] for op in call]
    expect = plan["summary"]["expect"]
    assert expect["connector"] == 73 == sum(op.get("type") == "conn" for op in ops)
    assert expect["attachment"] == sum(1 for p in doc["people"].values() if p.get("photo"))
    assert expect["shape"] == sum(op.get("type") == "shape" for op in ops)
    assert expect["text"] == sum(op.get("type") == "text" for op in ops)


def test_call_prints_one_call_as_it_is(acme, tmp_path):
    run_script("layout", acme, "--out", "plan.json", cwd=tmp_path)
    plan = json.loads((tmp_path / "plan.json").read_text())
    printed = run_script("call", "plan.json", "0", cwd=tmp_path).stdout
    assert json.loads(printed) == plan["calls"][0] and "\n" not in printed.strip()
    bad = run_script("call", "plan.json", "5", cwd=tmp_path, check=False)
    assert bad.returncode != 0 and "calls 0 to 0" in bad.stderr


def test_call_prints_several_calls_one_a_line(tmp_path):
    people = {"top": {"name": "Ada", "manager": None, "photo": "https://photos.example/top.png"}}
    people.update({f"p{i}": {"name": f"P{i}", "manager": "top", "photo": f"https://photos.example/{i}.png"}
                   for i in range(14)})
    run_script("layout", write_people(tmp_path, people), "--out", "plan.json", cwd=tmp_path)
    plan = json.loads((tmp_path / "plan.json").read_text())
    lines = run_script("call", "plan.json", "2", "3", cwd=tmp_path).stdout.strip().split("\n")
    assert [json.loads(line) for line in lines] == plan["calls"][2:4]
