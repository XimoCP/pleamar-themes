# Pleamar Themes — presentation pack

Published: repository https://github.com/XimoCP/pleamar-themes, proposal issue
https://github.com/natepayn3/Vitreus/issues/80. Nothing here is published
automatically: pushing, tagging and opening the PR are separate decisions.

## One-line pitch

Pleamar Themes is a Luau Vitreus add-on that turns the shell's palette into
theme files for the rest of the desktop — kitty, KDE, Qt, btop, Neovim, strata,
opencode, oh-my-posh, fastfetch, umbriel, Firefox (Pywalfox), VS Code, GIMP,
Steam and Zen's CSS — using the `pal_*` facts Vitreus already pushes, with a
panel that says which apps it may touch.

## Why an add-on

- No changes to `vitreus.luau`, `install.sh`, the palette writer or the core.
- The palette arrives as facts; no file watcher, no daemon, no Python.
- The scene declares its permissions: `files`, `files.write`, `env`,
  `run: mkdir, cp, mv, cat, rm, ls, awww, pkill`.
- `pleamar --check pleamarthemes.plm` is clean and `vitreus-sync-addons lint .`
  passes.

## PR draft

Title: `Add-on: Pleamar Themes — app colour themes from the Vitreus palette`

Body:

> **What**
>
> A new bundled add-on, `addons/pleamar-themes/`, that renders app theme files
> from the palette Vitreus pushes as `pal_*` facts. It covers kitty, KDE, Qt
> 5/6, btop, Neovim, strata, opencode, oh-my-posh, fastfetch, umbriel, Pywalfox,
> VS Code, GIMP, Steam and Zen's CSS.
>
> **The panel**
>
> A drawer with one `PSwitch` per app, drawn to `addons/_template_drawer/STYLE.md`
> (pencil switches, the shell's margins, the content arriving as the Control
> Center's does). The choices are kept in the add-on's data folder
> (`settings.json`), so they survive a restart. GIMP, Steam and Pywalfox start
> off: they are the three that take over a file the person may own.
>
> **Never overwriting a file it did not write**
>
> Every output carries a marker and a file without it is left alone. GIMP,
> Steam and Pywalfox have to own a file the app loads by name, so the first
> write copies the original to `<file>.pleamar-orig` once; **Restore originals**
> in the panel puts them back and removes a file the add-on created where there
> was no original. (Vitreus stops an add-on's scene when its switch goes off, so
> the add-on cannot run code at that moment; the panel button and the README say
> so.) GIMP's version is read from `~/.config/GIMP/`, Steam and Zen are only
> written when they are found.
>
> **Light themes**
>
> The mode comes from the palette (`tint`): Paper and Milk get near-white
> surfaces derived from the tint with the palette's ink as text; the VS Code
> theme's `type` and its manifest's `uiTheme` follow the same decision.
>
> **Leftovers from the Noctalia port**
>
> Zen writes into the profile's `chrome/` folder, not `~/.cache/noctalia/`. VS
> Code gets a real extension: `package.json` with a `contributes.themes` entry
> beside the theme JSON. GTK is dropped: Vitreus already writes
> `gtk-3.0/gtk.css` and `gtk-4.0/gtk.css` from the same palette, and the README
> says so.
>
> **README**
>
> A table per app: the file it writes, what to set once, and whether it changes
> live. btop is the one that reloads by itself: the add-on sends it `SIGUSR1`
> (`pkill -USR1 -x btop` is the only `pkill` it runs).
>
> **`templates.luau`**
>
> It is generated from `templates/` by `tools/build_templates.lua`. It has to
> stay in the tree: `vitreus-sync-addons` fetches the repository tarball at the
> pinned commit, so a file built only at release time would not reach the
> bundled copy. CI runs the generator and fails if the two drift, and the README
> says which files to read instead of the generated one.
>
> **Testing**
>
> - `pleamar --check pleamarthemes.plm`: ok
> - `vitreus-sync-addons lint pleamar-themes`: passes
> - `lua5.4 tests/test_engine.lua`, `tests/test_addon.lua` and
>   `tests/test_addon_takeover.lua`: pass
> - Live on pleamar 0.7.31: switching to Paper renders light files (kitty
>   `#f3f3f1`, VS Code `type: light`, GIMP `#f9f9f8`) and switching back restores
>   the dark ones; the panel draws on the monitor the shell names only.
>
> **Notes**
>
> The add-on is a background scene with a panel: it draws nothing while the
> panel is shut. The repo also carries the source templates, the generator, the
> Lua tests and a screenshot.

## Publish checklist

1. Decide the `author` line in `addon.toml` and the README credit.
2. Tag the release (`v0.2.0`) and publish it as a GitHub Release.
3. Fork Vitreus, add `addons/pleamar-themes/` plus the `bundled.toml` entry
   pinned to the tag and the full sha.
4. Run `vitreus-sync-addons lint pleamar-themes` and `pleamar --check`.
5. Open the PR with the body above.

## What is deliberately not in the PR

- No systemd unit.
- No Python.
- No GTK target (Vitreus's own skin writes GTK from the same palette).
- No changes to application include pointers: those are the user's choice.
