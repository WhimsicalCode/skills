import base64
import io
import re

import docsdiagram
import pytest
from conftest import EXAMPLE, FIXTURES, MERMAID_GUIDE, ROOT, TINY, png, run_script, write_diagram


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


# ---------------------------------------------------------------- the Mermaid


def problems_of(text):
    return docsdiagram.check_mermaid(text)[0]


def test_a_tiny_diagram_is_fine():
    problems, warnings, facts = docsdiagram.check_mermaid(TINY)
    assert (problems, warnings) == ([], [])
    assert facts["type"] == "flowchart" and facts["nodes"] == 5
    assert facts["kinds"] == ["decision", "result", "source", "step"]


def test_the_examples_in_the_mermaid_guide_check_clean():
    examples = re.findall(r"```mermaid\n(.*?)```", MERMAID_GUIDE.read_text(), re.S)
    assert examples
    for example in examples:
        assert problems_of(example) == []


def test_the_repositorys_own_diagrams_check_clean():
    diagrams = docsdiagram.diagram_files([ROOT / "docs"])
    assert len(diagrams) >= 6
    for path in diagrams:
        text = path.read_text()
        assert problems_of(text) == [], path
        assert docsdiagram.board_of(text).get("url", "").startswith("https://whimsical.com/"), path


@pytest.mark.parametrize("text, expected", [
    ("", "the file is empty"),
    ("%% only a comment\n", "the file is empty"),
    ("sequenceDiagram\n  A->>B: hi\n", "isn't a Mermaid diagram Whimsical draws"),
    ("flowchart LR\n  a[\"One \u2014 two\"] --> b\n", "no em-dashes"),
    ("flowchart LR\n  a[\"A\"]:::hot --> b\n", "class 'hot' is used but not defined"),
    ("mindmap\n  root\n    a:::step\n", "doesn't take classes"),
])
def test_mermaid_problems(text, expected):
    assert any(expected in p for p in problems_of(text))


@pytest.mark.parametrize("text", [
    "---\ntitle: Orders\n---\nflowchart LR\n  a --> b\n",
    "%%{init: {}}%%\ngraph TD\n  a --> b\n",
    "stateDiagram-v2\n  [*] --> Idle\n",
    "flowchart LR\n  a[\"A\"]:::hot --> b\n  classDef hot fill:#f00\n",
    "flowchart LR\n  a[\"A\"] --> b\n  class a,b step\n",
])
def test_mermaid_that_is_fine(text):
    assert problems_of(text) == []


def test_labels_and_link_text_arent_counted_as_boxes():
    text = 'flowchart LR\n  a["Total (EUR) and more[1]"] -->|send (async)| b{"Ok?"}\n'
    assert docsdiagram.check_mermaid(text)[2]["nodes"] == 2


def test_too_many_boxes():
    def chain(n):
        return "flowchart TD\n" + "\n".join(f'  n{i}["Step {i}"] --> n{i + 1}["Step {i + 1}"]' for i in range(n - 1))
    _, warnings, facts = docsdiagram.check_mermaid(chain(16))
    assert facts["nodes"] == 16 and any("16 nodes" in w for w in warnings)
    assert any("too many for a doc" in p for p in problems_of(chain(41)))


# ---------------------------------------------------------------- build


def test_build_adds_the_colours_once(tmp_path):
    path = write_diagram(tmp_path)
    out = run_script("build", path).stdout
    text = path.read_text()
    assert "Added the colours for decision, result, source, step" in out
    assert "classDef step fill:#730fc3,stroke:#730fc3,color:#fff" in text
    assert "classDef actor" not in text                       # only the kinds it uses
    assert text.startswith(TINY.rstrip("\n"))                 # what was written stays as it was
    assert out.split("as it is:\n", 1)[1].strip() == text.strip()
    again = run_script("build", path).stdout
    assert "Added" not in again and path.read_text() == text


def test_build_follows_the_kinds_as_they_change(tmp_path):
    path = write_diagram(tmp_path)
    run_script("build", path)
    path.write_text(path.read_text().replace(":::step", ":::actor"))
    run_script("build", path)
    text = path.read_text()
    assert "classDef actor" in text and "classDef step" not in text
    assert text.count(docsdiagram.COLOURS_START) == 1


def test_build_leaves_classes_you_define_alone(tmp_path):
    path = write_diagram(tmp_path, text=TINY + "  classDef step fill:#ff8800\n")
    run_script("build", path)
    text = path.read_text()
    assert "classDef step fill:#ff8800" in text and "classDef step fill:#730fc3" not in text


