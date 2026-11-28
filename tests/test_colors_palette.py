import os
import tempfile
import unittest

from pleamar_themes.colors import hex_to_rgb, rgb_to_hex, mix, rgb_csv, rgb_csv_spaced, rgba, luminance
from pleamar_themes.palette import Palette


class ColorMathTests(unittest.TestCase):
    def test_hex_roundtrip_and_shorthand(self):
        self.assertEqual(hex_to_rgb("#fff"), (255, 255, 255))
        self.assertEqual(hex_to_rgb("#122a33"), (0x12, 0x2a, 0x33))
        self.assertEqual(rgb_to_hex((18, 42, 51)), "#122a33")

    def test_mix_is_deterministic_and_symmetric(self):
        self.assertEqual(mix("#000000", "#ffffff", 0.5), "#808080")
        self.assertEqual(mix("#000000", "#ffffff", 0.25), "#404040")
        self.assertEqual(mix("#ffffff", "#000000", 0.75), "#404040")

    def test_formats(self):
        self.assertEqual(rgb_csv("#122a33"), "18,42,51")
        self.assertEqual(rgb_csv_spaced("#122a33"), "18, 42, 51")
        self.assertEqual(rgba("#122a33", 128), "18,42,51,128")
        self.assertGreater(luminance("#ffffff"), luminance("#000000"))


class PaletteTests(unittest.TestCase):
    def test_vitreus_flat_palette_fills_both_variants(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "palette.json")
            with open(path, "w") as f:
                f.write('{"ink":"#fef6f1","deep":"#122a33","mint":"#fff2ea",'
                        '"onmint":"#10161a","panel":"#296377","tint":"#204d5c",'
                        '"faint":"#f5f9fa","mintlo":"#ffd2b7","minthi":"#fff6f0",'
                        '"off":"#51727d","alert":"#ebc3b7","wink":"#fef6f1"}')
            p = Palette.from_file(path, "dark")
        from pleamar_themes.colors import desaturate, luminance
        self.assertEqual(p.token("ink"), "#fef6f1")
        self.assertEqual(p.token("background"), desaturate("#122a33", 0.12, 0.10))
        self.assertLess(luminance(p.token("surface")), 40)
        self.assertEqual(p.token("primary"), "#fff2ea")
        self.assertEqual(p.token("terminal_background"), p.token("background"))
        self.assertEqual(p.token("surface_container"), mix(p.token("surface"), p.token("background"), 0.25))
        self.assertEqual(p.token("ink", "light"), "#fef6f1")
        self.assertNotEqual(p.token("tertiary"), p.token("error"))

    def test_noctalia_style_variants_and_aliases(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "pal.json")
            with open(path, "w") as f:
                f.write('{"dark":{"mPrimary":"#2ec436","mSurface":"#0c1017",'
                        '"terminal":{"background":"#0a0d14","foreground":"#d8e0ff"}},'
                        '"light":{"mPrimary":"#00b8b3","mSurface":"#dae6e8"}}')
            p = Palette.from_file(path, "dark")
        self.assertEqual(p.token("primary"), "#2ec436")
        self.assertEqual(p.token("primary", "light"), "#00b8b3")
        self.assertEqual(p.token("surface"), "#0c1017")
        self.assertEqual(p.token("terminal_background"), "#0a0d14")
        self.assertEqual(p.token("terminal_foreground"), "#d8e0ff")

    def test_unknown_token_raises(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "p.json")
            with open(path, "w") as f:
                f.write('{"ink":"#ffffff"}')
            p = Palette.from_file(path, "dark")
        with self.assertRaises(KeyError):
            p.token("does_not_exist")

    def test_resolve_mode_fallback(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "p.json")
            with open(path, "w") as f:
                f.write('{"dark":{"ink":"#000000"}}')
            p = Palette.from_file(path, "light")
        self.assertEqual(p.token("ink", "light"), "#000000")


if __name__ == "__main__":
    unittest.main()
