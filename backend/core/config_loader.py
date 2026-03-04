from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_DIR = BASE_DIR / "config"


def _load_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")
    with path.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Config file must contain a YAML object: {path}")
    return data


def load_models_config() -> list[dict[str, Any]]:
    config = _load_yaml(CONFIG_DIR / "models.yaml")
    models = config.get("models", [])
    if not isinstance(models, list):
        raise ValueError("models.yaml must include a top-level 'models' list")
    return models


def load_prompt_templates() -> dict[str, Any]:
    config = _load_yaml(CONFIG_DIR / "prompt_templates.yaml")
    templates = config.get("templates", {})
    if not isinstance(templates, dict):
        raise ValueError("prompt_templates.yaml must include a top-level 'templates' object")
    return templates
