#!/usr/bin/env bash
# Install the Pleamar Themes add-on for Vitreus. It writes only the add-on
# folder; enable it in Settings > Add-ons. No systemd unit, no Python.
set -euo pipefail

src="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
dest="${XDG_CONFIG_HOME:-$HOME/.config}/pleamar/vitreus-addons/pleamar-themes"

mkdir -p "$dest"
for file in addon.toml addon.plm addon.luau engine.luau catalog.luau \
            templates.luau addon-palette.plm addon-pencil.plm LICENSE README.md; do
    cp "$src/$file" "$dest/$file"
done

printf 'Installed in %s\n' "$dest"
printf 'Enable it in Vitreus: Settings > Add-ons > Pleamar Themes.\n'
printf 'Then it follows every theme change without a restart.\n'