def test_build_sends_no_board_lines(tmp_path):
    path = write_diagram(tmp_path, text=TINY + "\n%% Whimsical board: https://whimsical.com/AbCdEf123456\n")
    out = run_script("build", path).stdout
    assert "Whimsical board" not in out and "Whimsical board: https" in path.read_text()


def test_build_fails_with_every_problem(tmp_path):
    path = write_diagram(tmp_path, text='flowchart LR\n  a["A \u2014 B"]:::hot --> b\n')
    result = run_script("build", path, check=False)
    assert result.returncode == 1 and "no em-dashes" in result.stderr and "'hot'" in result.stderr


def test_build_wants_a_mmd_file(tmp_path):
    path = tmp_path / "x.mermaid"
    path.write_text(TINY)
    assert "goes in a .mmd file" in run_script("build", path, check=False).stderr


# ---------------------------------------------------------------- save


BOARD = ["--board-url", "https://whimsical.com/AbCdEf123456"]


def test_save_a_png_and_record_the_board(tmp_path):
    diagram = write_diagram(tmp_path / "diagrams")
    (tmp_path / "export.png").write_bytes(png())
    out = run_script("save", tmp_path / "export.png", "--diagram", diagram, *BOARD, "--folder-id", "Fold3r",
                     "--doc", tmp_path / "README.md").stdout
    assert (tmp_path / "diagrams" / "how-a-job-runs.png").read_bytes() == png()
    assert "(400x120)" in out and "](diagrams/how-a-job-runs.png)" in out
    board = docsdiagram.board_of(diagram.read_text())
    assert board == {"url": "https://whimsical.com/AbCdEf123456", "folder_id": "Fold3r"}
    assert diagram.read_text().startswith(TINY)
    assert (tmp_path / "export.png").exists()             # the user's export is left where it was


@pytest.mark.parametrize("prefix", ["", "data:image/png;base64,"])
def test_save_a_snapshot_in_base64_and_remove_it(tmp_path, prefix):
    diagram = write_diagram(tmp_path)
    snapshot = tmp_path / "how-a-job-runs.snapshot.b64"
    snapshot.write_text(prefix + base64.b64encode(png()).decode())
    run_script("save", snapshot, "--diagram", diagram, *BOARD)
    assert (tmp_path / "how-a-job-runs.png").read_bytes() == png()
    assert not snapshot.exists()


def test_save_keeps_a_b64_file_that_isnt_next_to_the_diagram(tmp_path):
    diagram = write_diagram(tmp_path / "diagrams")
    snapshot = tmp_path / "elsewhere.b64"
    snapshot.write_text(base64.b64encode(png()).decode())
    run_script("save", snapshot, "--diagram", diagram, *BOARD)
    assert snapshot.exists()


def test_save_refuses_what_isnt_a_png(tmp_path):
    diagram = write_diagram(tmp_path)
    (tmp_path / "x.jpg").write_bytes(b"\xff\xd8\xff not a png")
    result = run_script("save", tmp_path / "x.jpg", "--diagram", diagram, *BOARD, check=False)
    assert result.returncode == 1 and "PNG" in result.stderr


def test_save_never_writes_over_someone_elses_image(tmp_path):
    diagram = write_diagram(tmp_path)
    (tmp_path / "how-a-job-runs.png").write_bytes(b"theirs")
    (tmp_path / "export.png").write_bytes(png())
    result = run_script("save", tmp_path / "export.png", "--diagram", diagram, *BOARD, check=False)
    assert result.returncode == 1 and "isn't one of this skill's images" in result.stderr
    assert (tmp_path / "how-a-job-runs.png").read_bytes() == b"theirs"


def test_save_updates_its_own_image(tmp_path):
    diagram = write_diagram(tmp_path)
    (tmp_path / "export.png").write_bytes(png())
    run_script("save", tmp_path / "export.png", "--diagram", diagram, *BOARD)
    (tmp_path / "export.png").write_bytes(png(800, 200))
    run_script("save", tmp_path / "export.png", "--diagram", diagram)       # the board is already recorded
    assert (tmp_path / "how-a-job-runs.png").read_bytes() == png(800, 200)


def test_save_needs_the_board_the_first_time(tmp_path):
    diagram = write_diagram(tmp_path)
    (tmp_path / "export.png").write_bytes(png())
    result = run_script("save", tmp_path / "export.png", "--diagram", diagram, check=False)
    assert result.returncode == 1 and "pass --board-url" in result.stderr


