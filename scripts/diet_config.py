"""Settings for a diet-code run: defaults, overridden by .diet-code/config.yaml.

Reads the small subset of YAML the config uses (top-level `key: value`, one nested
block, inline lists) so the scripts need nothing installed.
"""
from pathlib import Path

CONFIG = Path(".diet-code/config.yaml")
DEFAULTS = {
    "change_threshold_lines": 200,
    "full_run_every_days": 30,
    "max_deep_dives": 3,
    "dead_code_min_age_days": 14,
    "fast_lane": "on",
    "fast_lane_max_lines": 300,
    "fast_lane_keep": [],
    "platform": "github",
    "lenses": [],
    "models": {"scan": "sonnet", "triage": "sonnet", "investigate": "sonnet", "plan": "opus",
               "specify": "sonnet", "execute": "sonnet", "verify": "opus", "docs-sync": "haiku"},
}


def _value(text):
    text = text.strip()
    if text.startswith("[") and text.endswith("]"):
        return [item.strip() for item in text[1:-1].split(",") if item.strip()]
    return int(text) if text.isdigit() else text.strip("\"'")


def load_config():
    config = {key: (dict(val) if isinstance(val, dict) else val) for key, val in DEFAULTS.items()}
    if not CONFIG.exists():
        return config
    block = None
    for raw in CONFIG.read_text().splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip() or ":" not in line:
            continue
        key, _, rest = line.strip().partition(":")
        if raw[:1] in " \t" and block is not None:
            config.setdefault(block, {})[key] = _value(rest)
        elif rest.strip():
            config[key], block = _value(rest), None
        else:
            block = key
            if not isinstance(config.get(key), dict):
                config[key] = {}
    return config
