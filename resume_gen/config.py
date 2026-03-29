import os
from pathlib import Path

import yaml

DEFAULTS = {
    "api_key": "",
    "base_url": "",
    "model": "claude-opus-4-6",
    "base_resume": "",
    "default_pages": 2,
    "output_dir": "./output",
}


def load_config(
    config_path: str = "config.yaml",
    cli_overrides: dict | None = None,
) -> dict:
    """Load config with priority: cli_overrides > env vars > yaml > defaults."""
    cfg = dict(DEFAULTS)

    # Layer 1: YAML file
    path = Path(config_path)
    config_dir = path.resolve().parent
    if path.exists():
        with open(path) as f:
            yaml_cfg = yaml.safe_load(f) or {}
        cfg.update({k: v for k, v in yaml_cfg.items() if v is not None and v != ""})

    # Resolve relative paths (base_resume, output_dir) relative to config file location
    for key in ("base_resume", "output_dir"):
        val = cfg.get(key)
        if val and not Path(val).is_absolute():
            cfg[key] = str(config_dir / val)

    # Layer 2: Environment variables
    env_key = os.environ.get("ANTHROPIC_API_KEY")
    if env_key:
        cfg["api_key"] = env_key

    # Layer 3: CLI overrides
    if cli_overrides:
        cfg.update({k: v for k, v in cli_overrides.items() if v is not None})

    return cfg
