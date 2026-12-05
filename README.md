# omc-hud-standalone

The status line (HUD) of [oh-my-claudecode](https://github.com/Yeachan-Heo/oh-my-claudecode) by Yeachan Heo,
without the plugin. **Not an official oh-my-claudecode project**; all HUD code is theirs, unchanged.

The plugin is large (hundreds of MB with node_modules); its status line needs only the prebuilt `dist/hud`
files and what they import (about 1.7 MB, Node built-ins only, no npm packages). This repo keeps just those
files in `vendor/`, taken unchanged from the npm release `oh-my-claude-sisyphus` (the published build of
oh-my-claudecode). `update.py` downloads the tarball with Python only: no npm, no plugin.

## Use

    python3 update.py            # refresh vendor/ from the newest release (or: update.py 5.8.10);
                                 # prints the status line before/after and the commit + tag commands
    python3 install.py check     # run vendor/ in place and print the status line
    python3 install.py install   # copy to $CLAUDE_CONFIG_DIR/hud (default ~/.claude/hud), old copy -> .bak

`settings.json`:

    "statusLine": {
      "type": "command",
      "command": "OMC_PLUGIN_ROOT=${CLAUDE_CONFIG_DIR:-$HOME/.claude}/hud/omc-standalone node ${CLAUDE_CONFIG_DIR:-$HOME/.claude}/hud/omc-hud.mjs"
    }

Requires `node` and `python3`.

## Versions

One commit per upstream release, titled "HUD from omc X.Y.Z" and tagged `vX.Y.Z` (the oh-my-claudecode
version; this repo has no version of its own). To pin a version: `git checkout v5.8.10`, then `install.py install`.

## Layout

- `vendor/omc-standalone/` – `dist/hud` and its imports, plus `package.json` (the HUD shows its version)
- `vendor/omc-hud.mjs` – upstream `scripts/lib/hud-wrapper-template.txt`, the statusLine entry point
- `vendor/lib/config-dir.mjs` – imported by the wrapper
- `vendor/UPSTREAM.json` – package version the copy was taken from

## License

The files in `vendor/` are © Yeachan Heo, MIT license (`vendor/LICENSE`). The scripts here are MIT too.