def test_save_warns_about_a_very_wide_image(tmp_path):
    diagram = write_diagram(tmp_path)
    (tmp_path / "export.png").write_bytes(png(2000, 100))
    assert "very wide" in run_script("save", tmp_path / "export.png", "--diagram", diagram, *BOARD).stdout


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
    diagram = write_diagram(tmp_path)
    (tmp_path / "export.png").write_bytes(pillow_png(Image.new("RGBA", (300, 80), (0, 0, 0, 0))))
    assert "on white" in run_script("save", tmp_path / "export.png", "--diagram", diagram, *BOARD).stdout
    saved = Image.open(tmp_path / "how-a-job-runs.png")
    assert saved.mode == "RGB" and saved.getpixel((0, 0)) == (255, 255, 255)


def test_the_repositorys_diagrams_are_on_white():
    for path in docsdiagram.diagram_files([ROOT / "docs"]):
        data = docsdiagram.image_of(path).read_bytes()
        assert docsdiagram.on_white(data) is None, f"{path}: save it again, to lay it on white"


# ---------------------------------------------------------------- replace and check


def saved_repo(tmp_path):
    """A repository with the example doc and a diagram saved for it."""
    doc = tmp_path / "docs" / "architecture.md"
    doc.parent.mkdir()
    doc.write_text(EXAMPLE.read_text())
    diagram = write_diagram(tmp_path / "docs" / "diagrams")
    (tmp_path / "export.png").write_bytes(png())
    run_script("save", tmp_path / "export.png", "--diagram", diagram, *BOARD)
    block = docsdiagram.find([doc])[0]
    return doc, diagram, block


def test_replace_swaps_only_that_block(tmp_path):
    doc, diagram, block = saved_repo(tmp_path)
    before = doc.read_text().split("\n")
    run_script("replace", doc, "--block", block["id"], "--diagram", diagram, "--alt", "How a job runs: it works or not")
    after = doc.read_text().split("\n")
    assert after[block["start"] - 1] == "![How a job runs: it works or not](diagrams/how-a-job-runs.png)"
    assert after[:block["start"] - 1] == before[:block["start"] - 1]
    assert after[block["start"]:] == before[block["end"]:]


def test_replace_can_link_the_board(tmp_path):
    doc, diagram, block = saved_repo(tmp_path)
    run_script("replace", doc, "--block", block["id"], "--diagram", diagram, "--alt", "A job",
               "--link", "https://whimsical.com/AbCdEf123456")
    assert "[![A job](diagrams/how-a-job-runs.png)](https://whimsical.com/AbCdEf123456)" in doc.read_text()


@pytest.mark.parametrize("args, expected", [
    (["--block", "00000000", "--alt", "A job"], "Run find again"),
    (["--alt", ""], "say what the diagram shows"),
    (["--alt", "A [job]"], "without [ or ]"),
    (["--alt", "A job — runs"], "no em-dashes"),
])
def test_replace_refuses(tmp_path, args, expected):
    doc, diagram, block = saved_repo(tmp_path)
    before = doc.read_text()
    if "--block" not in args:
        args = ["--block", block["id"], *args]
    result = run_script("replace", doc, "--diagram", diagram, *args, check=False)
    assert result.returncode == 1 and expected in result.stderr
    assert doc.read_text() == before


def test_check_after_replace_is_clean(tmp_path):
    doc, diagram, block = saved_repo(tmp_path)
    run_script("replace", doc, "--block", block["id"], "--diagram", diagram, "--alt", "A job")
    result = run_script("check", tmp_path)
    assert "All good." in result.stdout and "ASCII" not in result.stdout


def test_check_finds_what_is_missing(tmp_path):
    doc, diagram, block = saved_repo(tmp_path)
    result = run_script("check", tmp_path)
    assert "no doc links to it" in result.stdout and "an ASCII diagram is still there" in result.stdout
    doc.write_text(doc.read_text() + "\n![](diagrams/how-a-job-runs.png)\n")
    write_diagram(tmp_path / "docs" / "diagrams", name="never-saved")
    result = run_script("check", tmp_path, check=False)
    assert result.returncode == 1
    assert "has no alt text" in result.stderr and "no never-saved.png next to it" in result.stderr
    assert "no board noted" in result.stderr


def test_check_on_the_repository_is_clean():
    assert run_script("check", "docs", "README.md").returncode == 0
