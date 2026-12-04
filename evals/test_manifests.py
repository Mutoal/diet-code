#!/usr/bin/env python3
"""The name, version and description must match in every manifest, since each host reads its own."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
files = [".claude-plugin/plugin.json", "plugin.json", "package.json"]
data = [json.loads((ROOT / f).read_text()) for f in files]
NPM_SCOPE = "@mutoal/"  # the npm package is published under the organisation; the plugin name has no scope
names = [d.get("name", "").removeprefix(NPM_SCOPE) if f == "package.json" else d.get("name") for f, d in zip(files, data)]
problems = [f"{key} differs: " + ", ".join(f"{f}={d.get(key)!r}" for f, d in zip(files, data))
            for key in ("version", "description") if len({d.get(key) for d in data}) > 1]
if len(set(names)) > 1 or not data[2].get("name", "").startswith(NPM_SCOPE):
    problems.append("name differs: " + ", ".join(f"{f}={d.get('name')!r}" for f, d in zip(files, data))
                    + f" (package.json should be {NPM_SCOPE}<plugin name>)")
if data[2].get("publishConfig", {}).get("access") != "public":
    problems.append("package.json needs publishConfig.access public, or the scoped package publishes as private")
print("\n".join(problems) or "manifests agree")
sys.exit(1 if problems else 0)
