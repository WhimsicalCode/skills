# Designing Good Wireframes

`how_to("wireframe")` says what each element does. This guide says how to make a wireframe that reads well: a
clear, consistent, **editable** lo-fi version of the interface, not a restyling of an app and not a pixel copy.
Every layout below renders as it is in an `iphone-14` frame.

## Structure first

- Work out the groups before drawing, from containment, alignment, nearness and role, and write the component
  tree down before the layout.
- A text stack (title, rating, meta) is a sibling of an action cluster (save, share), not part of it, so the
  buttons beside a title don't push its rating away.
- Keep labels with their fields, badges with their products, prices with their summaries and actions with what
  they act on. Spacing inside a group is tighter than spacing between groups.
- Size controls by their role: a small badge or text action is not a primary button.
- Put `"group": true` on the `div` of everything a person would drag as one piece: cards, list rows, nav bars,
  headers, search bars, sheets, floating controls. A group needs at least two elements: a single element, such as
  one button or a `w-h-tabs` bar, moves as one piece already and takes no group.
- Budget heights before writing the layout: a device frame refuses content that doesn't fit its safe area.
- Size elements for the frame they're in. Sizes that overflow are shrunk
  to fit and reported under `Warnings:`; read them, and use the saved sizes next time.
- Size a surface to what's on it: an absolute `w-shape` with zero insets (see Layering below) follows its div's
  content. A fixed-height card with less content leaves an empty band at its bottom; spread the content with
  `justify-content` when the card must keep its height.
- The reply's `Looks:` lines name what the saved layout draws that may look wrong, such as text over an image
  placeholder's icon or a surface much taller than its content. Check each one in the picture and fix the ones that
  look wrong.

## Content

- Keep every functional element and meaningful state: the selected tab or chip, disabled options, filled vs empty
  icons, toggles, counts, struck-through old prices, progress, badges.
- Use descriptive generic copy that fits ("Crew neck tee", "Scented candle, large"), not a wall of "Product name"
  and not lorem ipsum. Match the length and line count of real copy. People and places stay neutral ("Driver name",
  "Street address"). Keep functional copy as it is ("Add to cart", "Delivery fee", "Sort").
- One image placeholder per image region; a collage is one placeholder. Functional overlays on images (a save
  heart, a badge, a duration pill) stay separate elements on top.
- Avatars and logos become circular placeholders, maps a `w-map`. Never replace a control with an image.
- Keep floating calls to action, and keep a modal's dimmed backdrop with a hint of the screen behind it.

## Lo-fi style

- **Fill surfaces, don't outline them.** Cards, sheets and sections are `light-gray` fills on white (or `white` on
  a `light-gray` page). Outlines are for controls whose role needs them: inputs, outlined buttons, chips, search
  bars.
- Image placeholders are borderless fills with an image icon: `["w-image", {"color": "light-gray"}]`.
- No shadows, gradients, blur or decoration that isn't in the source. Circles for avatars and round buttons, pills
  for pill-shaped controls.
- A small neutral palette plus **one accent color**, reused on every screen for selected states, primary buttons
  and key icons. Dark text on pale fills; a dark panel may become a pale one.
- A small type scale: a few heading sizes, body, quieter metadata in `silver`. Badges stay secondary to content.
- Filled buttons stay filled, outlined stay outlined, text actions stay `w-link`. A pale secondary button is a
  `w-tag` (`deco: "fill"`, `color: "light-gray"`); a `light-gray` `w-button` renders as a heavier blue-gray.
- Icons mean what the source icon means: a share arrow, a bell and a magnifier are different things. Outline
  icons are `icon` with `deco: "outline"`, a width and a height; `w-icon` draws filled glyphs, for active states.
- Built-in palette colors on `w-shape` fills render as pale tints: put dark text on them. For a solid accent use
  `w-button` or `w-tag`, or a board `shape` with `deco: "fill"` for a plain block of color (a chart's highlighted bar,
  a ring).

## Patterns

Layering: later siblings draw on top. A surface behind content (a card, banner, sheet or bar) is a `w-shape` with
`position: "absolute"` and `left`, `top`, `right` and `bottom` 0, first in the div that holds the content: it takes
no room and covers that div, padding included, so it follows the content's height without one to guess. For
other overlaps, a leaf with a negative bottom margin equal to its height lets the next sibling draw over it.

### Surface with content on top (cards, banners, sheets)

