# Pleamar Themes

A Vitreus add-on that turns the shell's palette into theme files for the rest of
the desktop: kitty, GTK 3/4, KDE, Qt 5/6, btop, neovim, strata, opencode,
oh-my-posh, fastfetch, Pywalfox (Firefox), VS Code, umbriel, GIMP, Steam and
Zen's user CSS.

It is a **Luau add-on scene**. Vitreus pushes the palette to it as `pal_*`
facts; the add-on renders the templates in Luau and writes the app files with
`run("cp"/"mv"/"mkdir")`. There is no Python, no systemd unit and no daemon to
restart.

## Install

```sh
./install.sh
```

Then enable **Pleamar Themes** in **Vitreus > Settings > Add-ons**. It starts
with the shell and follows every theme change. To remove it, turn the switch off
and delete `~/.config/pleamar/vitreus-addons/pleamar-themes/`.

For a bundled PR into Vitreus, the folder is the add-on: copy it under
`addons/pleamar-themes/`, add a pinned entry to `addons/bundled.toml`, and run
`vitreus-sync-addons lint pleamar-themes`.

## Surface and accent mapping

A Vitreus palette is a wallpaper theme: `panel` and `tint` can be saturated
card colours. Rendering them straight into app themes paints every surface in
the wallpaper's hue. For flat Vitreus palettes the engine therefore derives
quiet dark surfaces from `deep` (12% saturation, 10% lightness) and uses the
palette's own accent roles for the touches:

- `background`, `surface`, `surface_variant`, `surface_container*` — neutral dark.
- `primary`, `secondary` — `mint` (the active palette's accent).
- `tertiary` — `mintlo`.
- `error` — `alert`.
- `on_surface`, `on_surface_variant` — the lightest authored text roles.

Noctalia-style palettes with explicit surfaces keep their authored values.
Switch Vitreus themes and the rendered apps follow.

## Templates and ownership

Every template lives in `templates/` (the source) and is embedded into
`templates.luau` for the add-on by `tools/build_templates.lua`. `catalog.luau`
lists each output; `engine.luau` renders it.

Pleamar-owned files use distinct names (`pleamar.conf`, `pleamar.css`,
`themes/pleamar.toml`, ...) and a marker; a foreign file without the marker is
left alone. Two integrations must take over the file the app actually loads:

- **GIMP** reads `~/.config/GIMP/<version>/gimp.css` automatically.
- **Steam**'s Material skin reads `css/main/colors/matugen.css`.

Both are written with `force = true`, and Noctalia's `gimp` and `steam`
community templates are disabled so they do not compete.

Pywalfox reads `~/.cache/wal/colors.json`; its native host watches the file and
pushes the colours to Firefox with no daemon. All 16 slots are filled, with a
dark `color0`, a light `color15`, and accents from the active palette.

## Add-on contract

`addon.plm` declares the `pal_*` facts and the permissions:
`files`, `files.write`, `env`, and `run: mkdir, cp, mv, cat, awww`.
`addon.luau` debounces palette changes, builds the palette from the facts,
resolves the wallpaper with `awww query`, and writes each output atomically
(copy to a temporary name, then `mv`). `engine.luau` has no I/O and is unit
tested; `tests/test_addon.lua` fakes Pleamar's APIs and checks the writes,
marker guards and the forced GIMP/Steam cases.

## Tests

```sh
lua5.4 tests/test_engine.lua
lua5.4 tests/test_addon.lua
lua5.4 tools/build_templates.lua   # regenerate templates.luau after editing templates/
```

`lua5.4` is in `extra/lua` on Arch; the add-on itself needs it only for tests,
not at runtime.

## Layout

- `addon.plm`, `addon.luau` — the Vitreus add-on scene and its logic.
- `engine.luau` — colours, palette expansion, rendering, paths (pure, no I/O).
- `catalog.luau` — output of each template.
- `templates/` — source templates; `templates.luau` is generated from them.
- `tools/build_templates.lua` — regenerates `templates.luau`.
- `tests/` — engine and add-on integration tests.
- `install.sh` — copies the add-on into `~/.config/pleamar/vitreus-addons/`.
