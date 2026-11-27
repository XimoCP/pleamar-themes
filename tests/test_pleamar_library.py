import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENGINE = ROOT / "engine.py"


class PleamarLibraryTests(unittest.TestCase):
    def test_facts_command_emits_three_facts_per_role(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d, "p.json")
            p.write_text('{"ink":"#ffffff","deep":"#000000"}')
            r = subprocess.run([sys.executable, str(ENGINE), "facts", "--palette", str(p)],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            lines = r.stdout.strip().splitlines()
            self.assertEqual(len(lines), 6)
            self.assertIn("fact th_deep_r = 0.0000", lines)
            self.assertIn("fact th_ink_r = 1.0000", lines)

    @unittest.skipUnless(shutil.which("pleamar"), "pleamar CLI not installed")
    def test_library_compiles_in_a_real_scene(self):
        r = subprocess.run(["pleamar", "--check", str(ROOT / "pleamar" / "theme-smoke.plm")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("ok", r.stdout)

    def test_luau_helper_has_no_direct_file_or_process_access(self):
        source = (ROOT / "pleamar" / "theme.luau").read_text()
        self.assertNotIn("io.open", source)
        self.assertNotIn("os.execute", source)
        self.assertIn('sys.call("say"', source)


if __name__ == "__main__":
    unittest.main()
