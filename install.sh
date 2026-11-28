#!/usr/bin/env bash
# Install the engine's catalog and templates into the user's config directory.
# This only writes ~/.config/pleamar-themes by default. It never enables a
# systemd unit or changes any application's include pointers.
set -euo pipefail

src="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
dest="${XDG_CONFIG_HOME:-$HOME/.config}/pleamar-themes"

mkdir -p "$dest/templates"
cp -R "$src/templates/." "$dest/templates/"
cp "$src/theme.toml" "$dest/theme.toml"
chmod +x "$src/engine.py"

printf 'Installed engine catalog in %s\n' "$dest"
printf 'Next: review theme.toml, then run:\n'
printf '  python3 %s/engine.py render --palette %s/.local/share/pleamar/vitreus/palette.json --config %s/theme.toml\n' \
    "$src" "$HOME" "$dest"

if [[ "${1:-}" == "--enable-systemd" ]]; then
    unit_dir="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"
    mkdir -p "$unit_dir"
    if [ -f "$unit_dir/pleamar-theme-watch.path" ]; then
        systemctl --user disable --now pleamar-theme-watch.path 2>/dev/null || true
        rm -f "$unit_dir/pleamar-theme-watch.path"
    fi
    cp "$src/systemd/pleamar-theme-watch.service" "$unit_dir/"
    systemctl --user daemon-reload
    systemctl --user enable --now pleamar-theme-watch.service
    printf 'Enabled pleamar-theme-watch.service\n'
fi
