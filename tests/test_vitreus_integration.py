import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent


class VitreusIntegrationTests(unittest.TestCase):
    def test_install_copies_catalog_into_xdg_config_home(self):
        with tempfile.TemporaryDirectory() as d:
            env = dict(os.environ, XDG_CONFIG_HOME=d)
            r = subprocess.run([str(ROOT / "install.sh")], env=env, cwd=d,
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            dest = Path(d, "pleamar-themes")
            self.assertTrue((dest / "theme.toml").exists())
            self.assertTrue((dest / "templates" / "kitty" / "pleamar.conf").exists())

    def test_watch_once_renders_from_palette(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "palette.json").write_text('{"ink":"#ffffff","deep":"#000000"}')
            (root / "t.tmpl").write_text("accent={{colors.ink.default.hex}}\n")
            (root / "theme.toml").write_text(
                '[templates.demo]\ninput = "t.tmpl"\noutput = "out/pleamar.conf"\n'
            )
            r = subprocess.run(
                [sys.executable, str(ROOT / "engine.py"), "watch",
                 "--palette", str(root / "palette.json"),
                 "--config", str(root / "theme.toml"), "--once"],
                capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual((root / "out" / "pleamar.conf").read_text(), "accent=#ffffff\n")

    def test_systemd_units_watch_vitreus_palette(self):
        path = (ROOT / "systemd" / "pleamar-theme-watch.path").read_text()
        service = (ROOT / "systemd" / "pleamar-theme-watch.service").read_text()
        self.assertIn("palette.json", path)
        self.assertIn("PathChanged=", path)
        self.assertIn("Type=oneshot", service)
        self.assertIn("engine.py render", service)


if __name__ == "__main__":
    unittest.main()
