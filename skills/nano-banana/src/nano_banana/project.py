"""Per-project .nano-banana/ directory management."""

from __future__ import annotations

import json
from pathlib import Path

from .models import ProjectConfig

PROJ_DIR_NAME = ".nano-banana"
GLOBAL_CONFIG_DIR = Path.home() / ".config" / "nano-banana"


def _ensure_dir(p: Path) -> Path:
    p.mkdir(parents=True, exist_ok=True)
    return p


# ---------------------------------------------------------------------------
# Project directory
# ---------------------------------------------------------------------------


def project_dir(base: Path | None = None) -> Path:
    """Return the .nano-banana/ path for a project (defaults to cwd)."""
    return (base or Path.cwd()) / PROJ_DIR_NAME


def init_project(base: Path | None = None) -> Path:
    """Create .nano-banana/ with default files. Returns the project dir path."""
    d = project_dir(base)
    _ensure_dir(d)
    _ensure_dir(d / "images")

    for name, default in [
        ("config.json", ProjectConfig().model_dump()),
        ("prompts.json", []),
        ("gallery.json", []),
        ("costs.json", []),
    ]:
        f = d / name
        if not f.exists():
            f.write_text(json.dumps(default, indent=2, default=str) + "\n")

    return d


def is_initialized(base: Path | None = None) -> bool:
    return project_dir(base).is_dir()


# ---------------------------------------------------------------------------
# JSON helpers
# ---------------------------------------------------------------------------


def _json_path(base: Path | None, name: str) -> Path:
    return project_dir(base) / name


def read_json(base: Path | None, name: str) -> list | dict:
    p = _json_path(base, name)
    if not p.exists():
        return [] if name != "config.json" else {}
    return json.loads(p.read_text())


def write_json(base: Path | None, name: str, data: list | dict) -> None:
    p = _json_path(base, name)
    p.write_text(json.dumps(data, indent=2, default=str) + "\n")


def append_json(base: Path | None, name: str, entry: dict) -> None:
    items = read_json(base, name)
    if not isinstance(items, list):
        items = []
    items.append(entry)
    write_json(base, name, items)


# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------


def load_config(base: Path | None = None) -> ProjectConfig:
    data = read_json(base, "config.json")
    if isinstance(data, dict) and data:
        return ProjectConfig(**data)
    return ProjectConfig()


def save_config(cfg: ProjectConfig, base: Path | None = None) -> None:
    write_json(base, "config.json", cfg.model_dump())


# ---------------------------------------------------------------------------
# Global config
# ---------------------------------------------------------------------------


def global_config_dir() -> Path:
    return _ensure_dir(GLOBAL_CONFIG_DIR)


def load_global_env() -> dict[str, str]:
    """Load key=value pairs from global .env file."""
    env_file = GLOBAL_CONFIG_DIR / ".env"
    result: dict[str, str] = {}
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, _, value = line.partition("=")
                result[key.strip()] = value.strip().strip("\"'")
    return result
