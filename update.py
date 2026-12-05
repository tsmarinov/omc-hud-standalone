#!/usr/bin/env python3
"""Refresh vendor/ with the status line (HUD) of an oh-my-claudecode release.

The release is the npm package oh-my-claude-sisyphus (the published build of
https://github.com/Yeachan-Heo/oh-my-claudecode), downloaded as a tarball: no npm and no plugin needed.
From it vendor/ gets:
  - dist/hud/index.js and every file it imports by a relative path (the prebuilt HUD, Node built-ins only)
  - scripts/lib/hud-wrapper-template.txt   -> vendor/omc-hud.mjs (the statusLine entry point)
  - scripts/lib/config-dir.mjs             -> vendor/lib/config-dir.mjs (imported by the wrapper)
  - package.json (the HUD shows its version from it) and LICENSE (MIT, kept with the copy)

Usage: update.py [VERSION]     without VERSION the npm "latest" release is used
Prints the status line before and after, and the commands to commit and tag the new version.
"""
import base64, hashlib, io, json, os, re, shutil, sys, tarfile, tempfile, urllib.request

PACKAGE = "oh-my-claude-sisyphus"
REGISTRY = f"https://registry.npmjs.org/{PACKAGE}"
HERE = os.path.dirname(os.path.abspath(__file__))
VENDOR = os.path.join(HERE, "vendor")
IMPORT = re.compile(r"""(?:from|import\()\s*["'](\.[^"']+)["']""")

sys.path.insert(0, HERE)
from install import render_status_line  # noqa: E402  (same check as install.py)


def fetch(url):
    with urllib.request.urlopen(url, timeout=60) as response:
        return response.read()


def get_release(version):
    meta = json.loads(fetch(REGISTRY))
    version = version or meta["dist-tags"]["latest"]
    if version not in meta["versions"]:
        sys.exit(f"{PACKAGE} has no version {version}")
    return version, meta["versions"][version]["dist"]


def download_package(dist, target):
    data = fetch(dist["tarball"])
    algorithm, expected = dist["integrity"].split("-", 1)
    if base64.b64encode(hashlib.new(algorithm, data).digest()).decode() != expected:
        sys.exit("tarball integrity check failed")
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        archive.extractall(target, filter="data")
    return os.path.join(target, "package")


def find_hud_files(root):
    # dist/hud/index.js and every file it imports by a relative path, recursively.
    seen, todo = set(), [os.path.join(root, "dist", "hud", "index.js")]
    while todo:
        path = os.path.normpath(todo.pop())
        if path in seen or not os.path.isfile(path):
            continue
        seen.add(path)
        with open(path, encoding="utf-8") as source:
            for target in IMPORT.findall(source.read()):
                todo.append(os.path.join(os.path.dirname(path), target))
    return seen


def copy_file(source, target):
    os.makedirs(os.path.dirname(target), exist_ok=True)
    shutil.copy2(source, target)


def build_vendor(package, version, new_vendor):
    hud_files = find_hud_files(package)
    if len(hud_files) < 2:
        sys.exit(f"dist/hud/index.js not found in {version}: the package layout changed")
    standalone = os.path.join(new_vendor, "omc-standalone")
    for path in hud_files:
        copy_file(path, os.path.join(standalone, os.path.relpath(path, package)))
    copy_file(os.path.join(package, "package.json"), os.path.join(standalone, "package.json"))
    copy_file(os.path.join(package, "scripts", "lib", "hud-wrapper-template.txt"),
              os.path.join(new_vendor, "omc-hud.mjs"))
    copy_file(os.path.join(package, "scripts", "lib", "config-dir.mjs"),
              os.path.join(new_vendor, "lib", "config-dir.mjs"))
    copy_file(os.path.join(package, "LICENSE"), os.path.join(new_vendor, "LICENSE"))
    with open(os.path.join(new_vendor, "UPSTREAM.json"), "w") as info:
        json.dump({"package": PACKAGE, "version": version, "hud_files": len(hud_files)}, info, indent=2)
        info.write("\n")
    return len(hud_files)


def main():
    version, dist = get_release(sys.argv[1] if len(sys.argv) > 1 else None)
    before = render_status_line(VENDOR) if os.path.isdir(VENDOR) else "(empty)"
    with tempfile.TemporaryDirectory() as work:
        package = download_package(dist, work)
        new_vendor = os.path.join(work, "vendor")
        count = build_vendor(package, version, new_vendor)
        shutil.rmtree(VENDOR, ignore_errors=True)
        shutil.copytree(new_vendor, VENDOR)
    print(f"vendor/ updated to {version}: {count} HUD files")
    print("before:", before)
    print("after: ", render_status_line(VENDOR))
    print("commit and tag:")
    print(f'  git add -A vendor && git commit -m "HUD from omc {version}"')
    print(f"  git tag v{version} && git push origin main v{version}")


if __name__ == "__main__":
    main()
