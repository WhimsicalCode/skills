import base64
import io
import json
import re

import docsdiagram
import pytest
from conftest import EXAMPLE, FIXTURES, ROOT, SPEC_FORMAT, png, run_script, tiny_spec, write_spec


def problems_of(spec):
    return docsdiagram.check_spec(spec)[0]


def blocks_of(path):
    return [(b["start"], b["kind"]) for b in docsdiagram.find([path])]


# ---------------------------------------------------------------- find


def test_find_tells_diagrams_from_other_blocks():
    found = {start: kind for start, kind in blocks_of(FIXTURES / "docs.md")}
    assert found == {18: "ascii", 27: "ascii", 36: "mermaid", 43: "tree", 57: "ascii"}


def test_find_on_the_example():
    assert blocks_of(EXAMPLE) == [(6, "ascii"), (28, "tree")]


def test_find_gives_each_block_a_stable_id():
    first = docsdiagram.find([FIXTURES / "docs.md"])
    again = docsdiagram.find([FIXTURES / "docs.md"])
    assert [b["id"] for b in first] == [b["id"] for b in again]
    assert len({b["id"] for b in first}) == len(first)


def test_find_skips_an_unclosed_fence_and_dependency_folders(tmp_path):
    (tmp_path / "open.md").write_text("```text\na --> b\nc --> d\n")
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "x.md").write_text("```\na --> b\nc --> d\n```\n")
    assert docsdiagram.find([tmp_path]) == []


def test_find_on_the_guides_finds_no_diagram_left():
    # The guides' "How it works" diagrams are images now; the only diagram-like blocks left are
    # the example's, kept to try the skill on.
    left = [b for b in docsdiagram.find([ROOT / "docs"]) if b["kind"] == "ascii"]
    assert [file_name(b["doc"]) for b in left] == ["architecture.md"]


def file_name(path):
    return path.replace("\\", "/").rsplit("/", 1)[-1]


# ---------------------------------------------------------------- the spec


def test_a_tiny_spec_is_fine():
    assert docsdiagram.check_spec(tiny_spec())[:2] == ([], [])


def test_the_examples_in_the_spec_format_check_clean():
    examples = re.findall(r"```json\n(.*?)```", SPEC_FORMAT.read_text(), re.S)
    assert len(examples) == 3
    for example in examples:
        assert docsdiagram.check_spec(json.loads(example))[0] == []


def test_the_repositorys_own_diagrams_check_clean():
    specs = docsdiagram.spec_files([ROOT / "docs"])
    assert len(specs) >= 6
    for spec in specs:
        assert docsdiagram.check_spec(docsdiagram.load_spec(spec))[0] == [], spec


@pytest.mark.parametrize("change, expected", [
    ({"title": ""}, "needs a title"),
    ({"type": "gantt"}, "isn't one of flowchart"),
    ({"nodes": []}, "needs a list of nodes"),
    ({"colors": {"primary": "pink"}}, "isn't one of"),
    ({"direction": "diagonal"}, "isn't one of left-right"),
    ({"extra": 1}, "unknown field extra"),
])
def test_spec_problems(change, expected):
    assert any(expected in p for p in problems_of(tiny_spec(**change)))


def test_node_and_edge_problems():
    spec = tiny_spec()
    spec["nodes"] += [
        {"id": "worker", "kind": "step", "label": "Twice"},
        {"id": "lonely", "kind": "step", "label": "Nothing links here"},
        {"id": "odd", "kind": "box", "label": "x"},
        {"id": "dash", "kind": "step", "label": "One — two"},
        {"id": "long", "kind": "step", "label": "x" * 81},
    ]
    spec["edges"] += [{"from": "worker", "to": "nowhere"}, {"from": "job", "to": "job"},
                      {"from": "odd", "to": "dash"}, {"from": "dash", "to": "long"}]
    found = "\n".join(problems_of(spec))
    for expected in ["'worker' is used twice", "lonely: nothing links", "kind 'box'", "no em-dashes",
                     "81 characters", "'nowhere' is no node's id", "from job to itself"]:
        assert expected in found


def test_a_decision_needs_labelled_answers():
    spec = tiny_spec()
    del spec["edges"][3]["label"]
    assert any("label each edge out of a decision" in p for p in problems_of(spec))
    spec["edges"] = spec["edges"][:3]
    assert any("two or more edges out" in p for p in problems_of(spec))


