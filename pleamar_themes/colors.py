"""Small deterministic colour helpers. No third-party dependencies."""

import colorsys

_HEX_DIGITS = set("0123456789abcdefABCDEF")


def hex_to_rgb(value):
    s = str(value).strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6 or any(c not in _HEX_DIGITS for c in s):
        raise ValueError("not a hex colour: %r" % (value,))
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def rgb_to_hex(rgb):
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(c))) for c in rgb)


def mix(first, second, amount):
    """Linear blend in RGB space. amount=0 -> first, amount=1 -> second."""
    a, b = hex_to_rgb(first), hex_to_rgb(second)
    t = max(0.0, min(1.0, float(amount)))
    return rgb_to_hex(tuple(round(x + (y - x) * t) for x, y in zip(a, b)))


def rgb_csv(value):
    return ",".join(str(c) for c in hex_to_rgb(value))


def rgb_csv_spaced(value):
    return ", ".join(str(c) for c in hex_to_rgb(value))


def rgba(value, alpha=255):
    return "%s,%d" % (rgb_csv(value), int(alpha))


def luminance(value):
    r, g, b = hex_to_rgb(value)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def hsl(value):
    r, g, b = (c / 255 for c in hex_to_rgb(value))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return "%d,%d%%,%d%%" % (round(h * 360), round(s * 100), round(l * 100))


def desaturate(value, saturation=0.12, max_lightness=0.10):
    """Quiet hue: low saturation and capped lightness, for dark app surfaces."""
    r, g, b = (c / 255 for c in hex_to_rgb(value))
    h, _, _ = colorsys.rgb_to_hls(r, g, b)
    r2, g2, b2 = colorsys.hls_to_rgb(h, max_lightness, saturation)
    return rgb_to_hex(tuple(round(c * 255) for c in (r2, g2, b2)))


def format_color(value, fmt="hex"):
    r, g, b = hex_to_rgb(value)
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    parts = {
        "hex": lambda: value.lower(),
        "hex_stripped": lambda: value.lower().lstrip("#"),
        "rgb": lambda: rgb_csv(value),
        "rgb_csv": lambda: rgb_csv_spaced(value),
        "rgba": lambda: rgba(value),
        "hsl": lambda: hsl(value),
        "hsla": lambda: "%s,1" % hsl(value),
        "red": lambda: str(r),
        "green": lambda: str(g),
        "blue": lambda: str(b),
        "alpha": lambda: "255",
        "hue": lambda: str(round(h * 360)),
        "saturation": lambda: str(round(s * 100)),
        "lightness": lambda: str(round(l * 100)),
    }
    if fmt not in parts:
        raise ValueError("unknown colour format: %r" % (fmt,))
    return parts[fmt]()
