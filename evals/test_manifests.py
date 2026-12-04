#!/usr/bin/env python3
"""The name, version and description must match in every manifest, since each host reads its own."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
files = [".claude-plugin/plugin.json", "plugin.json", "package.json"]
data = [json.loads((ROOT / f).read_text()) for f in files]
problems = [f"{key} differs: " + ", ".join(f"{f}={d.get(key)!r}" for f, d in zip(files, data))
            for key in ("name", "version", "description") if len({d.get(key) for d in data}) > 1]
print("\n".join(problems) or "manifests agree")
sys.exit(1 if problems else 0)