def test_too_many_nodes():
    nodes = [{"id": f"n{i}", "kind": "step", "label": f"Step {i}"} for i in range(31)]
    edges = [{"from": f"n{i}", "to": f"n{i + 1}"} for i in range(30)]
    assert any("too many for a doc" in p for p in problems_of(tiny_spec(nodes=nodes, edges=edges)))
    nodes, edges = nodes[:16], edges[:15]
    problems, warnings, _ = docsdiagram.check_spec(tiny_spec(nodes=nodes, edges=edges))
    assert problems == [] and any("16 nodes" in w for w in warnings)


def chain(n):
    nodes = [{"id": f"n{i}", "kind": "step", "label": f"Step {i}"} for i in range(n)]
    return tiny_spec(nodes=nodes, edges=[{"from": f"n{i}", "to": f"n{i + 1}"} for i in range(n - 1)])


@pytest.mark.parametrize("n, direction", [(2, "left-right"), (6, "left-right"), (7, "top-down")])
def test_the_direction_follows_the_longest_row(n, direction):
    assert docsdiagram.check_spec(chain(n))[2]["direction"] == direction


def test_a_loop_doesnt_count_twice():
    spec = chain(4)
    spec["edges"].append({"from": "n3", "to": "n0"})
    facts = docsdiagram.check_spec(spec)[2]
    assert facts["longest"] == 4 and facts["direction"] == "left-right"


def test_a_long_row_left_to_right_is_warned_about():
    _, warnings, _ = docsdiagram.check_spec({**chain(9), "direction": "left-right"})
    assert any("9 nodes in a row" in w for w in warnings)


def test_sequence_and_mindmap_specs():
    sequence = {"title": "t", "type": "sequence", "diagram": "A -> B: hi"}
    mindmap = {"title": "t", "type": "mindmap", "markdown": "# Root\n## Child"}
    assert problems_of(sequence) == [] and problems_of(mindmap) == []
    assert problems_of({"title": "t", "type": "sequence", "diagram": "nothing"})
    assert problems_of({**mindmap, "nodes": []})


# ---------------------------------------------------------------- build


def built(spec):
    problems, _, facts = docsdiagram.check_spec(spec)
    assert problems == []
    return docsdiagram.build_chart(spec, facts)


def test_build_gives_each_kind_its_shape_and_colour():
    kind, data, recolor = built(tiny_spec())
    assert kind == "flowchart" and data["direction"] == "left-right"
    shapes = {n["id"]: (n["shape"], n["color"], n["deco"]) for n in data["nodes"]}
    assert shapes["job"] == ("parallelogram", "blue", "outline")
    assert shapes["worker"] == ("rect", "purple", "fill")
    assert shapes["ok"] == ("diamond", "purple", "outline")
    # dark-purple isn't a flowchart colour: it's drawn purple, then recoloured.
    assert [r["label"] for r in recolor] == ["Worker", "Did it work?", "Done", "Retried later"]
    assert {r["color"] for r in recolor} == {"dark-purple"}


def test_build_with_flowchart_colours_needs_no_recolouring():
    _, data, recolor = built(tiny_spec(colors={"primary": "orange", "secondary": "silver"}))
    assert recolor == [] and {n["color"] for n in data["nodes"]} == {"orange", "silver"}


def test_build_draws_optional_edges_dotted():
    spec = tiny_spec()
    spec["edges"][0]["optional"] = True
    _, data, _ = built(spec)
    assert data["edges"][0] == {"from": "job", "to": "worker", "style": "dotted-arrow"}
    assert data["edges"][2] == {"from": "ok", "to": "done", "label": "Yes"}


def test_build_prints_json_to_send(tmp_path):
    spec = write_spec(tmp_path)
    out = run_script("build", spec).stdout
    assert "Board title: Acme: how a job runs" in out and "dark-purple: Did it work?" in out
    data = json.loads(out.split("as it is:\n", 1)[1])
    assert len(data["nodes"]) == 5


def test_build_fails_with_every_problem(tmp_path):
    spec = write_spec(tmp_path, title="", nodes=[{"id": "a", "kind": "x", "label": ""}])
    result = run_script("build", spec, check=False)
    assert result.returncode == 1
    assert "needs a title" in result.stderr and "kind 'x'" in result.stderr and "needs a label" in result.stderr


def test_build_wants_the_spec_suffix(tmp_path):
    path = tmp_path / "x.json"
    path.write_text("{}")
    assert "ends in .diagram.json" in run_script("build", path, check=False).stderr


# ---------------------------------------------------------------- save


BOARD = ["--board-id", "AbCdEf123456", "--board-url", "https://whimsical.com/AbCdEf123456"]


