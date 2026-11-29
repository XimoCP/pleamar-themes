# Pleamar Themes — presentation pack

Published: repository https://github.com/XimoCP/pleamar-themes (tag `v0.1.0`),
proposal issue https://github.com/natepayn3/Vitreus/issues/80.

Everything needed to propose the add-on to Vitreus. Nothing here is published
automatically: pushing, creating the repository and opening the issue/PR are
separate, explicit decisions.

## One-line pitch

Pleamar Themes is a Luau Vitreus add-on that turns the shell's palette into
theme files for the rest of the desktop — kitty, GTK, KDE, Qt, btop, neovim,
strata, opencode, oh-my-posh, fastfetch, Firefox (Pywalfox), VS Code, umbriel,
GIMP, Steam and Zen's CSS — using the `pal_*` facts Vitreus already pushes.

## Why an add-on

- No changes to `vitreus.luau`, `install.sh`, the palette writer or the core.
- The palette arrives as facts; no file watcher, no daemon, no Python.
- The scene declares its permissions: `files`, `files.write`, `env`,
  `run: mkdir, cp, mv, cat, awww`.
- `pleamar --check addon.plm` is clean and `vitreus-sync-addons lint .` passes.

## Issue draft (open this first)

Title: `Add-on: Pleamar Themes — app colour themes from the Vitreus palette`

Body:

> Vitreus already computes a palette from the wallpaper (Iris) or a theme, and
> pushes it to add-ons as `pal_*` facts. This add-on uses those facts to render
> theme files for the applications around the shell, so a theme change reaches
> the terminal, GTK, Qt, KDE, editors, Firefox and the rest without a daemon.
>
> It is an add-on, not a core change: no edits to `vitreus.luau`, `install.sh`
> or the palette writer. It declares its permissions (`files`, `files.write`,
> `env`, `run: mkdir, cp, mv, cat, awww`) and writes only files it owns, with a
> marker; GIMP (`gimp.css`) and Steam (`colors/matugen.css`) are the two files an
> app loads by name, so those two are taken over explicitly.
>
> Repo: https://github.com/XimoCP/pleamar-themes
>
> Would you be open to bundling it under `addons/pleamar-themes/` with a pinned
> entry in `bundled.toml`? I can send the PR with the folder, the pin, the lint
> result and the test notes.

## PR draft

Title: `Add-on: Pleamar Themes — app colour themes from the Vitreus palette`

Body:

> **What**
>
> A new bundled add-on, `addons/pleamar-themes/`, that renders app theme files
> from the palette Vitreus pushes as `pal_*` facts. It covers kitty, GTK 3/4,
> KDE, Qt 5/6, btop, neovim, strata, opencode, oh-my-posh, fastfetch, Pywalfox,
> VS Code, umbriel, GIMP, Steam and Zen's CSS.
>
> **Why an add-on**
>
> The palette already reaches running add-ons as facts. The add-on renders in
> Luau and writes with `run("cp"/"mv"/"mkdir")`; no core edits, no daemon, no
> external interpreter. Permissions: `files`, `files.write`, `env`,
> `run: mkdir, cp, mv, cat, awww`.
>
> **Ownership**
>
> Every output uses a Pleamar-owned name and a marker. GIMP and Steam are the
> exceptions: GIMP auto-loads `~/.config/GIMP/<version>/gimp.css` and Steam's
> Material skin loads `colors/matugen.css`, so the add-on takes those two over
> explicitly (`force = true`).
>
> **Testing**
>
> - `pleamar --check addon.plm`: ok
> - `vitreus-sync-addons lint pleamar-themes`: passes
> - `lua5.4 tests/test_engine.lua` and `lua5.4 tests/test_addon.lua`: pass
> - Live: switching theme with `pleamar --say vitreus "emit theme_pick N"`
>   regenerates kitty, GIMP, Steam and Pywalfox; switching back restores them.
>
> **Pleamar version**
>
> Tested with `pleamar 0.7.31` / language 0.9.
>
> **Notes**
>
> The add-on is a background scene: it draws nothing and only needs the
> palette. The repo also carries the source templates, a generator for the
> embedded `templates.luau`, and the Lua tests.

## Publish checklist

1. Create the public repository (MIT, no push yet).
2. Replace `https://github.com/XimoCP/pleamar-themes` in this file and in `addon.toml`.
3. Push the branch and tag `v0.1.0`.
4. Open the issue in `natepayn3/Vitreus` with the draft above.
5. After a positive reply, fork Vitreus, add `addons/pleamar-themes/` plus the
   `bundled.toml` entry pinned to `v0.1.0` and the full sha, and run
   `vitreus-sync-addons lint pleamar-themes` and `pleamar --check`.
6. Open the PR with the body above.

## What is deliberately not in the PR

- No systemd unit.
- No Python.
- No changes to application include pointers: those are the user's choice.
