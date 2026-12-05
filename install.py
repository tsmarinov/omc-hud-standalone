#!/usr/bin/env python3
"""Install the HUD from vendor/ into a Claude Code config folder, or only test it.

  install.py check     run vendor/ as it is and print its status line (changes nothing)
  install.py install   copy vendor/ to $CLAUDE_CONFIG_DIR/hud (default ~/.claude/hud);
                       the previous omc-standalone is kept as omc-standalone.bak

The statusLine setting is not changed: the command it needs is printed at the end.
"""
import json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
VENDOR = os.path.join(HERE, "vendor")
CONFIG = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
HUD_DIR = os.path.join(CONFIG, "hud")
STATUS_LINE_COMMAND = ("OMC_PLUGIN_ROOT=${CLAUDE_CONFIG_DIR:-$HOME/.claude}/hud/omc-standalone "
                       "node ${CLAUDE_CONFIG_DIR:-$HOME/.claude}/hud/omc-hud.mjs")


def render_status_line(hud_dir):
    # Feed the wrapper a minimal statusLine payload, as Claude Code does.
    cwd = os.getcwd()
    sample = json.dumps({"session_id": "check", "cwd": cwd, "model": {"display_name": "check"},
                         "workspace": {"current_dir": cwd}})
    env = dict(os.environ, OMC_PLUGIN_ROOT=os.path.join(hud_dir, "omc-standalone"))
    run = subprocess.run(["node", os.path.join(hud_dir, "omc-hud.mjs")], input=sample,
                         capture_output=True, text=True, env=env, timeout=30)
    return run.stdout.strip() or run.stderr.strip()


def replace_path(source, target):
    if os.path.isdir(source):
        shutil.rmtree(target, ignore_errors=True)
        shutil.copytree(source, target)
    else:
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copy2(source, target)


def install():
    os.makedirs(HUD_DIR, exist_ok=True)
    standalone = os.path.join(HUD_DIR, "omc-standalone")
    if os.path.isdir(standalone):
        shutil.rmtree(standalone + ".bak", ignore_errors=True)
        os.rename(standalone, standalone + ".bak")
    replace_path(os.path.join(VENDOR, "omc-standalone"), standalone)
    replace_path(os.path.join(VENDOR, "omc-hud.mjs"), os.path.join(HUD_DIR, "omc-hud.mjs"))
    replace_path(os.path.join(VENDOR, "lib", "config-dir.mjs"), os.path.join(HUD_DIR, "lib", "config-dir.mjs"))
    print(f"installed in {HUD_DIR} (previous HUD: {standalone}.bak)")
    print("status line:", render_status_line(HUD_DIR))
    print("statusLine command in settings.json:", STATUS_LINE_COMMAND)
    print("restart Claude Code and check the status line")


def main():
    if not os.path.isdir(os.path.join(VENDOR, "omc-standalone")):
        sys.exit("vendor/ is empty: run update.py first")
    action = sys.argv[1] if len(sys.argv) > 1 else "check"
    if action == "check":
        print(render_status_line(VENDOR))
    elif action == "install":
        install()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