def test_save_a_png_and_record_the_board(tmp_path):
    spec = write_spec(tmp_path / "diagrams")
    (tmp_path / "export.png").write_bytes(png())
    out = run_script("save", tmp_path / "export.png", "--spec", spec, *BOARD, "--folder-id", "Fold3r",
                     "--doc", tmp_path / "README.md").stdout
    assert (tmp_path / "diagrams" / "how-a-job-runs.png").read_bytes() == png()
    assert "(400x120)" in out and "](diagrams/how-a-job-runs.png)" in out
    board = json.loads(spec.read_text())["board"]
    assert board == {"id": "AbCdEf123456", "url": "https://whimsical.com/AbCdEf123456", "folder_id": "Fold3r"}
    assert (tmp_path / "export.png").exists()             # the user's export is left where it was


@pytest.mark.parametrize("prefix", ["", "data:image/png;base64,"])
def test_save_a_snapshot_in_base64_and_remove_it(tmp_path, prefix):
    spec = write_spec(tmp_path)
    snapshot = tmp_path / "how-a-job-runs.snapshot.b64"
    snapshot.write_text(prefix + base64.b64encode(png()).decode())
    run_script("save", snapshot, "--spec", spec, *BOARD)
    assert (tmp_path / "how-a-job-runs.png").read_bytes() == png()
    assert not snapshot.exists()


def test_save_keeps_a_b64_file_that_isnt_next_to_the_spec(tmp_path):
    spec = write_spec(tmp_path / "diagrams")
    snapshot = tmp_path / "elsewhere.b64"
    snapshot.write_text(base64.b64encode(png()).decode())
    run_script("save", snapshot, "--spec", spec, *BOARD)
    assert snapshot.exists()


def test_save_refuses_what_isnt_a_png(tmp_path):
    spec = write_spec(tmp_path)
    (tmp_path / "x.jpg").write_bytes(b"\xff\xd8\xff not a png")
    result = run_script("save", tmp_path / "x.jpg", "--spec", spec, *BOARD, check=False)
    assert result.returncode == 1 and "PNG" in result.stderr


def test_save_never_writes_over_someone_elses_image(tmp_path):
    spec = write_spec(tmp_path)
    (tmp_path / "how-a-job-runs.png").write_bytes(b"theirs")
    (tmp_path / "export.png").write_bytes(png())
    result = run_script("save", tmp_path / "export.png", "--spec", spec, *BOARD, check=False)
    assert result.returncode == 1 and "isn't one of this skill's images" in result.stderr
    assert (tmp_path / "how-a-job-runs.png").read_bytes() == b"theirs"


def test_save_updates_its_own_image(tmp_path):
    spec = write_spec(tmp_path)
    (tmp_path / "export.png").write_bytes(png())
    run_script("save", tmp_path / "export.png", "--spec", spec, *BOARD)
    (tmp_path / "export.png").write_bytes(png(800, 200))
    run_script("save", tmp_path / "export.png", "--spec", spec)       # the board is already recorded
    assert (tmp_path / "how-a-job-runs.png").read_bytes() == png(800, 200)


def test_save_needs_the_board_the_first_time(tmp_path):
    spec = write_spec(tmp_path)
    (tmp_path / "export.png").write_bytes(png())
    result = run_script("save", tmp_path / "export.png", "--spec", spec, check=False)
    assert result.returncode == 1 and "--board-id and --board-url" in result.stderr


def test_save_warns_about_a_very_wide_image(tmp_path):
    spec = write_spec(tmp_path)
    (tmp_path / "export.png").write_bytes(png(2000, 100))
    assert "very wide" in run_script("save", tmp_path / "export.png", "--spec", spec, *BOARD).stdout


# ---------------------------------------------------------------- transparency


def pillow_png(image):
    out = io.BytesIO()
    image.save(out, format="PNG")
    return out.getvalue()


