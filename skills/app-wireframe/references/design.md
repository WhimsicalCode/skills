# Design rules: a lo-fi wireframe from a screenshot

Read by the designer and the reviewer. The general rules live in the Whimsical MCP:
call `how_to` with `{"topic": "wireframe-design"}` and read it in full. It covers
structure, content, lo-fi style, tested layouts, the screenshot basics and how to
judge a result (major vs minor). This file adds only what's particular to copying
real app screenshots.

The screenshot decides content, structure, state and relative emphasis; the guide
decides how that's drawn. The goal is a clear, consistent, **editable** abstraction
of the interface: not a restyling of the app, and not a pixel copy.

## Copy

- Replace brand, product, people and place names whole, never half ("Product name
  Shampoo Bar for Growth" is wrong). The app's own sub-brands, membership tiers and
  campaign names count as brand names: they become "Membership", "Seasonal deals",
  "Family meals".
- Match the source's length and line count, and truncate exactly where the source
  truncates ("Rice water shampoo b…").
- Plain, concise wording; no filler, no em dashes, no emoji.
- Don't transcribe logos or text printed inside photos.

## Partial content

A carousel's clipped next card shows the same slice the source shows: the image
sliver, the start of its badge, each copy line cut at the screen edge mid-word. Not
an empty strip, and not a narrow complete card. Even a sliver under ~40 px keeps the
image fill and the first character or two of each line.

## Surfaces and images

- A white card with a hairline border in the source becomes a light-gray filled
  surface. Dark source panels (promo bars, hero overlays) become light fills with
  dark text: keep the separation between layers, not the color polarity.
- Floating controls get a white surface so content underneath stays hidden.
- Hero images behind a title: put the image icon only where it doesn't touch text,
  centered in the largest empty area of the hero. With no clear space, leave the
  icon out; the fill alone reads as an image.

## Consistency across an app

Reuse the same navigation bars, headers, cards, sizes and accent on every screen,
from the shared component functions in `drafts/parts.py`.

## Judging a result

Use the guide's "Check it" section. Also major here: content running off the
frame, and a floating control covering something that's unobstructed in the
source. Generic copy is expected.
