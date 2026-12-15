"""Keep each skill's examples: boards made by real runs of the skill, shown in its guide and on whimsical.com.

    uv run dev/examples.py save <skill> <id> <image>   lay a board's image on white, crop it, save it as <id>.png
    uv run dev/examples.py write <skill>               write the guide's `## Examples` from examples.json
    uv run dev/examples.py check [<skill> ...]         check that examples.json, the images and the guide agree

A skill's examples are described in docs/examples/<skill>/examples.json, next to their images and the
inputs they were made from. CONVENTIONS.md, "Examples and questions", says what goes in it.

<image> is a PNG, or a file holding one in base64 (a data URL works too), as the Whimsical MCP's `fetch`
with `image: true` returns it.
"""

import argparse
import base64
import io
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

MIN_EXAMPLES, MAX_EXAMPLES = 4, 5
MAX_TITLE, MAX_CAPTION, MAX_SAMPLE = 80, 500, 1500
MAX_IMAGE_BYTES = 1_500_000
MAX_IMAGE_WIDTH = 2400
MARGIN = 48                                   # white space kept around a cropped board, in pixels
TOP_KEYS = {"sample", "examples"}
REQUIRED = {"id", "title", "caption", "prompt", "input", "agent", "model", "board", "alt", "date"}
OPTIONAL = {"minutes"}
INPUT_KEYS = {"name", "url", "file", "commit"}
ID = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
BOARD = re.compile(r"https://whimsical\.com/\S+")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
PNG = b"\x89PNG\r\n\x1a\n"
START = "<!-- Written by dev/examples.py from examples/{skill}/examples.json: change that file, then run " \
        "`uv run dev/examples.py write {skill}`. -->"
END = "<!-- End of the examples written by dev/examples.py. -->"


def fail(message):
    print(f"Error: {message}", file=sys.stderr)
    sys.exit(1)


def folder(skill, root=ROOT):
    return root / "docs" / "examples" / skill


def guide_path(skill, root=ROOT):
    return root / "docs" / f"{skill}.md"


def load(skill, root=ROOT):
    """examples.json as a dict, or None if the skill has none yet."""
    path = folder(skill, root) / "examples.json"
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        fail(f"{path.relative_to(root)} isn't valid JSON: {e}")


# --- checking ---------------------------------------------------------------------------------------------

def problems(skill, root=ROOT, data=None, strict=True):
    """Everything wrong with a skill's examples, as sentences saying what to do. Empty when all is well.
    `strict` also counts the examples and checks the guide is up to date, as a finished skill needs."""
    data = load(skill, root) if data is None else data
    where = f"docs/examples/{skill}/examples.json"
    if data is None:
        return [f"add {where}; CONVENTIONS.md, 'Examples and questions', describes it"]
    out = []
    if not isinstance(data, dict) or not isinstance(data.get("examples"), list):
        return [f"{where} is an object with an 'examples' list"]
    if set(data) - TOP_KEYS:
        out.append(f"{where}: unknown keys {sorted(set(data) - TOP_KEYS)}")
    examples = data["examples"]
    if strict and not MIN_EXAMPLES <= len(examples) <= MAX_EXAMPLES:
        out.append(f"{where}: {MIN_EXAMPLES} or {MAX_EXAMPLES} examples, not {len(examples)}")
    seen = set()
    for n, ex in enumerate(examples, 1):
        out += [f"{where}, example {n}: {p}" for p in example_problems(skill, ex, root, seen)]
    if "sample" in data:
        sample = folder(skill, root) / str(data["sample"])
        if not sample.is_file():
            out.append(f"{where}: the sample, {data['sample']}, isn't in docs/examples/{skill}/")
        elif len(sample.read_text(encoding="utf-8")) > MAX_SAMPLE:
            out.append(f"{where}: the sample is over {MAX_SAMPLE} characters; keep it short enough to paste")
    if strict and not out:
        guide = guide_path(skill, root).read_text(encoding="utf-8")
        if update_guide(guide, skill, render(skill, data)) != guide:
            out.append(f"docs/{skill}.md's '## Examples' doesn't match {where}: run "
                       f"`uv run dev/examples.py write {skill}`")
        boards = {ex["board"] for ex in examples}
        intro = intro_of(guide)
        linked = set(re.findall(r"\[!\[[^\]]*\]\([^)]+\)\]\((https://whimsical\.com/[^)\s]+)\)", intro))
        if not linked & boards:
            out.append(f"docs/{skill}.md: the intro's image links to the board of one of its examples, "
                       f"as [![alt](image.png)](board URL)")
    return out