```json
[
  "div",
  { "layout/style": { "flex-direction": "column", "padding": 16 } },
  [
    "div",
    {
      "group": true,
      "layout/style": { "flex-direction": "row", "align-items": "center", "gap": 12, "padding": 16 }
    },
    [
      "w-shape",
      {
        "color": "light-gray",
        "deco": "fill",
        "layout/style": { "position": "absolute", "left": 0, "top": 0, "right": 0, "bottom": 0 }
      }
    ],
    ["icon", { "icon-name": "tag", "deco": "outline", "layout/style": { "width": 28, "height": 28 } }],
    [
      "div",
      { "layout/style": { "flex-direction": "column", "flex": 1 } },
      ["text", { "text": "**20% off this item in cart**", "font-size": "m" }],
      ["text", { "text": "Applied at checkout. Ends Aug 4", "font-size": "s", "color": "silver" }]
    ]
  ]
]
```

### Card with an image, overlays on the image, and copy

```json
[
  "div",
  { "layout/style": { "flex-direction": "column", "padding": 16 } },
  [
    "div",
    { "group": true, "layout/style": { "flex-direction": "column", "width": 280 } },
    [
      "w-shape",
      {
        "color": "light-gray",
        "deco": "fill",
        "layout/style": { "position": "absolute", "left": 0, "top": 0, "right": 0, "bottom": 0 }
      }
    ],
    ["w-image", { "color": "white", "layout/style": { "width": 280, "height": 136, "margin": { "bottom": -136 } } }],
    [
      "div",
      {
        "layout/style": {
          "flex-direction": "row",
          "justify-content": "space-between",
          "align-items": "flex-start",
          "height": 136,
          "padding": 12
        }
      },
      ["w-tag", { "text": "Member deal", "color": "dark-purple", "deco": "fill", "size": "xs" }],
      ["icon", { "icon-name": "favorite", "deco": "outline", "layout/style": { "width": 24, "height": 24 } }]
    ],
    [
      "div",
      { "layout/style": { "flex-direction": "column", "gap": 2, "padding": 12 } },
      ["text", { "text": "**Restaurant name**", "font-size": "m" }],
      ["text", { "text": "★ 4.5 Excellent · 0.2 mi", "font-size": "s", "color": "silver" }],
      ["text", { "text": "~~$2.49~~ $0 delivery fee", "font-size": "s", "color": "red" }]
    ]
  ]
]
```

### Photo with a caption over it

`w-image`, `w-video` and `w-avatar` draw their icon in a square at their centre, a third of their smaller side, and
that icon shows through anything drawn over it. Overlays may sit along an image's edges, as above. Copy that covers
the image, such as a caption at the bottom of a hero photo, goes on a `w-shape` without an icon instead.

```json
[
  "div",
  { "layout/style": { "flex-direction": "column", "padding": 16 } },
  [
    "div",
    { "group": true, "layout/style": { "flex-direction": "column" } },
    [
      "w-shape",
      { "color": "light-gray", "deco": "fill", "layout/style": { "height": 180, "margin": { "bottom": -180 } } }
    ],
    [
      "div",
      {
        "layout/style": {
          "flex-direction": "column",
          "justify-content": "flex-end",
          "gap": 2,
          "height": 180,
          "padding": 16
        }
      },
      ["text", { "text": "**Morning run**", "font-size": "l0" }],
      ["text", { "text": "5.2 km · 32 min · Today", "font-size": "s" }]
    ]
  ]
]
```

A horizontal carousel is a row with `gap` holding full cards and one clipped card whose width ends at the screen
edge, showing the same slice the source shows.

### Search bar

```json
[
  "div",
  { "layout/style": { "flex-direction": "column", "padding": 16 } },
  [
    "div",
    { "group": true, "layout/style": { "flex-direction": "column" } },
    [
      "w-shape",
      {
        "shape-type": "pill",
        "deco": "fill",
        "color": "light-gray",
        "layout/style": { "height": 48, "margin": { "bottom": -48 } }
      }
    ],
    [
      "div",
      {
        "layout/style": {
          "flex-direction": "row",
          "align-items": "center",
          "gap": 10,
          "height": 48,
          "padding": { "left": 16, "right": 16 }
        }
      },
      ["icon", { "icon-name": "zoom-2", "deco": "outline", "layout/style": { "width": 20, "height": 20 } }],
      [
        "text",
        { "text": "Restaurants, groceries, dishes", "font-size": "m", "color": "silver", "layout/style": { "flex": 1 } }
      ]
    ]
  ]
]
```

A plain form field is a `w-input` with `label` and placeholder `text`, and `"filled": false`. A field showing what
someone typed sets `"filled": true`, or its `text` draws grey, as a placeholder.

### Round icon button

