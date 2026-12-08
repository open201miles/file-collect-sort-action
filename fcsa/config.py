"""Loading and validation for the three fcsa config files:

- ``config.json``                  — scan paths, format include/exclude, duplication rules, safety gates
- ``categories-definitions.json``  — detection templates, checks/gates, default target, default action
                                      sequence + stepping flag
- ``action-rules.json``            — per-category parameters for each action id (move/copy targets,
                                      duplicate-check mode, delete mode, OCR backend, information
                                      placement order)

All three files live together in one "config dir" that the caller points fcsa at
(``fcsa run --config-dir <dir>``). Nothing here ever guesses a real user folder —
callers must always supply scan paths explicitly.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from fcsa.errors import ConfigError

# Path segments that a config is never allowed to reference, neither as a scan
# path nor as a move/copy target. This is a defensive floor beneath the
# "keine Aktionen ausserhalb konfigurierter Pfade" rule from the spec, not a
# replacement for reviewing what a config actually does.
FORBIDDEN_PATH_SEGMENTS = (".privat", "credentials")


def _forbid_sensitive_path(path_str: str, *, field_name: str) -> None:
    normalized = path_str.replace("\\", "/").lower()
    parts = [p for p in normalized.split("/") if p]
    for segment in FORBIDDEN_PATH_SEGMENTS:
        if any(segment == p or segment in p for p in parts):
            raise ConfigError(
                f"{field_name} darf nicht auf einen Pfad mit dem Segment "
                f"'{segment}' zeigen: {path_str!r}"
            )


def _is_within(path: Path, ancestor: Path) -> bool:
    """True if ``path`` is ``ancestor`` itself or lies somewhere below it.

    Both sides are resolved (not required to exist) so this is robust to
    relative paths, ``..`` segments, and case-insensitive filesystems.
    """
    try:
        path.resolve().relative_to(ancestor.resolve())
        return True
    except ValueError:
        return False


def _forbid_state_inside_scan_paths(
    *, state_dir: Path, trash_dir: Path, scan_paths: list[Path]
) -> None:
    """Refuse a state_dir/trash_dir that resolves inside any scan_path.

    If it were allowed, a live run would write processing-csa.json (and, before
    the confirmations split, the dry-run marker) *into the tree being scanned*.
    The next scan would then discover its own bookkeeping files and trashed
    originals as "new" input — a self-feeding loop, and a silent second way to
    break the "dry run touches nothing in the scanned folder" guarantee.
    """
    for label, candidate in (("state_dir", state_dir), ("trash_dir", trash_dir)):
        for scan_path in scan_paths:
            if _is_within(candidate, scan_path):
                raise ConfigError(
                    f"config.json: {label} ({candidate}) darf nicht innerhalb "
                    f"eines scan_path ({scan_path}) liegen — sonst entdeckt der "
                    f"naechste Scan seine eigenen Buchhaltungs-/Papierkorb-Dateien "
                    f"erneut als neue Eingabe."
                )


def _load_json(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise ConfigError(f"Konfigurationsdatei fehlt: {path}")
    try:
        with path.open("r", encoding="utf-8") as fh:
            return json.load(fh)
    except json.JSONDecodeError as exc:
        raise ConfigError(f"Ungueltiges JSON in {path}: {exc}") from exc


# --------------------------------------------------------------------------
# config.json
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class DuplicationRules:
    on_duplicate: str = "skip"  # skip | overwrite | rename | quarantine
    hash_algorithm: str = "sha256"

    VALID_MODES = ("skip", "overwrite", "rename", "quarantine")

    def __post_init__(self) -> None:
        if self.on_duplicate not in self.VALID_MODES:
            raise ConfigError(
                f"duplication_detection_rules.on_duplicate muss einer von "
                f"{self.VALID_MODES} sein, nicht {self.on_duplicate!r}"
            )


@dataclass(frozen=True)
class Config:
    scan_paths: tuple[Path, ...]
    include_formats: tuple[str, ...] | None  # None = alle ausser exclude_formats
    exclude_formats: tuple[str, ...]
    duplication_rules: DuplicationRules
    state_dir: Path
    trash_dir: Path
    allow_hard_delete: bool = False
    ocr_backend: dict[str, Any] = field(default_factory=lambda: {"type": "none"})
    require_dry_run_before_live: bool = True

    def is_scan_path_allowed(self, path: Path) -> bool:
        resolved = path.resolve()
        return any(resolved == p.resolve() for p in self.scan_paths)


def load_config(config_dir: Path) -> Config:
    raw = _load_json(config_dir / "config.json")

    scan_paths_raw = raw.get("scan_paths")
    if not scan_paths_raw or not isinstance(scan_paths_raw, list):
        raise ConfigError("config.json: 'scan_paths' muss eine nicht-leere Liste sein")
    scan_paths: list[Path] = []
    for p in scan_paths_raw:
        _forbid_sensitive_path(p, field_name="scan_paths")
        scan_paths.append(Path(p))

    include_formats = raw.get("include_formats")
    if include_formats is not None:
        include_formats = tuple(_normalize_ext(x) for x in include_formats)
    exclude_formats = tuple(_normalize_ext(x) for x in raw.get("exclude_formats", []))

    dup_raw = raw.get("duplication_detection_rules", {})
    duplication_rules = DuplicationRules(
        on_duplicate=dup_raw.get("on_duplicate", "skip"),
        hash_algorithm=dup_raw.get("hash_algorithm", "sha256"),
    )

    state_dir_raw = raw.get("state_dir", str(config_dir / "_state"))
    _forbid_sensitive_path(state_dir_raw, field_name="state_dir")
    state_dir = Path(state_dir_raw)

    trash_dir_raw = raw.get("trash_dir", str(state_dir / "_trash"))
    _forbid_sensitive_path(trash_dir_raw, field_name="trash_dir")
    trash_dir = Path(trash_dir_raw)

    _forbid_state_inside_scan_paths(state_dir=state_dir, trash_dir=trash_dir, scan_paths=scan_paths)

    allow_hard_delete = bool(raw.get("allow_hard_delete", False))
    ocr_backend = raw.get("ocr_backend", {"type": "none"})
    require_dry_run_before_live = bool(raw.get("require_dry_run_before_live", True))

    return Config(
        scan_paths=tuple(scan_paths),
        include_formats=include_formats,
        exclude_formats=exclude_formats,
        duplication_rules=duplication_rules,
        state_dir=state_dir,
        trash_dir=trash_dir,
        allow_hard_delete=allow_hard_delete,
        ocr_backend=ocr_backend,
        require_dry_run_before_live=require_dry_run_before_live,
    )


def _normalize_ext(ext: str) -> str:
    ext = ext.strip().lower()
    if not ext.startswith("."):
        ext = "." + ext
    return ext


# --------------------------------------------------------------------------
# categories-definitions.json
# --------------------------------------------------------------------------

KNOWN_ACTION_IDS = (
    "duplicate_check",
    "move",
    "copy",
    "delete",
    "ocr_extract",
    "place_information",
)


@dataclass(frozen=True)
class Detection:
    filename_patterns: tuple[str, ...] = ()
    extensions: tuple[str, ...] = ()
    content_patterns: tuple[str, ...] = ()

    def compiled_filename_patterns(self) -> list[re.Pattern[str]]:
        return [re.compile(p) for p in self.filename_patterns]

    def compiled_content_patterns(self) -> list[re.Pattern[str]]:
        return [re.compile(p) for p in self.content_patterns]


@dataclass(frozen=True)
class CategoryDef:
    id: str
    display_name: str
    detection: Detection
    checks: tuple[dict[str, Any], ...]
    gates: tuple[dict[str, Any], ...]
    default_target: str | None
    default_actions: tuple[str, ...]
    default_stepping: bool

    def __post_init__(self) -> None:
        for action_id in self.default_actions:
            if action_id not in KNOWN_ACTION_IDS:
                raise ConfigError(
                    f"Kategorie {self.id!r}: unbekannte Aktion {action_id!r} in "
                    f"default-actions (bekannt: {KNOWN_ACTION_IDS})"
                )


@dataclass(frozen=True)
class CategoriesDefinitions:
    categories: tuple[CategoryDef, ...]
    fallback_category_id: str

    def get(self, category_id: str) -> CategoryDef | None:
        for c in self.categories:
            if c.id == category_id:
                return c
        return None

    def ordered_for_matching(self) -> tuple[CategoryDef, ...]:
        return self.categories


def load_categories_definitions(config_dir: Path) -> CategoriesDefinitions:
    raw = _load_json(config_dir / "categories-definitions.json")
    categories_raw = raw.get("categories")
    if not categories_raw or not isinstance(categories_raw, list):
        raise ConfigError("categories-definitions.json: 'categories' muss eine nicht-leere Liste sein")

    categories: list[CategoryDef] = []
    seen_ids: set[str] = set()
    for entry in categories_raw:
        cat_id = entry.get("id")
        if not cat_id:
            raise ConfigError("categories-definitions.json: Kategorie ohne 'id'")
        if cat_id in seen_ids:
            raise ConfigError(f"categories-definitions.json: doppelte Kategorie-ID {cat_id!r}")
        seen_ids.add(cat_id)

        detection_raw = entry.get("detection", {})
        detection = Detection(
            filename_patterns=tuple(detection_raw.get("filename_patterns", [])),
            extensions=tuple(_normalize_ext(x) for x in detection_raw.get("extensions", [])),
            content_patterns=tuple(detection_raw.get("content_patterns", [])),
        )

        target = entry.get("default_target")
        if target:
            _forbid_sensitive_path(target, field_name=f"categories[{cat_id}].default_target")

        categories.append(
            CategoryDef(
                id=cat_id,
                display_name=entry.get("display_name", cat_id),
                detection=detection,
                checks=tuple(entry.get("checks", [])),
                gates=tuple(entry.get("gates", [])),
                default_target=target,
                default_actions=tuple(entry.get("default_actions", [])),
                default_stepping=bool(entry.get("default_stepping", True)),
            )
        )

    fallback_id = raw.get("fallback_category", "unsorted")
    return CategoriesDefinitions(categories=tuple(categories), fallback_category_id=fallback_id)


# --------------------------------------------------------------------------
# action-rules.json
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class ActionRuleSet:
    """All action parameters declared for one category."""

    category_id: str
    move: dict[str, Any] = field(default_factory=dict)
    copy: dict[str, Any] = field(default_factory=dict)
    duplicate_check: dict[str, Any] = field(default_factory=dict)
    delete: dict[str, Any] = field(default_factory=dict)
    ocr_extract: dict[str, Any] = field(default_factory=dict)
    information_placement_order: tuple[str, ...] = ("sidecar_file",)


@dataclass(frozen=True)
class ActionRules:
    rules_by_category: dict[str, ActionRuleSet]
    default_rule: ActionRuleSet

    def for_category(self, category_id: str) -> ActionRuleSet:
        return self.rules_by_category.get(
            category_id, ActionRuleSet(category_id=category_id, **_as_kwargs(self.default_rule))
        )


def _as_kwargs(rule: ActionRuleSet) -> dict[str, Any]:
    return {
        "move": rule.move,
        "copy": rule.copy,
        "duplicate_check": rule.duplicate_check,
        "delete": rule.delete,
        "ocr_extract": rule.ocr_extract,
        "information_placement_order": rule.information_placement_order,
    }


def _parse_rule(category_id: str, raw: dict[str, Any]) -> ActionRuleSet:
    return ActionRuleSet(
        category_id=category_id,
        move=raw.get("move", {}),
        copy=raw.get("copy", {}),
        duplicate_check=raw.get("duplicate_check", {}),
        delete=raw.get("delete", {}),
        ocr_extract=raw.get("ocr_extract", {}),
        information_placement_order=tuple(
            raw.get("information_placement_order", ["sidecar_file"])
        ),
    )


def load_action_rules(config_dir: Path) -> ActionRules:
    raw = _load_json(config_dir / "action-rules.json")
    rules_raw = raw.get("rules", {})
    rules_by_category = {cat_id: _parse_rule(cat_id, r) for cat_id, r in rules_raw.items()}
    default_raw = raw.get("default_rule", {})
    default_rule = _parse_rule("__default__", default_raw)
    return ActionRules(rules_by_category=rules_by_category, default_rule=default_rule)


@dataclass(frozen=True)
class LoadedConfig:
    """Everything the pipeline needs, plus the raw dicts used for fingerprinting."""

    config: Config
    categories: CategoriesDefinitions
    action_rules: ActionRules
    raw_config: dict[str, Any]
    raw_categories: dict[str, Any]
    raw_action_rules: dict[str, Any]


def load_all(config_dir: Path) -> LoadedConfig:
    config_dir = Path(config_dir)
    raw_config = _load_json(config_dir / "config.json")
    raw_categories = _load_json(config_dir / "categories-definitions.json")
    raw_action_rules = _load_json(config_dir / "action-rules.json")
    return LoadedConfig(
        config=load_config(config_dir),
        categories=load_categories_definitions(config_dir),
        action_rules=load_action_rules(config_dir),
        raw_config=raw_config,
        raw_categories=raw_categories,
        raw_action_rules=raw_action_rules,
    )
