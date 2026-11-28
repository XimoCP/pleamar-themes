import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from pleamar_themes.palette import Palette
from pleamar_themes.render import apply_config, load_config, render, write_output

ENGINE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "engine.py")


class RenderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        p = os.path.join(self.root, "palette.json")
        with open(p, "w") as f:
            f.write('{"ink":"#fef6f1","deep":"#122a33","mint":"#fff2ea",'
                    '"onmint":"#10161a","panel":"#296377","tint":"#204d5c",'
                    '"faint":"#f5f9fa","mintlo":"#ffd2b7","minthi":"#fff6f0",'
                    '"off":"#51727d","alert":"#ebc3b7","wink":"#fef6f1"}')
        self.palette = Palette.from_file(p, "dark")

    def test_render_modes_and_formats(self):
        text = ("bg={{colors.background.default.hex}}\n"
                "fg={{colors.ink.light.hex_stripped}}\n"
                "rgb={{colors.primary.dark.rgb}}\n")
        out = render(text, self.palette)
        self.assertEqual(out, "bg=#122a33\nfg=fef6f1\nrgb=255,242,234\n")

    def test_all_noctalia_template_tokens_are_available(self):
        tokens = self.palette.tokens()
        for name in ("on_background", "surface_container_lowest", "surface_bright",
                     "primary_fixed_dim", "secondary_fixed", "secondary_fixed_dim",
                     "tertiary_fixed_dim", "secondary_container", "tertiary_container",
                     "error_container", "on_secondary_container",
                     "on_tertiary_container", "on_error_container"):
            self.assertIn(name, tokens)

    def test_render_unknown_token_is_explicit(self):
        with self.assertRaises(KeyError):
            render("x={{colors.nope.default.hex}}", self.palette)

    def test_image_placeholder(self):
        from pleamar_themes.render import resolve_image
        self.assertEqual(render("wall={{image}}", self.palette, image="/tmp/w.jpg"),
                         "wall=/tmp/w.jpg")
        self.assertEqual(
            resolve_image("printf '%s' '{\"a\":[{\"displaying\":{\"image\":\"/tmp/w.jpg\"}}]}'"),
            "/tmp/w.jpg")

    def test_set_alpha_filter(self):
        out = render("x={{colors.primary.default.hex | set_alpha: 0.3}}", self.palette)
        self.assertEqual(out, "x=255,242,234,76")

    def test_write_output_is_atomic_idempotent_and_marker_guarded(self):
        target = os.path.join(self.root, "sub", "theme.conf")
        first = write_output(target, "marker\nbody\n", marker="marker")
        self.assertEqual(first, "written")
        self.assertEqual(Path(target).read_text(), "marker\nbody\n")
        self.assertEqual(write_output(target, "marker\nbody\n", marker="marker"), "unchanged")
        with open(target, "w") as f:
            f.write("foreign content\n")
        self.assertEqual(write_output(target, "other\n", marker="marker"), "skipped")
        self.assertEqual(write_output(target, "other\n", marker="marker", force=True), "written")

    def test_config_apply_and_hooks(self):
        cfgdir = os.path.join(self.root, "configs")
        os.makedirs(cfgdir)
        cfg = os.path.join(cfgdir, "theme.toml")
        tpl = os.path.join(cfgdir, "sample.tmpl")
        with open(tpl, "w") as f:
            f.write("// pleamar\naccent={{colors.primary.default.hex}}\n")
        hook = os.path.join(self.root, "hooks.txt")
        with open(cfg, "w") as f:
            f.write('[templates.demo]\n'
                    'input = "sample.tmpl"\n'
                    'output = "$XDG_CONFIG_HOME/demo/pleamar.conf"\n'
                    'marker = "// pleamar"\n'
                    'post_hook = "printf \'%s\' \\"$PLEAMAR_THEME_OUTPUT\\" >> ' + hook + '"\n')
        with patch.dict(os.environ, {"XDG_CONFIG_HOME": os.path.join(self.root, "xdg")}):
            config = load_config(cfg)
            results = apply_config(config, self.palette, cfgdir)
            self.assertEqual(results[0]["status"], "written")
            out = os.path.join(self.root, "xdg", "demo", "pleamar.conf")
            self.assertEqual(Path(out).read_text(), "// pleamar\naccent=#fff2ea\n")
            self.assertIn(out, Path(hook).read_text())
            again = apply_config(config, self.palette, cfgdir)
            self.assertEqual(again[0]["status"], "unchanged")

    def test_unset_xdg_config_home_falls_back_to_home(self):
        cfgdir = os.path.join(self.root, "c3")
        os.makedirs(cfgdir)
        Path(cfgdir, "t.tmpl").write_text("x={{colors.ink.default.hex}}\n")
        Path(cfgdir, "theme.toml").write_text(
            '[templates.demo]\ninput = "t.tmpl"\noutput = "$XDG_CONFIG_HOME/demo/pleamar.conf"\n'
        )
        with patch.dict(os.environ, {"HOME": self.root}):
            os.environ.pop("XDG_CONFIG_HOME", None)
            results = apply_config(load_config(os.path.join(cfgdir, "theme.toml")),
                                   self.palette, cfgdir)
        self.assertEqual(results[0]["status"], "written")
        self.assertTrue(Path(self.root, ".config", "demo", "pleamar.conf").exists())
        self.assertFalse(Path(cfgdir, "$XDG_CONFIG_HOME").exists())

    def test_config_only_filter(self):
        cfgdir = os.path.join(self.root, "c2")
        os.makedirs(cfgdir)
        cfg = os.path.join(cfgdir, "theme.toml")
        for name in ("a", "b"):
            with open(os.path.join(cfgdir, name + ".tmpl"), "w") as f:
                f.write("x={{colors.ink.default.hex}}\n")
        with open(cfg, "w") as f:
            f.write('[templates.a]\ninput = "a.tmpl"\noutput = "out/a.txt"\n'
                    '[templates.b]\ninput = "b.tmpl"\noutput = "out/b.txt"\n')
        results = apply_config(load_config(cfg), self.palette, cfgdir, only=["b"])
        self.assertEqual([r["id"] for r in results], ["b"])
        self.assertFalse(os.path.exists(os.path.join(cfgdir, "out", "a.txt")))


class CliTests(unittest.TestCase):
    def run_engine(self, *args):
        return subprocess.run([sys.executable, ENGINE, *args], capture_output=True, text=True)

    def test_tokens_and_render_dry_run(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "p.json")
            with open(p, "w") as f:
                f.write('{"ink":"#ffffff","deep":"#000000"}')
            r = self.run_engine("tokens", "--palette", p)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(json.loads(r.stdout)["ink"], "#ffffff")
            r = self.run_engine("render", "--palette", p, "--text",
                                "{{colors.background.default.hex}}")
            self.assertEqual(r.stdout.strip(), "#000000")


if __name__ == "__main__":
    unittest.main()
