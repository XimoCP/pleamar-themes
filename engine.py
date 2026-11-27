#!/usr/bin/env python3
"""Standalone colour-template engine for Pleamar shells.

Usage examples:
  engine.py tokens --palette palette.json --token primary
  engine.py render --palette palette.json --config theme.toml
  engine.py render --palette palette.json --text '{{colors.primary.default.hex}}'
  engine.py templates --config theme.toml
  engine.py watch --palette palette.json --config theme.toml
"""

import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pleamar_themes.palette import Palette
from pleamar_themes.render import apply_config, load_config, render as render_text


def build_parser():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="command", required=True)

    def palette_arg(command):
        command.add_argument("--palette", required=True, help="palette JSON file")
        command.add_argument("--mode", choices=("dark", "light"), default="dark")

    t = sub.add_parser("tokens", help="print expanded colour tokens")
    palette_arg(t)
    t.add_argument("--token")
    t.add_argument("--format", default="hex")

    r = sub.add_parser("render", help="render text or apply a template config")
    palette_arg(r)
    r.add_argument("--text", help="render this string instead of a config")
    r.add_argument("--config", help="TOML template config")
    r.add_argument("--only", action="append", default=[], help="render only this template id (repeatable)")
    r.add_argument("--dry-run", action="store_true")

    l = sub.add_parser("templates", help="list configured template ids")
    l.add_argument("--config", required=True)

    f = sub.add_parser("facts", help="print th_* fact declarations for a Pleamar scene")
    f.add_argument("--palette", required=True)
    f.add_argument("--prefix", default="th")
    f.add_argument("--say", help="print pleamar --say commands for this scene instead")

    w = sub.add_parser("watch", help="re-render when the palette file changes")
    palette_arg(w)
    w.add_argument("--config", required=True)
    w.add_argument("--interval", type=float, default=0.5)
    w.add_argument("--once", action="store_true")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)

    if args.command == "templates":
        for name, entry in load_config(args.config).items():
            print("%s\t%s" % (name, entry.get("output") or entry.get("output_path") or ""))
        return 0

    if args.command == "facts":
        from pleamar_themes.colors import hex_to_rgb
        with open(args.palette, "r", encoding="utf-8") as f:
            data = json.load(f)
        roles = {k: v for k, v in data.items() if isinstance(v, str) and v.startswith("#")}
        for role, value in roles.items():
            channels = [c / 255 for c in hex_to_rgb(value)]
            for axis, channel in zip("rgb", channels):
                fact = "%s_%s_%s" % (args.prefix, role, axis)
                line = "fact %s = %.4f" % (fact, channel)
                print(("pleamar --say %s %s" % (args.say, line)) if args.say else line)
        return 0

    palette = Palette.from_file(args.palette, args.mode)

    if args.command == "tokens":
        if args.token:
            print(palette.token(args.token, args.mode, args.format))
        else:
            print(json.dumps(palette.tokens(args.mode), indent=2, sort_keys=True))
        return 0

    config = load_config(args.config) if getattr(args, "config", None) else {}
    config_dir = os.path.dirname(os.path.abspath(args.config)) if getattr(args, "config", None) else os.getcwd()

    if args.command == "render":
        if args.text:
            print(render_text(args.text, palette, args.mode), end="")
            return 0
        results = apply_config(config, palette, config_dir, only=args.only or None, dry_run=args.dry_run)
        print(json.dumps(results, indent=2))
        return 0

    if args.command == "watch":
        last = None
        while True:
            stamp = os.stat(args.palette).st_mtime_ns if os.path.exists(args.palette) else None
            if stamp != last:
                last = stamp
                fresh = Palette.from_file(args.palette, args.mode)
                results = apply_config(config, fresh, config_dir)
                for result in results:
                    print("%s: %s" % (result["id"], result["status"]), flush=True)
            if args.once:
                return 0
            time.sleep(max(0.05, args.interval))
    return 0


if __name__ == "__main__":
    sys.exit(main())
