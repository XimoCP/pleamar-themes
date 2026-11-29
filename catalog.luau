-- The templates this add-on owns. `file` is the source; tools/build_templates.lua
-- regenerates templates.luau from them. Keep both in sync before a release.
return {
    { id = "kitty", input = "kitty/pleamar", file = "templates/kitty/pleamar.conf", output = "$XDG_CONFIG_HOME/kitty/themes/pleamar.conf", marker = "# pleamar-theme-engine" },
    { id = "gtk3", input = "gtk/pleamar", file = "templates/gtk/pleamar.css", output = "$XDG_CONFIG_HOME/gtk-3.0/pleamar.css", marker = "/* pleamar-theme-engine */" },
    { id = "gtk4", input = "gtk/pleamar", file = "templates/gtk/pleamar.css", output = "$XDG_CONFIG_HOME/gtk-4.0/pleamar.css", marker = "/* pleamar-theme-engine */" },
    { id = "strata", input = "strata/pleamar", file = "templates/strata/pleamar.toml", output = "$XDG_CONFIG_HOME/strata/themes/pleamar.toml", marker = "# pleamar-theme-engine" },
    { id = "neovim", input = "neovim/pleamar", file = "templates/neovim/pleamar.lua", output = "$XDG_CONFIG_HOME/nvim/lua/pleamar.lua", marker = "-- pleamar-theme-engine" },
    { id = "btop", input = "btop/pleamar", file = "templates/btop/pleamar.theme", output = "$XDG_CONFIG_HOME/btop/themes/pleamar.theme", marker = "# pleamar-theme-engine" },
    { id = "kcolorscheme", input = "kde/pleamar", file = "templates/kde/pleamar.colors", output = "$XDG_DATA_HOME/color-schemes/pleamar.colors", marker = "# pleamar-theme-engine" },
    { id = "qt", input = "qt/pleamar", file = "templates/qt/pleamar.conf", output = { "$XDG_CONFIG_HOME/qt5ct/colors/pleamar.conf", "$XDG_CONFIG_HOME/qt6ct/colors/pleamar.conf" }, marker = "# pleamar-theme-engine" },
    { id = "opencode", input = "opencode/pleamar", file = "templates/opencode/pleamar.json", output = "$XDG_CONFIG_HOME/opencode/themes/pleamar.json", marker = "\"__engine\": \"pleamar-theme-engine\"" },
    { id = "oh_my_posh", input = "oh-my-posh/pleamar-palette", file = "templates/oh-my-posh/pleamar-palette.json", output = "$XDG_CONFIG_HOME/oh-my-posh/pleamar-palette.json", marker = "\"__engine\": \"pleamar-theme-engine\"" },
    { id = "fastfetch", input = "fastfetch/pleamar", file = "templates/fastfetch/pleamar.jsonc", output = "$XDG_CONFIG_HOME/fastfetch/themes/pleamar.jsonc", marker = "// pleamar-theme-engine" },
    { id = "umbriel", input = "umbriel/pleamar", file = "templates/umbriel/pleamar.toml", output = "$XDG_CONFIG_HOME/umbriel/pleamar.toml", marker = "# pleamar-theme-engine" },
    { id = "gimp", input = "gimp/pleamar", file = "templates/gimp/pleamar.css", output = "$XDG_CONFIG_HOME/GIMP/3.2/gimp.css", marker = "/* pleamar-theme-engine */", force = true },
    { id = "steam", input = "steam/pleamar", file = "templates/steam/pleamar.css", output = "$HOME/.steam/steam/steamui/skins/Material-Theme/css/main/colors/matugen.css", marker = "/* pleamar-theme-engine */", force = true },
    { id = "zen_chrome", input = "zen-browser/pleamar-userChrome", file = "templates/zen-browser/pleamar-userChrome.css", output = "$XDG_CACHE_HOME/noctalia/zen-browser/pleamar-userChrome.css", marker = "/* pleamar-theme-engine */" },
    { id = "zen_content", input = "zen-browser/pleamar-userContent", file = "templates/zen-browser/pleamar-userContent.css", output = "$XDG_CACHE_HOME/noctalia/zen-browser/pleamar-userContent.css", marker = "/* pleamar-theme-engine */" },
    { id = "vscode", input = "vscode/pleamar", file = "templates/vscode/pleamar.json", output = "$HOME/.vscode/extensions/pleamar.pleamartheme-1.0.0/themes/pleamar-color-theme.json", marker = "// pleamar-theme-engine" },
    { id = "pywalfox", input = "pywalfox/pleamar", file = "templates/pywalfox/pleamar.json", output = "$XDG_CACHE_HOME/wal/colors.json" },
}
