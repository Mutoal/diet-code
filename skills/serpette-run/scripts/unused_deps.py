#!/usr/bin/env python3
"""List declared dependencies that no source file imports.

Covers package.json (dependencies only; dev tools are run, not imported) and
requirements*.txt. Run from the root of the target repository. Prints JSON signals.
These are candidates, not verdicts: a package can be used from the command line,
by a framework at runtime, or under a different import name.
"""
import json
import re
import subprocess
from pathlib import Path

from serpette_config import ignored, load_config

JS_SUFFIXES = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".vue", ".svelte"}
IMPORT_NAMES = {"pyyaml": "yaml", "pillow": "PIL", "scikit-learn": "sklearn", "beautifulsoup4": "bs4",
                "python-dateutil": "dateutil", "psycopg2-binary": "psycopg2", "opencv-python": "cv2",
                "python-dotenv": "dotenv", "protobuf": "google.protobuf"}


def tracked_files():
    out = subprocess.run(["git", "ls-files"], check=True, capture_output=True, text=True).stdout
    config = load_config()
    return [Path(p) for p in out.splitlines() if not ignored(p, config)]


def sources_under(folder, files, suffixes):
    texts = []
    for path in files:
        if path.suffix in suffixes and (folder == Path(".") or folder in path.parents):
            try:
                texts.append(path.read_text(encoding="utf-8", errors="ignore"))
            except OSError:
                pass
    return texts


def signal(manifest, name, count, note=""):
    return {"kind": "unused-dependency", "locations": [str(manifest)], "subject": name,
            "evidence": f"{name}: no import found in {count} source files{note}", "source": "unused_deps.py"}


def main():
    files = tracked_files()
    signals = []
    for manifest in files:
        if manifest.name == "package.json":
            try:
                deps = json.loads(manifest.read_text()).get("dependencies", {})
            except (OSError, ValueError):
                continue
            texts = sources_under(manifest.parent, files, JS_SUFFIXES)
            for name in deps:
                if name.startswith("@types/"):
                    continue
                pattern = re.compile(r"""['"]""" + re.escape(name) + r"""(?:/[^'"]*)?['"]""")
                if not any(pattern.search(text) for text in texts):
                    signals.append(signal(manifest, name, len(texts)))
        elif re.fullmatch(r"requirements.*\.txt", manifest.name):
            texts = sources_under(manifest.parent, files, {".py"})
            for line in manifest.read_text().splitlines():
                name = re.split(r"[<>=!~\[; ]", line.split("#")[0].strip(), maxsplit=1)[0]
                if not name or name.startswith("-"):
                    continue
                module = IMPORT_NAMES.get(name.lower(), name.lower().replace("-", "_"))
                pattern = re.compile(r"^\s*(?:import|from)\s+" + re.escape(module) + r"\b", re.M)
                if not any(pattern.search(text) for text in texts):
                    signals.append(signal(manifest, name, len(texts),
                                          "; check it is not a command-line or runtime-only package"))
    print(json.dumps(signals, indent=2))


if __name__ == "__main__":
    main()
