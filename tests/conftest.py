from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from fcsa.config import LoadedConfig, load_all


class Workspace:
    def __init__(self, tmp_path: Path) -> None:
        self.tmp_path = tmp_path
        self.config_dir = tmp_path / "cfg"
        self.scan_dir = tmp_path / "inbox"
        self.target_dir = tmp_path / "sorted"
        self.state_dir = self.config_dir / "_state"
        self.config_dir.mkdir()
        self.scan_dir.mkdir()
        self.target_dir.mkdir()

    def write_file(self, rel_path: str, content: bytes = b"demo") -> Path:
        path = self.scan_dir / rel_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return path

    def write_configs(
        self,
        *,
        categories: dict[str, Any],
        action_rules: dict[str, Any],
        config_overrides: dict[str, Any] | None = None,
    ) -> LoadedConfig:
        config: dict[str, Any] = {
            "scan_paths": [str(self.scan_dir)],
            "include_formats": None,
            "exclude_formats": [".tmp"],
            "duplication_detection_rules": {"on_duplicate": "rename", "hash_algorithm": "sha256"},
            "state_dir": str(self.state_dir),
            "trash_dir": str(self.state_dir / "_trash"),
            "allow_hard_delete": False,
            "require_dry_run_before_live": True,
            "ocr_backend": {"type": "none"},
        }
        if config_overrides:
            config.update(config_overrides)

        (self.config_dir / "config.json").write_text(json.dumps(config), encoding="utf-8")
        (self.config_dir / "categories-definitions.json").write_text(json.dumps(categories), encoding="utf-8")
        (self.config_dir / "action-rules.json").write_text(json.dumps(action_rules), encoding="utf-8")
        return load_all(self.config_dir)


def minimal_categories(target_dir: Path, *, actions: list[str], stepping: bool = True) -> dict[str, Any]:
    return {
        "categories": [
            {
                "id": "docs",
                "display_name": "Docs",
                "detection": {"extensions": [".txt"]},
                "checks": [],
                "gates": [],
                "default_target": str(target_dir),
                "default_actions": actions,
                "default_stepping": stepping,
            }
        ],
        "fallback_category": "unsorted",
    }


def minimal_action_rules(**per_category_overrides: dict[str, Any]) -> dict[str, Any]:
    rules = {
        "docs": {
            "move": {"target": "default"},
            "copy": {"target": "default"},
            "duplicate_check": {"mode": "rename"},
            "delete": {"hard_delete": False},
            "ocr_extract": {"backend": {"type": "none"}},
            "information_placement_order": ["sidecar_file"],
        }
    }
    if "docs" in per_category_overrides:
        rules["docs"].update(per_category_overrides["docs"])
    return {"rules": rules, "default_rule": rules["docs"]}


@pytest.fixture
def workspace(tmp_path: Path) -> Workspace:
    return Workspace(tmp_path)
