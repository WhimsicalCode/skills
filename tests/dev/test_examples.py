import base64
import io
import json

import pytest
from PIL import Image

GUIDE = """![Cover.](covers/demo.png)

# Demo

Demo turns a list into a board.

```text
Make a demo board
```

[![A board.](demo.png)](https://whimsical.com/demo-board-AAAA)

## Use it

Ask for one.

## How it works

It works.
"""


def example(n, **changes):
    ex = {"id": f"case-{n}", "title": f"Case {n}", "caption": "What it shows. Why it's useful.",
          "prompt": "Make a demo board", "input": {"name": "list.txt", "file": "list.txt"},
          "agent": "Claude Code", "model": "Opus 5.5", "minutes": 2.4,
          "board": "https://whimsical.com/demo-board-AAAA" if n == 1 else f"https://whimsical.com/case-{n}-BBBB",
          "alt": "A demo board", "date": "2026-12-15"}
    ex.update(changes)
    return ex


def png(size=(400, 300), box=(100, 80, 200, 160), mode="RGBA"):
    """A transparent (or white) image with one dark rectangle, as a board's export looks."""
    image = Image.new(mode, size, (0, 0, 0, 0) if mode == "RGBA" else (255, 255, 255))
    image.paste((40, 40, 120, 255) if mode == "RGBA" else (40, 40, 120), box)
    out = io.BytesIO()
    image.save(out, "PNG")
    return out.getvalue()


@pytest.fixture
def repo(tmp_path):
    (tmp_path / "docs" / "examples" / "demo").mkdir(parents=True)
    (tmp_path / "docs" / "demo.md").write_text(GUIDE)
    folder = tmp_path / "docs" / "examples" / "demo"
    (folder / "list.txt").write_text("one\ntwo\n")
    for n in range(1, 5):
        (folder / f"case-{n}.png").write_bytes(png())
    return tmp_path


def write(repo, data):
    (repo / "docs" / "examples" / "demo" / "examples.json").write_text(json.dumps(data))
    return data


def test_render_shows_each_example_with_its_image_prompt_and_source(examples):
    data = {"examples": [example(1, input={"name": "acme/shop", "url": "https://github.com/acme/shop",
                                           "commit": "98ee8e6c0ffee"})]}
    block = examples.render("demo", data)
    assert block.startswith(examples.START.format(skill="demo")) and block.endswith(examples.END)
    assert "### Case 1" in block
    assert "[![A demo board](examples/demo/case-1.png)](https://whimsical.com/demo-board-AAAA)" in block
    assert "```text\nMake a demo board\n```" in block
    assert ("Made from [acme/shop](https://github.com/acme/shop) at commit `98ee8e6` with Claude Code "
            "(Opus 5.5), in about 2 minutes. [Open the board](https://whimsical.com/demo-board-AAAA)") in block


def test_prompts_with_backticks_get_a_longer_fence(examples):
    assert examples.fence("Run ```x```") == "````text\nRun ```x```\n````"


def test_write_puts_examples_after_use_it_and_is_stable(examples, repo):
    data = write(repo, {"examples": [example(n) for n in range(1, 5)]})
    block = examples.render("demo", data)
    once = examples.update_guide(GUIDE, "demo", block)
    assert once.index("## Use it") < once.index("## Examples") < once.index("## How it works")
    assert examples.update_guide(once, "demo", block) == once
    data["examples"][0]["title"] = "Renamed"
    again = examples.update_guide(once, "demo", examples.render("demo", data))
    assert "### Renamed" in again and "### Case 1" not in again and again.count("## Examples") == 1


def test_write_keeps_what_was_written_by_hand(examples):
    guide = GUIDE.replace("## How it works", "## Examples\n\nTwenty template boards.\n\n## How it works")
    out = examples.update_guide(guide, "demo", examples.render("demo", {"examples": [example(1)]}))
    assert out.index("Twenty template boards.") < out.index("### Case 1") < out.index("## How it works")


def test_a_finished_skill_passes(examples, repo):
    data = write(repo, {"examples": [example(n) for n in range(1, 5)]})
    guide = repo / "docs" / "demo.md"
    guide.write_text(examples.update_guide(GUIDE, "demo", examples.render("demo", data)))
    assert examples.problems("demo", repo) == []


def test_problems_say_what_to_fix(examples, repo):
    bad = [example(1, board="https://example.com/x"), example(2, id="Case 2"), example(3, date="15/12"),
           example(4, input={"name": "x", "file": "missing.txt"}), example(5, id="case-1")]
    found = "\n".join(examples.problems("demo", repo, data={"examples": bad}))
    for expected in ["starting https://whimsical.com/", "lowercase words", "YYYY-MM-DD", "missing.txt",
                     "used twice"]:
        assert expected in found
    assert "4 or 5 examples" in "\n".join(examples.problems("demo", repo, data={"examples": [example(1)]}))


def test_a_missing_image_and_a_stale_guide_are_problems(examples, repo):
    data = write(repo, {"examples": [example(n) for n in range(1, 5)]})
    assert any("doesn't match" in p for p in examples.problems("demo", repo))
    (repo / "docs" / "examples" / "demo" / "case-2.png").unlink()
    assert any("no image" in p for p in examples.problems("demo", repo, data=data))


def test_the_intro_image_links_to_an_example_board(examples, repo):
    data = write(repo, {"examples": [example(n) for n in range(2, 6)]})
    for n in range(2, 6):
        (repo / "docs" / "examples" / "demo" / f"case-{n}.png").write_bytes(png())
    guide = repo / "docs" / "demo.md"
    guide.write_text(examples.update_guide(GUIDE, "demo", examples.render("demo", data)))
    assert any("intro's image" in p for p in examples.problems("demo", repo))


def test_a_long_sample_is_a_problem(examples, repo):
    (repo / "docs" / "examples" / "demo" / "sample.txt").write_text("x" * 2000)
    found = examples.problems("demo", repo, data={"sample": "sample.txt", "examples": []}, strict=False)
    assert any("over 1500 characters" in p for p in found)


def test_tidy_lays_transparency_on_white_and_crops(examples):
    data, (width, height) = examples.tidy(png())
    image = Image.open(io.BytesIO(data))
    assert image.mode == "RGB"
    margin = examples.MARGIN
    assert (width, height) == (100 + 2 * margin, 80 + 2 * margin)
    assert image.getpixel((0, 0)) == (255, 255, 255)


def test_tidy_shrinks_wide_boards(examples):
    data, (width, _) = examples.tidy(png(size=(3000, 400), box=(0, 0, 3000, 400), mode="RGB"))
    assert width == examples.MAX_IMAGE_WIDTH


def test_read_image_takes_base64_and_data_urls(examples, tmp_path):
    raw = png()
    for text in [base64.b64encode(raw).decode(), "data:image/png;base64," + base64.b64encode(raw).decode()]:
        path = tmp_path / "snapshot.b64"
        path.write_text(text)
        assert examples.read_image(path) == raw
