"""Palette loading and token expansion.

Accepts two input shapes:

* Vitreus ``palette.json``: a flat map of 12 roles (ink, faint, mint, ...).
* Noctalia-style palettes: ``{"dark": {...}, "light": {...}}`` with either
  ``mPrimary`` camelCase keys or snake_case keys, and an optional nested
  ``terminal`` block.

Both are expanded into one deterministic token namespace with
``{{colors.<token>.<mode>.<format>}}`` templates in mind.
"""

import json
import re

from .colors import desaturate, format_color, hex_to_rgb, luminance, mix

VITREUS_ROLES = (
    "ink", "faint", "mint", "mintlo", "minthi", "onmint", "tint",
    "panel", "deep", "off", "alert", "wink",
)

# Noctalia-like names mapped onto Vitreus roles. Explicit values always win.
ALIASES = {
    "background": "deep",
    "surface": "panel",
    "surface_variant": "tint",
    "on_surface": "ink",
    "on_surface_variant": "faint",
    "primary": "mint",
    "on_primary": "onmint",
    "primary_container": "mintlo",
    "on_primary_container": "minthi",
    "secondary": "wink",
    "on_secondary": "onmint",
    "tertiary": "alert",
    "on_tertiary": "onmint",
    "error": "alert",
    "on_error": "onmint",
    "outline": "off",
    "shadow": "deep",
    "hover": "mintlo",
    "on_hover": "onmint",
}

CAMEL = re.compile(r"(?<!^)(?=[A-Z])")


def snake(name):
    out = CAMEL.sub("_", name).lower()
    if out.startswith("m_"):
        out = out[2:]
    return out.replace("__", "_")