```json
[
  "div",
  { "layout/style": { "flex-direction": "row", "padding": 16 } },
  [
    "div",
    { "group": true, "layout/style": { "flex-direction": "column", "width": 40, "height": 40 } },
    [
      "w-shape",
      {
        "shape-type": "ellipse",
        "deco": "fill",
        "color": "light-gray",
        "layout/style": { "width": 40, "height": 40, "margin": { "bottom": -40 } }
      }
    ],
    [
      "div",
      {
        "layout/style": { "flex-direction": "row", "justify-content": "center", "align-items": "center", "height": 40 }
      },
      [
        "icon",
        { "icon-name": "basket", "deco": "outline", "color": "green", "layout/style": { "width": 22, "height": 22 } }
      ]
    ]
  ]
]
```

### List rows

```json
[
  "div",
  { "layout/style": { "flex-direction": "column" } },
  [
    "div",
    {
      "group": true,
      "layout/style": {
        "flex-direction": "row",
        "align-items": "center",
        "gap": 12,
        "height": 52,
        "padding": { "left": 16, "right": 16 }
      }
    },
    ["icon", { "icon-name": "lock", "deco": "outline", "layout/style": { "width": 22, "height": 22 } }],
    ["text", { "text": "Privacy", "font-size": "m", "layout/style": { "flex": 1 } }],
    ["icon", { "icon-name": "ctrl-right", "deco": "outline", "layout/style": { "width": 16, "height": 16 } }]
  ],
  ["w-divider", { "color": "light-gray" }],
  [
    "div",
    {
      "group": true,
      "layout/style": {
        "flex-direction": "row",
        "align-items": "center",
        "gap": 12,
        "height": 52,
        "padding": { "left": 16, "right": 16 }
      }
    },
    ["icon", { "icon-name": "bell-55", "deco": "outline", "layout/style": { "width": 22, "height": 22 } }],
    ["text", { "text": "Notifications", "font-size": "m", "layout/style": { "flex": 1 } }],
    ["w-toggle", { "state": "selected", "color": "green" }]
  ]
]
```

Give `w-toggle` a `state`: without one it looks switched on.

### Screen with a bottom tab bar

The content column takes the remaining height with `flex: 1`, so the tab bar sits at the bottom.

```json
[
  "div",
  { "layout/style": { "flex-direction": "column" } },
  [
    "div",
    { "layout/style": { "flex-direction": "column", "flex": 1, "gap": 12, "padding": 16 } },
    ["text", { "text": "**Home**", "font-size": "l1" }],
    ["w-image", { "color": "light-gray", "layout/style": { "height": 180 } }]
  ],
  ["w-divider", { "color": "light-gray" }],
  [
    "w-h-tabs",
    {
      "icon-placement": "top",
      "size": "s",
      "layout/style": { "align-self": "stretch" },
      "items": [
        { "text": "Home", "icon-name": "house", "selected": true },
        { "text": "Search", "icon-name": "zoom-2" },
        { "text": "Orders", "icon-name": "box-2" },
        { "text": "Account", "icon-name": "single-01" }
      ]
    }
  ]
]
```

### Floating controls over content

Give the last content leaf a negative bottom margin equal to the overlap, then add the floating row: it draws on
top. A filled button can float on its own; a floating bar of several controls gets a white, outlined surface
behind it so it hides what's underneath, and `"group": true` on its div.

```json
[
  "div",
  { "layout/style": { "flex-direction": "column", "padding": 16 } },
  ["w-image", { "color": "light-gray", "layout/style": { "height": 200, "margin": { "bottom": -56 } } }],
  [
    "div",
    { "layout/style": { "flex-direction": "row", "justify-content": "center" } },
    ["w-button", { "text": "View cart · 2 items", "color": "default", "deco": "fill", "size": "m" }]
  ]
]
```

### Modal sheet over a dimmed screen

Draw the screen behind first, the full 792 px of the frame, then a `w-overlay` pulled up over all of it, then the
sheet. The overlay's top margin covers the screen; its bottom margin, minus the sheet's height, sets the sheet at
the bottom.

