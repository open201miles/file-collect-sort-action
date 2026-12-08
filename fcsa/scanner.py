"""Config-driven, incremental scanner.

Walks each configured scan path, applies include/exclude format rules, and
consults the path's processing-csa.json to decide which files are new,
changed, or need reassessment because the settings fingerprint drifted.

Robust against locked files (cloud-sync ``cldflt`` placeholders, files open in
another process): a per-file OSError is caught, recorded as
``status="skipped_locked"``, and does not abort the scan. This module is
plain ``os.walk`` / ``pathlib`` — no MCP dependency — so it stays usable
standalone; a caller running inside an agent harness with the FileCommander
MCP available may prefer to pre-resolve locked files via ``fc_check_cloud_lock``
before invoking fcsa, but fcsa itself never requires that tool to exist.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from fcsa.config import Config
from fcsa.errors import PathNotAllowedError
from fcsa.memory import ProcessingMemory, load_memory


@dataclass
class ScannedFile:
    path: Path
    rel_path: str
    size: int
    mtime: float
    is_new_or_changed: bool
    needs_reassessment: bool  # True when memory.stale, even if fs-unchanged


@dataclass
class ScanOutcome:
    scan_path: Path
    memory: ProcessingMemory
    scanned: list[ScannedFile]
    skipped_locked: list[str]
    was_stale: bool


def _matches_format_rules(path: Path, config: Config) -> bool:
    ext = path.suffix.lower()
    if ext in config.exclude_formats:
        return False
    if config.include_formats is not None:
        return ext in config.include_formats
    return True


def scan_path(scan_path_dir: Path, config: Config, settings_fingerprint: str) -> ScanOutcome:
    """Scan one configured path. Raises PathNotAllowedError if scan_path_dir is
    not one of ``config.scan_paths`` — fcsa never wanders outside configured
    territory, even by accident."""

    if not config.is_scan_path_allowed(scan_path_dir):
        raise PathNotAllowedError(
            f"{scan_path_dir} ist kein konfigurierter scan_path (config.json)."
        )

    memory = load_memory(scan_path_dir, settings_fingerprint)
    was_stale = memory.stale

    scanned: list[ScannedFile] = []
    skipped_locked: list[str] = []

    if not scan_path_dir.is_dir():
        # Nothing to scan yet (e.g. path not created); not an error — an
        # inbox folder may simply be empty on first run.
        memory.settings_fingerprint = settings_fingerprint
        return ScanOutcome(scan_path_dir, memory, scanned, skipped_locked, was_stale)

    for root, _dirs, filenames in os.walk(scan_path_dir):
        root_path = Path(root)
        for name in filenames:
            if name == "processing-csa.json" or name.endswith(".json.tmp"):
                continue
            full_path = root_path / name
            if not _matches_format_rules(full_path, config):
                continue
            try:
                stat = full_path.stat()
            except OSError:
                skipped_locked.append(str(full_path.relative_to(scan_path_dir)))
                continue

            rel_path = str(full_path.relative_to(scan_path_dir))
            fs_changed = memory.fs_changed(rel_path, stat.st_size, stat.st_mtime)
            scanned.append(
                ScannedFile(
                    path=full_path,
                    rel_path=rel_path,
                    size=stat.st_size,
                    mtime=stat.st_mtime,
                    is_new_or_changed=fs_changed,
                    needs_reassessment=fs_changed or memory.stale,
                )
            )

    memory.settings_fingerprint = settings_fingerprint
    return ScanOutcome(scan_path_dir, memory, scanned, skipped_locked, was_stale)
