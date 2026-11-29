import json
import json
import os
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest.mock import patch

from pleamar_themes.colors import desaturate
from pleamar_themes.palette import Palette
from pleamar_themes.render import apply_config, load_config

ROOT = Path(__file__).resolve().parent.parent


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = self.tmp.name
        self.xdg = os.path.join(root, "xdg")
        self.env = patch.dict(os.environ, {
            "HOME": root,
            "XDG_CONFIG_HOME": self.xdg,
            "XDG_DATA_HOME": os.path.join(root, "data"),
            "XDG_CACHE_HOME": os.path.join(root, "cache"),
            "PLEAMAR_IMAGE_COMMAND": "printf '%s' '{\"a\":[{\"displaying\":{\"image\":\"/tmp/wall.jpg\"}}]}'",
        })
        self.env.start()
        self.addCleanup(self.env.stop)
        p = os.path.join(self.tmp.name, "palette.json")
        Path(p).write_text('{"ink":"#fef6f1","deep":"#122a33","mint":"#fff2ea",'
                           '"onmint":"#10161a","panel":"#296377","tint":"#204d5c",'
                           '"faint":"#f5f9fa","mintlo":"#ffd2b7","minthi":"#fff6f0",'
                           '"off":"#51727d","alert":"#ebc3b7","wink":"#fef6f1"}')
        self.palette = Palette.from_file(p, "dark")

    def test_shipped_catalog_renders_all_templates(self):
        config = load_config(str(ROOT / "theme.toml"))
        results = apply_config(config, self.palette, str(ROOT))
        self.assertEqual(len(results), 18)
        self.assertTrue(all(r["status"] == "written" for r in results), results)

        kitty = Path(self.xdg, "kitty", "themes", "pleamar.conf").read_text()
        self.assertIn("# pleamar-theme-engine", kitty)
        self.assertIn("background " + desaturate("#122a33", 0.12, 0.10), kitty)
        self.assertIn("color0 " + desaturate("#122a33", 0.12, 0.10), kitty)

        gtk = Path(self.xdg, "gtk-3.0", "pleamar.css").read_text()
        self.assertIn("@define-color pleamar_primary #fff2ea;", gtk)

        strata = tomllib.loads(Path(self.xdg, "strata", "themes", "pleamar.toml").read_text())
        self.assertEqual(strata["accent"], "#fff2ea")

        omp = json.loads(Path(self.xdg, "oh-my-posh", "pleamar-palette.json").read_text())
        self.assertEqual(omp["__engine"], "pleamar-theme-engine")

        nvim = Path(self.xdg, "nvim", "lua", "pleamar.lua").read_text()
        self.assertIn('-- pleamar-theme-engine', nvim)

    def test_pywalfox_slots_have_readable_contrast(self):
        from pleamar_themes.colors import luminance
        config = load_config(str(ROOT / "theme.toml"))
        apply_config(config, self.palette, str(ROOT), only=["pywalfox"])
        data = json.loads(Path(os.environ["XDG_CACHE_HOME"], "wal", "colors.json").read_text())
        self.assertTrue(all(v for v in data["colors"].values()), "empty slots are not allowed")
        self.assertLess(luminance(data["colors"]["color0"]), 60)
        self.assertGreater(luminance(data["colors"]["color15"]), 180)

    def test_marker_guard_preserves_foreign_file(self):
        target = Path(self.xdg, "kitty", "themes", "pleamar.conf")
        target.parent.mkdir(parents=True)
        target.write_text("include themes/noctalia.conf\n")
        config = load_config(str(ROOT / "theme.toml"))
        results = apply_config(config, self.palette, str(ROOT), only=["kitty"])
        self.assertEqual(results[0]["status"], "skipped")
        self.assertEqual(target.read_text(), "include themes/noctalia.conf\n")

    def test_noctalia_owned_files_are_never_written(self):
        config = load_config(str(ROOT / "theme.toml"))
        entries = [os.path.basename(p) for entry in config.values()
                   for p in (entry["output"] if isinstance(entry["output"], list) else [entry["output"]])]
        self.assertTrue(all("noctalia" not in name for name in entries), entries)


if __name__ == "__main__":
    unittest.main()