```json
[
  "div",
  { "layout/style": { "flex-direction": "column" } },
  [
    "div",
    { "layout/style": { "flex-direction": "column", "gap": 12, "padding": 16, "height": 792 } },
    ["w-image", { "color": "light-gray", "layout/style": { "height": 220 } }],
    ["text", { "text": "**Background screen**", "font-size": "l1" }]
  ],
  ["w-overlay", { "layout/style": { "height": 792, "margin": { "top": -792, "bottom": -200 } } }],
  [
    "div",
    { "group": true, "layout/style": { "flex-direction": "column", "gap": 12, "padding": 20, "height": 200 } },
    [
      "w-shape",
      {
        "color": "white",
        "deco": "fill",
        "layout/style": { "position": "absolute", "left": 0, "top": 0, "right": 0, "bottom": 0 }
      }
    ],
    ["text", { "text": "**Sheet title**", "font-size": "l0" }],
    ["text", { "text": "Sheet content sits above the dim layer.", "font-size": "m" }],
    ["w-button", { "text": "Continue", "color": "blue", "deco": "fill", "layout/style": { "align-self": "stretch" } }]
  ]
]
```

### Progress, charts and rings

Give each `w-progress-bar` its own `value` (0 to 100) from the numbers it stands for, or every bar shows the same
half. A bar chart is a row of shapes on one baseline: pale `w-shape` bars, and a solid `shape` (`deco: "fill"`) for
the one to stand out. A ring is a solid `shape` ellipse with a white `w-shape` ellipse over it; no element draws a
partial arc, so put the amount in the ring as text and beside it as a progress bar.

```json
[
  "div",
  { "layout/style": { "flex-direction": "column", "padding": 16, "gap": 20 } },
  ["w-progress-bar", { "label": "Move 420/600", "color": "red", "value": 70 }],
  [
    "div",
    { "group": true, "layout/style": { "flex-direction": "row", "align-items": "flex-end", "gap": 12, "height": 120 } },
    ["w-shape", { "color": "silver", "deco": "fill", "layout/style": { "width": 24, "height": 60 } }],
    ["w-shape", { "color": "silver", "deco": "fill", "layout/style": { "width": 24, "height": 90 } }],
    ["shape", { "color": "green", "deco": "fill", "layout/style": { "width": 24, "height": 120 } }],
    ["w-shape", { "color": "silver", "deco": "fill", "layout/style": { "width": 24, "height": 70 } }]
  ],
  [
    "div",
    { "group": true, "layout/style": { "flex-direction": "row", "align-items": "center", "gap": 16 } },
    [
      "div",
      { "layout/style": { "width": 96, "height": 96 } },
      [
        "shape",
        {
          "shape-type": "ellipse",
          "color": "green",
          "deco": "fill",
          "layout/style": { "position": "absolute", "left": 0, "top": 0, "width": 96, "height": 96 }
        }
      ],
      [
        "w-shape",
        {
          "shape-type": "ellipse",
          "color": "white",
          "deco": "fill",
          "layout/style": { "position": "absolute", "left": 12, "top": 12, "width": 72, "height": 72 }
        }
      ],
      [
        "text",
        {
          "text": "**70%**",
          "text-align": "center",
          "layout/style": { "position": "absolute", "left": 12, "top": 38, "width": 72 }
        }
      ]
    ],
    [
      "div",
      { "layout/style": { "flex-direction": "column", "flex": 1, "gap": 8 } },
      ["text", { "text": "**Move**" }],
      ["w-progress-bar", { "color": "green", "value": 70 }]
    ]
  ]
]
```

## From a screenshot

The screenshot decides content, structure, state and relative emphasis; the rules above decide how that's drawn.

- An `iphone-14` frame's layout area is **392×792**, starting below the status bar. For a screenshot `W` px wide,
  `scale = 392 / W` (0.332 for 1179 px, 0.304 for 1290 px), and an element at `(x, y)` px lands at
  `(x · scale, y · scale − 60)`: 60 is the status bar the frame draws. Measure positions and sizes this way rather than guessing.
- Ignore the status bar, home indicator and watermarks: the frame draws the device.
- Keep partial content: a carousel's clipped next card or a header peeking at the edge stays, cut where the
  source cuts it.
- Replace brand, product and campaign names with generic ones; keep category names and functional copy.
- For several screens of one app, reuse the same nav bars, cards, sizes and accent on every screen.

## Check it

After each render, look at the frame: pass `"image": true` to `edit_wireframe`, whose reply then shows it, and compare it with
the request or the screenshot. Fix major problems with `edit_wireframe` and look again; stop after a few tries
and say what's left.

- **Major**, always fix: a `Looks:` line the picture confirms, a missing or invented control, a lost state, wrong grouping or reading order, a lost
  containing surface, metadata louder than the title, overlapping or clipped text, a floating control covering
  something it shouldn't, an icon with the wrong meaning, a card that looks like an input, a sheet without its
  backdrop.
- **Minor**, fix when cheap: a few pixels of spacing, pill vs rectangle on a tag, a different glyph with the same
  meaning.