def test_a_transparent_snapshot_is_laid_on_white():
    # Whimsical's snapshots are transparent around the diagram, and their edge labels are dark
    # text: on a dark page, like GitHub in dark mode, they would vanish.
    from PIL import Image, ImageDraw
    image = Image.new("RGBA", (120, 60), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rectangle([10, 10, 50, 40], fill=(112, 16, 192, 255))
    draw.line([60, 30, 110, 30], fill=(120, 130, 140, 128), width=3)
    flat = docsdiagram.on_white(pillow_png(image))
    expected = Image.new("RGBA", image.size, "white")
    expected.alpha_composite(image)
    got = Image.open(io.BytesIO(flat))
    assert got.mode == "RGB" and got.tobytes() == expected.convert("RGB").tobytes()


def test_an_opaque_png_is_kept_as_it_is():
    from PIL import Image
    assert docsdiagram.on_white(pillow_png(Image.new("RGBA", (40, 20), (10, 20, 30, 255)))) is None
    assert docsdiagram.on_white(png()) is None                       # RGB, nothing to lay on white


def test_save_lays_the_snapshot_on_white(tmp_path):
    from PIL import Image
    spec = write_spec(tmp_path)
    (tmp_path / "export.png").write_bytes(pillow_png(Image.new("RGBA", (300, 80), (0, 0, 0, 0))))
    assert "on white" in run_script("save", tmp_path / "export.png", "--spec", spec, *BOARD).stdout
    saved = Image.open(tmp_path / "how-a-job-runs.png")
    assert saved.mode == "RGB" and saved.getpixel((0, 0)) == (255, 255, 255)


def test_the_repositorys_diagrams_are_on_white():
    for spec in docsdiagram.spec_files([ROOT / "docs"]):
        data = docsdiagram.image_of(spec).read_bytes()
        assert docsdiagram.on_white(data) is None, f"{spec}: save it again, to lay it on white"


# ---------------------------------------------------------------- replace and check


def saved_repo(tmp_path):
    """A repository with the example doc and a diagram saved for it."""
    doc = tmp_path / "docs" / "architecture.md"
    doc.parent.mkdir()
    doc.write_text(EXAMPLE.read_text())
    spec = write_spec(tmp_path / "docs" / "diagrams")
    (tmp_path / "export.png").write_bytes(png())
    run_script("save", tmp_path / "export.png", "--spec", spec, *BOARD)
    block = docsdiagram.find([doc])[0]
    return doc, spec, block


def test_replace_swaps_only_that_block(tmp_path):
    doc, spec, block = saved_repo(tmp_path)
    before = doc.read_text().split("\n")
    run_script("replace", doc, "--block", block["id"], "--spec", spec, "--alt", "How a job runs: it works or not")
    after = doc.read_text().split("\n")
    assert after[block["start"] - 1] == "![How a job runs: it works or not](diagrams/how-a-job-runs.png)"
    assert after[:block["start"] - 1] == before[:block["start"] - 1]
    assert after[block["start"]:] == before[block["end"]:]


def test_replace_can_link_the_board(tmp_path):
    doc, spec, block = saved_repo(tmp_path)
    run_script("replace", doc, "--block", block["id"], "--spec", spec, "--alt", "A job",
               "--link", "https://whimsical.com/AbCdEf123456")
    assert "[![A job](diagrams/how-a-job-runs.png)](https://whimsical.com/AbCdEf123456)" in doc.read_text()


@pytest.mark.parametrize("args, expected", [
    (["--block", "00000000", "--alt", "A job"], "Run find again"),
    (["--alt", ""], "say what the diagram shows"),
    (["--alt", "A [job]"], "without [ or ]"),
    (["--alt", "A job — runs"], "no em-dashes"),
])
def test_replace_refuses(tmp_path, args, expected):
    doc, spec, block = saved_repo(tmp_path)
    before = doc.read_text()
    if "--block" not in args:
        args = ["--block", block["id"], *args]
    result = run_script("replace", doc, "--spec", spec, *args, check=False)
    assert result.returncode == 1 and expected in result.stderr
    assert doc.read_text() == before


def test_check_after_replace_is_clean(tmp_path):
    doc, spec, block = saved_repo(tmp_path)
    run_script("replace", doc, "--block", block["id"], "--spec", spec, "--alt", "A job")
    result = run_script("check", tmp_path)
    assert "All good." in result.stdout and "ASCII" not in result.stdout


def test_check_finds_what_is_missing(tmp_path):
    doc, spec, block = saved_repo(tmp_path)
    result = run_script("check", tmp_path)
    assert "no doc links to it" in result.stdout and "an ASCII diagram is still there" in result.stdout
    doc.write_text(doc.read_text() + "\n![](diagrams/how-a-job-runs.png)\n")
    write_spec(tmp_path / "docs" / "diagrams", name="never-saved")
    result = run_script("check", tmp_path, check=False)
    assert result.returncode == 1
    assert "has no alt text" in result.stderr and "no never-saved.png next to it" in result.stderr
    assert "no board recorded" in result.stderr


def test_check_on_the_repository_is_clean():
    assert run_script("check", "docs", "README.md").returncode == 0
