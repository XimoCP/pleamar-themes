# Reusable Pleamar theme library

This folder is the Pleamar-side adapter. It needs no core change and no
permission to write outside a scene's own folder.

## Files

- `theme.plm` — `library Theme` with 12 base colours read from `th_*` facts and
  the derived tokens (`background`, `surface`, `primary`, `surface_container*`,
  `outline_variant`, ...).
- `theme.luau` — helpers for a scene's logic: `channels(hex)`,
  `fact_lines(palette, prefix)` and `push(scene, palette, prefix)`.
- `theme-smoke.plm` — a minimal scene that imports the library; used by
  `pleamar --check` in the test suite.

## Use it in a scene

Put the import **before** the scene declaration, then declare the facts and use
the tokens unprefixed (library `let`s are shared in the importing scene):

```
import "theme.plm"

scene MyShell {
    fact th_ink_r = 0.996
    fact th_ink_g = 0.965
    fact th_ink_b = 0.945
    // ... the other 33 facts

    surface { size: 300, 60 }
    body { color: primary
        box { at: 150, 30; size: 280, 50; corner: 8 }
    }
}
```

Generate the fact block from a Vitreus palette:

```sh
python3 ../engine.py facts --palette ~/.local/share/pleamar/vitreus/palette.json
```

To push a new palette into a running scene without reloading it:

```sh
python3 ../engine.py facts --palette palette.json --say MyShell | sh
```

or, from the scene's own logic, `require("theme").push("MyShell", palette)`.
That call needs the scene's `permissions { services: "say:MyShell" }`.
Changing a fact repaints the scene immediately; no file is rewritten.

## Why facts instead of a generated `.plm`

Pleamar's `rgb(r, g, b)` exists exactly for this: it lets logic hand over a
colour discovered at runtime (for example from a wallpaper) without rewriting a
file and reloading the scene. Vitreus already uses this pattern in its
`palette-live.plm`. Separate programs that cannot see a scene's facts (a lock
screen, for example) should keep importing a generated library file; the
standalone engine's `render` command covers those.
