import os
import tempfile
from pathlib import Path

import yaml

from resume_gen.config import load_config


def test_load_config_from_yaml(tmp_path):
    config_file = tmp_path / "config.yaml"
    config_file.write_text(yaml.dump({
        "api_key": "test-key-123",
        "model": "claude-sonnet-4-6",
        "base_resume": "/path/to/resume.md",
        "default_pages": 3,
        "output_dir": "/tmp/output",
    }))

    cfg = load_config(config_path=str(config_file))
    assert cfg["api_key"] == "test-key-123"
    assert cfg["model"] == "claude-sonnet-4-6"
    assert cfg["default_pages"] == 3


def test_env_var_overrides_yaml(tmp_path, monkeypatch):
    config_file = tmp_path / "config.yaml"
    config_file.write_text(yaml.dump({"api_key": "from-yaml"}))

    monkeypatch.setenv("ANTHROPIC_API_KEY", "from-env")
    cfg = load_config(config_path=str(config_file))
    assert cfg["api_key"] == "from-env"


def test_cli_overrides_all(tmp_path, monkeypatch):
    config_file = tmp_path / "config.yaml"
    config_file.write_text(yaml.dump({
        "api_key": "from-yaml",
        "model": "claude-opus-4-6",
    }))
    monkeypatch.setenv("ANTHROPIC_API_KEY", "from-env")

    cfg = load_config(
        config_path=str(config_file),
        cli_overrides={"api_key": "from-cli", "model": "claude-haiku-4-5-20251001"},
    )
    assert cfg["api_key"] == "from-cli"
    assert cfg["model"] == "claude-haiku-4-5-20251001"


def test_defaults_when_no_config():
    cfg = load_config(config_path="/nonexistent/config.yaml")
    assert cfg["model"] == "claude-opus-4-6"
    assert cfg["default_pages"] == 2