def expand(raw):
    """Turn one variant's authored roles into the full token map."""
    flat_vitreus = "deep" in raw and "panel" in raw
    tokens = {}
    for key, value in raw.items():
        if key == "terminal" or not isinstance(value, str):
            continue
        try:
            hex_to_rgb(value)
        except ValueError:
            continue
        tokens[snake(key)] = value.lower()

    for target, source in ALIASES.items():
        if target not in tokens and source in tokens:
            tokens[target] = tokens[source]

    # A Vitreus palette is a wallpaper theme: `panel` can be a saturated
    # surface (a red card, for example). App themes want dark, quiet surfaces
    # with the palette's colours used as accents instead. Explicit Noctalia
    # palettes keep their authored surfaces.
    if flat_vitreus and tokens.get("deep"):
        neutral = desaturate(tokens["deep"], 0.12, 0.10)
        tokens["background"] = neutral
        tokens["surface"] = mix(neutral, "#ffffff", 0.05)
        tokens["surface_variant"] = mix(neutral, "#ffffff", 0.10)
        tokens["secondary"] = tokens.get("mint") or tokens.get("wink") or neutral
        tokens["tertiary"] = tokens.get("mintlo") or tokens.get("mint") or neutral

        # On dark surfaces the text must be light. A wallpaper-derived palette
        # can have a dark `ink` (when the wallpaper is light), so pick the
        # lightest authored role instead of trusting its name.
        lights = [c for c in (tokens.get("ink"), tokens.get("faint"),
                              tokens.get("wink"), tokens.get("onmint")) if c]
        if lights:
            lights.sort(key=luminance)
            tokens["on_surface"] = lights[-1]
            tokens["on_background"] = lights[-1]
            tokens["on_surface_variant"] = lights[-2] if len(lights) > 1 else lights[-1]

    surface = tokens.get("surface", tokens.get("panel"))
    background = tokens.get("background", tokens.get("deep"))
    outline = tokens.get("outline", tokens.get("off"))
    on_surface = tokens.get("on_surface", tokens.get("ink"))
    if surface and background:
        tokens.setdefault("surface_container", mix(surface, background, 0.25))
        tokens.setdefault("surface_container_low", mix(surface, background, 0.12))
        tokens.setdefault("surface_container_high", mix(surface, tokens.get("mintlo", surface), 0.12))
        tokens.setdefault("surface_container_highest", mix(surface, tokens.get("mintlo", surface), 0.25))
    if outline and background:
        tokens.setdefault("outline_variant", mix(outline, background, 0.5))

    # Roles used by Noctalia's shipped app templates that are not authored in
    # a 12-role Vitreus palette. All derived deterministically.
    primary = tokens.get("primary")
    secondary = tokens.get("secondary")
    tertiary = tokens.get("tertiary")
    error = tokens.get("error")
    if on_surface:
        tokens.setdefault("on_background", on_surface)
    if surface and primary:
        tokens.setdefault("surface_bright", mix(surface, primary, 0.05))
    if surface and background:
        tokens.setdefault("surface_container_lowest", mix(surface, background, 0.4))
    for role, colour in (("primary", primary), ("secondary", secondary),
                         ("tertiary", tertiary), ("error", error)):
        if colour and background:
            tokens.setdefault(role + "_fixed_dim", mix(colour, background, 0.15))
            tokens.setdefault(role + "_container", mix(colour, background, 0.75))
            tokens.setdefault("on_" + role + "_container",
                              tokens.get("on_" + role, on_surface))
    if secondary:
        tokens.setdefault("secondary_fixed", mix(secondary, surface or background, 0.1))
        if tokens.get("secondary_fixed_dim") is None:
            tokens["secondary_fixed_dim"] = mix(secondary, background or surface, 0.15)

    term = raw.get("terminal", {})
    if isinstance(term, dict):
        for key, value in term.items():
            if isinstance(value, str):
                tokens["terminal_" + snake(key)] = value.lower()
            elif isinstance(value, dict):
                for name, colour in value.items():
                    if isinstance(colour, str):
                        tokens["terminal_%s_%s" % (snake(key), snake(name))] = colour.lower()

    defaults = {
        "terminal_background": background,
        "terminal_foreground": on_surface,
        "terminal_cursor": tokens.get("primary"),
        "terminal_cursor_text": tokens.get("on_primary"),
        "terminal_selection_bg": tokens.get("surface_container_highest"),
        "terminal_selection_fg": tokens.get("on_surface_variant"),
        "terminal_normal_black": background,
        "terminal_normal_red": tokens.get("error"),
        "terminal_normal_green": tokens.get("hover"),
        "terminal_normal_yellow": tokens.get("primary_container"),
        "terminal_normal_blue": outline,
        "terminal_normal_magenta": tokens.get("tertiary"),
        "terminal_normal_cyan": tokens.get("secondary"),
        "terminal_normal_white": tokens.get("on_surface_variant"),
    }
    for name, value in defaults.items():
        if value and name not in tokens:
            tokens[name] = value
    for idx, name in enumerate(sorted(k for k in tokens if k.startswith("terminal_normal_"))):
        bright = "terminal_bright_" + name[len("terminal_normal_"):]
        tokens.setdefault(bright, mix(tokens[name], on_surface or "#ffffff", 0.35))
    return tokens


class Palette:
    def __init__(self, variants, active="dark"):
        self.variants = {mode: expand(raw) for mode, raw in variants.items()}
        if not self.variants:
            raise ValueError("empty palette")
        self.active = active if active in self.variants else next(iter(self.variants))

    @classmethod
    def from_file(cls, path, mode="dark"):
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if "dark" in data or "light" in data:
            variants = {k: v for k, v in data.items() if isinstance(v, dict) and k in ("dark", "light")}
            for needed in ("dark", "light"):
                if needed not in variants:
                    variants[needed] = variants.get("dark") or variants.get("light") or {}
        else:
            variants = {"dark": data, "light": data}
        return cls(variants, mode)

    def token(self, name, mode="default", fmt="hex"):
        resolved = self.active if mode == "default" else mode
        variant = self.variants.get(resolved)
        if variant is None:
            variant = self.variants.get(self.active) or next(iter(self.variants.values()))
        if name not in variant:
            raise KeyError("unknown colour token: %s" % name)
        return format_color(variant[name], fmt)

    def tokens(self, mode="default"):
        resolved = self.active if mode == "default" else mode
        return dict(self.variants.get(resolved) or self.variants[self.active])