def example_problems(skill, ex, root, seen):
    if not isinstance(ex, dict):
        return ["each example is an object"]
    out = []
    missing, unknown = REQUIRED - set(ex), set(ex) - REQUIRED - OPTIONAL
    if missing:
        return [f"missing {sorted(missing)}"]
    if unknown:
        out.append(f"unknown keys {sorted(unknown)}")
    for key in REQUIRED - {"input"}:
        if not isinstance(ex[key], str) or not ex[key].strip():
            out.append(f"'{key}' is a non-empty string")
    if out:
        return out
    if not ID.fullmatch(ex["id"]):
        out.append(f"'id' is lowercase words joined by hyphens, not {ex['id']!r}")
    elif ex["id"] in seen:
        out.append(f"'id' {ex['id']!r} is used twice")
    seen.add(ex["id"])
    if len(ex["title"]) > MAX_TITLE:
        out.append(f"'title' is at most {MAX_TITLE} characters")
    if len(ex["caption"]) > MAX_CAPTION:
        out.append(f"'caption' is at most {MAX_CAPTION} characters: two or three sentences")
    if not BOARD.fullmatch(ex["board"]):
        out.append("'board' is the board's link, starting https://whimsical.com/")
    if not DATE.fullmatch(ex["date"]):
        out.append("'date' is the day of the run, as YYYY-MM-DD")
    if "minutes" in ex and not (isinstance(ex["minutes"], (int, float)) and ex["minutes"] > 0):
        out.append("'minutes' is how long the run took, a number")
    out += input_problems(skill, ex["input"], root)
    image = folder(skill, root) / f"{ex['id']}.png"
    if not image.is_file():
        out.append(f"no image: save it with `uv run dev/examples.py save {skill} {ex['id']} <image>`")
    elif image.read_bytes()[:8] != PNG:
        out.append(f"{image.name} isn't a PNG")
    elif image.stat().st_size > MAX_IMAGE_BYTES:
        out.append(f"{image.name} is over {MAX_IMAGE_BYTES // 1000} KB: save it again with dev/examples.py")
    return out


def input_problems(skill, value, root):
    if not isinstance(value, dict) or not isinstance(value.get("name"), str) or not value["name"].strip():
        return ["'input' is an object with its 'name', and a 'url' or a 'file'"]
    out = []
    if set(value) - INPUT_KEYS:
        out.append(f"'input' has unknown keys {sorted(set(value) - INPUT_KEYS)}")
    if ("url" in value) == ("file" in value):
        out.append("'input' has a 'url' (a public source) or a 'file' (in docs/examples/<skill>/), not both")
    elif "url" in value and not str(value["url"]).startswith("https://"):
        out.append("'input.url' starts with https://")
    elif "file" in value and not (folder(skill, root) / str(value["file"])).exists():
        out.append(f"'input.file', {value['file']}, isn't in docs/examples/{skill}/")
    if "commit" in value and not re.fullmatch(r"[0-9a-f]{7,40}", str(value["commit"])):
        out.append("'input.commit' is the commit the run used, as a hash")
    return out


# --- writing the guide ------------------------------------------------------------------------------------

def fence(text):
    ticks = "`" * max(3, max((len(m) for m in re.findall(r"`+", text)), default=0) + 1)
    return f"{ticks}text\n{text}\n{ticks}"


