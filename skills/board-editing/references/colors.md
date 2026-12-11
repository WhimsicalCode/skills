# Color Reference

## Built-In Colors

These color keywords work everywhere (shapes, notes, connectors, flowchart nodes/edges, groups):

| Keyword       | Description           |
| ------------- | --------------------- |
| `blue`        | Blue                  |
| `red`         | Red                   |
| `green`       | Green                 |
| `orange`      | Orange                |
| `purple`      | Purple                |
| `yellow`      | Yellow                |
| `silver`      | Gray/silver           |
| `none`        | No fill (transparent) |
| `default`     | Default/dark          |
| `light-gray`  | Light gray            |
| `whimsy-blue` | Whimsical brand blue  |

## Color Aliases

Common names are auto-resolved to Whimsical keywords:

| You Write           | Resolves To   |
| ------------------- | ------------- |
| `gray` / `grey`     | `silver`      |
| `pink`              | `purple`      |
| `violet`            | `purple`      |
| `indigo`            | `whimsy-blue` |
| `mint`              | `green`       |
| `crimson`           | `pale-red`    |
| `slate` / `dark`    | `default`     |
| `smoke` / `grey-10` | `light-gray`  |
| `light-yellow`      | `yellow`      |

## Sticky Note Colors

Sticky notes support a broader palette:

`yellow` (default), `blue`, `green`, `red`, `orange`, `purple`, `white`, `dark-purple`, `dark-green`, `brown`, `pale-red`

## Table Cell Colors

Table cells accept the same values as everything else: built-in names, hex strings, and `custom-*` palette keys.

With `deco`: `fill` (solid background) or `outline` (tinted background).

## Board-Specific Palette

Each board may have a custom color palette. Use `fetch` with `detail: "detailed"` to see the board's available palette colors. A `custom-<id>` key from that listing can be passed anywhere a `color` is accepted. Keys are validated on write: a `custom-*` key that doesn't exist on the board's palette is rejected with the board's actual swatch list.

## Hex Color Input

You may pass any CSS hex string (`#7D82B8`, `#FFFF00`, `#abc`) anywhere a `color` is accepted:

- The exact hex you pass is what gets rendered: it is **not** snapped to a nearby built-in or palette color.
- On write, the hex is registered as a custom swatch on the board's palette and the object stores the swatch's `custom-*` key, so the color stays linked to the palette and the user can edit or reuse it via the editor's color picker. Fetching the object back returns the `custom-*` key, not the hex.
- Text contrast (light vs. dark label text on top of the fill) is computed automatically from the hex's luminance, so e.g. `#FFFF00` correctly gets dark text and `#0A1F44` gets light text.

The palette holds at most 40 custom swatches. When it's full, a new hex is rejected with an error listing the existing `custom-*` keys; reuse one of those (or a built-in name) instead. To repair an object that still stores a raw hex (written before key-linking existed), re-set its color via a normal update op, and the write normalizes it to a palette key.

Malformed hex (e.g. `#zzzzzz`) is rejected with a hint. Use named keywords when a built-in fits the design; reach for hex when you need a brand color or a custom palette not yet on the board.

## Tips

- Color aliases are resolved automatically: use whichever name feels natural
- Flowchart nodes default to `fill` deco when colored, `outline` when `none`
- Use `silver` for neutral/background elements
- Color connectors differently when paths cross for visual distinction
