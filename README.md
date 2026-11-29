# Pleamar Theme Engine

A standalone colour-template engine inspired by Noctalia's theming model, built
for Pleamar shells and used first by Vitreus. It turns one palette into a
deterministic token map and renders those tokens into arbitrary application
config files, with atomic writes, idempotence and ownership guards.

It does **not** modify Pleamar core or the Vitreus checkout.

## Layout

- `engine.py` — CLI entry point (`tokens`, `render`, `templates`, `watch`).
- `pleamar_themes/colors.py` — deterministic colour maths, no dependencies.
- `pleamar_themes/palette.py` — palette loading and token expansion.
- `pleamar_themes/render.py` — template rendering, config loading, safe writes.
- `theme.toml` — example catalog with pleamar-owned output filenames.
- `templates/` — starter templates: kitty, gtk, strata, oh-my-posh, neovim.
- `pleamar/` — reusable `.plm`/`.luau` library for Pleamar scenes.
- `install.sh` — copies the catalog into `$XDG_CONFIG_HOME/pleamar-themes`.
- `systemd/` — optional user units that watch the Vitreus palette.

## Palette inputs

Two shapes are accepted:

```json
{ "ink": "#fef6f1", "deep": "#122a33", "mint": "#fff2ea", "onmint": "#10161a",
  "panel": "#296377", "tint": "#204d5c", "faint": "#f5f9fa", "mintlo": "#ffd2b7",
  "minthi": "#fff6f0", "off": "#51727d", "alert": "#ebc3b7", "wink": "#fef6f1" }
```

That is the Vitreus `palette.json`, written on every Iris wallpaper change.
Noctalia-style files with `dark`/`light` variants and `mPrimary`-style keys are
also accepted:

```json
{ "dark": { "mPrimary": "#2ec436", "mSurface": "#0c1017",
            "terminal": { "background": "#0a0d14" } },
  "light": { "mPrimary": "#00b8b3", "mSurface": "#dae6e8" } }
```

Explicit values always win. Noctalia-like names (`primary`, `surface`,
`on_surface`, `error`, ...) are aliased onto the 12 Vitreus roles, and derived
tokens (`surface_container*`, `outline_variant`, all `terminal_*`) are computed
deterministically.

## Surface and accent mapping

A flat Vitreus palette is a wallpaper theme: roles such as `panel` and `tint`
can be strongly saturated (a red card, for example). Rendering them straight
into app themes paints every surface in that hue. Instead, for flat Vitreus
palettes the engine derives quiet dark surfaces from `deep` (12% saturation,
10% lightness), and uses the palette's own accent roles for the touches:

- `background`, `surface`, `surface_variant`, `surface_container*` — neutral dark.
- `primary`, `secondary` — `mint` (the active palette's accent).
- `tertiary` — `mintlo`.
- `error` — `alert`.
- `on_surface`, `on_surface_variant` — `ink`, `faint`.

Noctalia-style palettes with explicit `mSurface`/`mPrimary` keep their authored
surfaces. The accent follows the active palette: switch Vitreus themes and the
rendered apps change with it.

## Pywalfox colour slots

Pywalfox reads 16 ANSI slots from `$XDG_CACHE_HOME/wal/colors.json`. Its dark
template maps `color0` to the browser background, `color15` to text, and
derives `textFocus` as white. It also uses `color1` when deriving the light
template, so that slot must always be dark.

The shipped Pywalfox template fills every slot: `color0`/`color1`/`color8` are
the dark background, `color15`/`color14` are a light text colour chosen from
the active palette, `color3`/`color10` the primary accent, `color5`/`color13`
the secondary accent, `color9` the error colour, and the rest are filled with
derived roles. Empty slots are never emitted.

The Pywalfox native host watches `colors.json` with inotify, so no daemon or
Noctalia binary call is needed: an atomic replace is enough to push the new
colours to Firefox.

After changing engine code, restart the watcher so it loads the new modules:

```sh
systemctl --user restart pleamar-theme-watch.service
```

## Template syntax

```
{{colors.<token>.<mode>.<format>}}
```

`mode` is `dark`, `light` or `default` (the active mode). Formats: `hex`,
`hex_stripped`, `rgb` (`r,g,b`), `rgb_csv` (`r, g, b`), `rgba`, `hsl`, `hsla`,
`red`, `green`, `blue`, `alpha`, `hue`, `saturation`, `lightness`.

Unknown tokens fail loudly instead of silently rendering an empty string.

## Catalog format

```toml
[templates.kitty]
input = "templates/kitty/pleamar.conf"
output = "$XDG_CONFIG_HOME/kitty/themes/pleamar.conf"
marker = "# pleamar-theme-engine"
pre_hook = "mkdir -p ..."
post_hook = "pkill -USR1 -x kitty"
```

`input` and `output` accept `$XDG_*`, `~`, `{{config_dir}}` and relative paths
(resolved from the config file's directory). `output` may be a list. Hooks run
with `PLEAMAR_THEME_CONFIG_DIR`, `PLEAMAR_THEME_OUTPUT` and `PLEAMAR_THEME_MODE`
in the environment. Writes are atomic and skipped when the rendered content is
unchanged.

## Coexistence with Noctalia

Every shipped template writes a **pleamar-owned** filename (`pleamar.conf`,
`pleamar.css`, `themes/pleamar.toml`). A `marker` guard prevents the engine from
overwriting a file it does not own. Application include pointers remain a human
decision: add `include themes/pleamar.conf` to `kitty.conf` or
`@import url("pleamar.css")` to `gtk.css` only when you want the switch.

## Usage

```sh
python3 engine.py tokens --palette ~/.local/share/pleamar/vitreus/palette.json \
  --token primary
python3 engine.py render --palette ~/.local/share/pleamar/vitreus/palette.json \
  --config theme.toml
python3 engine.py watch --palette ~/.local/share/pleamar/vitreus/palette.json \
  --config theme.toml
```

Run with `--dry-run` to see what would change without writing anything, or
`--only kitty` to render a single template.

## Vitreus integration

Vitreus already writes `~/.local/share/pleamar/vitreus/palette.json` on every
Iris wallpaper change. The engine watches that file; nothing in the Vitreus git
checkout is edited.

```sh
./install.sh                       # copies theme.toml + templates to $XDG_CONFIG_HOME/pleamar-themes
python3 engine.py watch \
  --palette ~/.local/share/pleamar/vitreus/palette.json \
  --config ~/.config/pleamar-themes/theme.toml
```

For a systemd user service instead of a foreground watcher:

```sh
mkdir -p ~/.config/systemd/user
cp systemd/pleamar-theme-watch.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now pleamar-theme-watch.service
```

This is a long-running watcher, not a `.path` unit: Vitreus rewrites
`palette.json` several times while switching themes, and a oneshot unit hit
systemd's start limit (5 starts in 10 s) and stopped updating. The watcher
compares mtimes and re-renders only when the file actually changes.

Enabling the unit is a separate, explicit decision; `install.sh` only does it
when called with `--enable-systemd`. Application include pointers also stay
under your control.

## Tests

```sh
python3 -m unittest discover -s tests -v
```