def made_from(skill, ex):
    source = ex["input"]
    link = source.get("url") or f"examples/{skill}/{source['file']}"
    text = f"[{source['name']}]({link})"
    if source.get("commit"):
        text += f" at commit `{source['commit'][:7]}`"
    text += f" with {ex['agent']} ({ex['model']})"
    minutes = ex.get("minutes")
    if minutes:
        text += ", in under a minute" if minutes < 1 else f", in about {round(minutes)} " \
            f"minute{'s' if round(minutes) != 1 else ''}"
    return f"Made from {text}. [Open the board]({ex['board']})"


def render(skill, data):
    """The examples, as the Markdown that goes in the guide's `## Examples`, between its markers."""
    parts = [START.format(skill=skill)]
    for ex in data["examples"]:
        parts += [f"### {ex['title']}",
                  f"[![{ex['alt']}](examples/{skill}/{ex['id']}.png)]({ex['board']})",
                  ex["caption"].strip(),
                  fence(ex["prompt"].strip()),
                  made_from(skill, ex)]
    parts.append(END)
    return "\n\n".join(parts)


def update_guide(guide, skill, block):
    """The guide with `block` in its `## Examples`: between the markers if it has them, else at the end of
    the section, after anything written by hand; a guide without the section gets it after `## Use it`."""
    start = re.escape(START.format(skill=skill))
    if re.search(start, guide):
        return re.sub(rf"{start}.*?{re.escape(END)}", lambda _: block, guide, count=1, flags=re.S)
    section = re.search(r"^## Examples\n.*?(?=^## |\Z)", guide, re.S | re.M)
    if section:
        body = section[0].rstrip("\n")
        return guide[:section.start()] + f"{body}\n\n{block}\n\n" + guide[section.end():]
    use_it = re.search(r"^## Use it\n.*?(?=^## |\Z)", guide, re.S | re.M)
    if not use_it:
        fail("the guide has no '## Use it' section to put '## Examples' after")
    return guide[:use_it.end()] + f"## Examples\n\n{block}\n\n" + guide[use_it.end():]


def intro_of(guide):
    """What whimsical.com shows as the summary: everything before the first `##`."""
    return guide.split("\n## ", 1)[0]


# --- saving an image --------------------------------------------------------------------------------------

def read_image(path):
    """The PNG's bytes, from a PNG file or a file holding it in base64 or as a data URL."""
    raw = Path(path).expanduser().read_bytes()
    if raw[:8] == PNG:
        return raw
    text = raw.decode("ascii", errors="ignore").strip()
    text = re.sub(r"^data:image/png;base64,", "", text)
    try:
        data = base64.b64decode(text, validate=False)
    except ValueError:
        data = b""
    if data[:8] != PNG:
        fail(f"{path} isn't a PNG, or a PNG in base64")
    return data


def tidy(data):
    """The board's image laid on white, cropped to the board with a margin, and at most MAX_IMAGE_WIDTH wide."""
    from PIL import Image, ImageChops  # the dev group has Pillow; the skills never import it

    image = Image.open(io.BytesIO(data))
    image.load()
    if image.mode in ("RGBA", "LA", "P"):
        image = image.convert("RGBA")
        white = Image.new("RGBA", image.size, (255, 255, 255, 255))
        image = Image.alpha_composite(white, image)
    image = image.convert("RGB")
    background = Image.new("RGB", image.size, (255, 255, 255))
    box = ImageChops.difference(image, background).convert("L").point(lambda v: 255 if v > 8 else 0).getbbox()
    if not box:
        fail("the image is blank: export the board again")
    left, top, right, bottom = box
    image = image.crop((max(0, left - MARGIN), max(0, top - MARGIN),
                        min(image.width, right + MARGIN), min(image.height, bottom + MARGIN)))
    if image.width > MAX_IMAGE_WIDTH:
        height = round(image.height * MAX_IMAGE_WIDTH / image.width)
        image = image.resize((MAX_IMAGE_WIDTH, height), Image.LANCZOS)
    out = io.BytesIO()
    image.save(out, "PNG", optimize=True)
    return out.getvalue(), image.size


