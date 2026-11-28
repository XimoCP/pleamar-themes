"""Template rendering, config handling and safe output writes."""

import json
import os
import re
import subprocess
import tempfile

from .colors import rgba
from .palette import Palette

TOKEN_RE = re.compile(
    r"\{\{\s*colors\.([a-z_0-9]+)\.([a-z_0-9]+)\.([a-z_0-9]+)"
    r"(?:\s*\|\s*set_alpha:\s*([0-9.]+))?\s*\}\}"
)
IMAGE_RE = re.compile(r"\{\{\s*image\s*\}\}")


def resolve_image(command):
    """Get the current wallpaper path from a shell command (awww query --json)."""
    command = os.environ.get("PLEAMAR_IMAGE_COMMAND") or command
    if not command:
        return ""
    out = subprocess.run(command, shell=True, capture_output=True, text=True).stdout.strip()
    try:
        data = json.loads(out)

        def find(node):
            if isinstance(node, dict):
                if isinstance(node.get("image"), str):
                    return node["image"]
                for value in node.values():
                    found = find(value)
                    if found:
                        return found
            elif isinstance(node, list):
                for value in node:
                    found = find(value)
                    if found:
                        return found
            return None
        return find(data) or ""
    except ValueError:
        match = re.search(r"image:\s*(\S+)", out)
        return match.group(1) if match else ""


def render(text, palette, mode=None, image=""):
    """Replace every ``{{colors.<token>.<mode>.<format>}}`` expression."""
    active = mode or palette.active

    def sub(match):
        token, token_mode, fmt, alpha = match.groups()
        if token_mode == "default":
            token_mode = active
        if alpha is not None:
            return rgba(palette.token(token, token_mode, "hex"), round(float(alpha) * 255))
        return palette.token(token, token_mode, fmt)

    return IMAGE_RE.sub(lambda _: image, TOKEN_RE.sub(sub, text))


XDG_DEFAULTS = {
    "XDG_CONFIG_HOME": (".config",),
    "XDG_DATA_HOME": (".local", "share"),
    "XDG_CACHE_HOME": (".cache",),
    "XDG_STATE_HOME": (".local", "state"),
}


def _expand_path(value, config_dir):
    # expandvars() leaves an unset variable as a literal "$NAME", which would
    # turn an output path into a directory named "$XDG_CONFIG_HOME".
    home = os.environ.get("HOME") or os.path.expanduser("~")
    for key, parts in XDG_DEFAULTS.items():
        default = os.path.join(home, *parts)
        value = value.replace("${%s}" % key, os.environ.get(key) or default)
        value = value.replace("$%s" % key, os.environ.get(key) or default)
    value = os.path.expandvars(value)
    value = os.path.expanduser(value)
    value = value.replace("{{config_dir}}", config_dir)
    value = value.replace("{{mode}}", "dark")
    if not os.path.isabs(value):
        value = os.path.join(config_dir, value)
    return os.path.normpath(value)


def load_config(path):
    import tomllib
    with open(path, "rb") as f:
        data = tomllib.load(f)
    entries = data.get("templates", {})
    return {name: dict(entry) for name, entry in entries.items()}


def write_output(path, content, marker=None, force=False, dry_run=False):
    """Write atomically, never clobbering a foreign file without ``force``."""
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            existing = f.read()
        if marker and marker not in existing and not force:
            return "skipped"
        if existing == content:
            return "unchanged"
    if dry_run:
        return "dry_run"
    parent = os.path.dirname(path) or "."
    os.makedirs(parent, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=parent, prefix=".pleamar-theme-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(content)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    return "written"


def _hook(command, env):
    if not command:
        return
    subprocess.run(command, shell=True, check=True, env=env)


def apply_config(config, palette, config_dir, only=None, dry_run=False):
    """Render every configured template and return one result per entry."""
    results = []
    for name, entry in config.items():
        if only and name not in only:
            continue
        source = entry.get("input") or entry.get("input_path")
        if not source:
            raise ValueError("template %s has no input" % name)
        source = _expand_path(source, config_dir)
        image = resolve_image(entry.get("image_command")) if entry.get("image_command") else ""
        with open(source, "r", encoding="utf-8") as f:
            content = render(f.read(), palette, entry.get("mode"), image)

        outputs = entry.get("output") or entry.get("output_path") or []
        if isinstance(outputs, str):
            outputs = [outputs]
        outputs = [_expand_path(o, config_dir) for o in outputs]

        env = dict(os.environ)
        env.update({
            "PLEAMAR_THEME_CONFIG_DIR": config_dir,
            "PLEAMAR_THEME_OUTPUT": outputs[0] if outputs else "",
            "PLEAMAR_THEME_MODE": entry.get("mode") or palette.active,
        })
        _hook(entry.get("pre_hook"), env)
        statuses = [write_output(o, content, entry.get("marker"), entry.get("force", False), dry_run)
                    for o in outputs]
        if not dry_run:
            _hook(entry.get("post_hook"), env)
        results.append({"id": name, "status": statuses[0] if statuses else "no_output",
                        "outputs": outputs, "statuses": statuses})
    return results