# --- commands ---------------------------------------------------------------------------------------------

def known(skill, root=ROOT):
    if not guide_path(skill, root).is_file():
        fail(f"no skill called {skill!r}: there's no docs/{skill}.md")


def cmd_save(args):
    known(args.skill)
    if not ID.fullmatch(args.id):
        fail(f"the id is lowercase words joined by hyphens, like aws-terraform, not {args.id!r}")
    data, (width, height) = tidy(read_image(args.image))
    target = folder(args.skill) / f"{args.id}.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    print(f"Saved {target.relative_to(ROOT)} ({width}x{height}, {len(data) // 1000} KB).")
    if len(data) > MAX_IMAGE_BYTES:
        print(f"Warning: it's over {MAX_IMAGE_BYTES // 1000} KB. Export a smaller part of the board.")
    examples = load(args.skill) or {"examples": []}
    if args.id not in {ex.get("id") for ex in examples["examples"] if isinstance(ex, dict)}:
        print(f"Add an example with \"id\": \"{args.id}\" to docs/examples/{args.skill}/examples.json.")


def cmd_write(args):
    known(args.skill)
    data = load(args.skill)
    if data is None:
        fail(f"add docs/examples/{args.skill}/examples.json first; CONVENTIONS.md describes it")
    found = problems(args.skill, data=data, strict=False)
    if found:
        fail("fix these first:\n  " + "\n  ".join(found))
    path = guide_path(args.skill)
    guide = path.read_text(encoding="utf-8")
    updated = update_guide(guide, args.skill, render(args.skill, data))
    if updated == guide:
        print(f"docs/{args.skill}.md is up to date.")
        return
    path.write_text(updated, encoding="utf-8")
    print(f"Wrote {len(data['examples'])} examples in docs/{args.skill}.md's '## Examples'.")
    count = len(data["examples"])
    if not MIN_EXAMPLES <= count <= MAX_EXAMPLES:
        print(f"Note: a finished skill has {MIN_EXAMPLES} or {MAX_EXAMPLES} examples; this one has {count}.")


def not_migrated(root=ROOT):
    """The skills tests/repo/not_migrated.txt lists: their examples only need to be valid so far."""
    path = root / "tests" / "repo" / "not_migrated.txt"
    lines = path.read_text().splitlines() if path.is_file() else []
    return {line.strip() for line in lines if line.strip() and not line.startswith("#")}


def cmd_check(args):
    skills = args.skills or sorted(p.parent.name for p in (ROOT / "docs" / "examples").glob("*/examples.json"))
    pending = not_migrated()
    found = []
    for skill in skills:
        known(skill)
        found += problems(skill, strict=skill not in pending)
    if found:
        fail("\n  ".join(["the examples need work:", *found]))
    done = [s for s in skills if s not in pending]
    started = [s for s in skills if s in pending]
    if done:
        print(f"Examples are in order for {', '.join(done)}.")
    if started:
        print(f"Valid so far, not finished (tests/repo/not_migrated.txt): {', '.join(started)}.")
    if not skills:
        print("No skill has examples yet.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("save", help="lay a board's image on white, crop it and save it as an example's image")
    p.add_argument("skill")
    p.add_argument("id", help="the example's id in examples.json, like aws-terraform")
    p.add_argument("image", help="a PNG, or a file holding one in base64")
    p.set_defaults(func=cmd_save)
    p = sub.add_parser("write", help="write the guide's '## Examples' from examples.json")
    p.add_argument("skill")
    p.set_defaults(func=cmd_write)
    p = sub.add_parser("check", help="check examples.json, the images and the guide agree")
    p.add_argument("skills", nargs="*", help="the skills to check; all with examples.json if none")
    p.set_defaults(func=cmd_check)
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
