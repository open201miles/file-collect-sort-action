"""processing-csa.json — the per-scan-path processing memory.

Written *into* each scanned path (not centrally), exactly as specified: one
processing-csa.json per scan path, recording which files were already
read/processed and carrying the settings fingerprint that was in force when
the recorded entries were made.

If the current settings fingerprint no longer matches the one stored in this
file, the memory is marked ``stale`` — the scanner then treats every known
file as needing reassessment for categorization, without silently re-running
already-applied destructive actions.

A dry run never calls :meth:`ProcessingMemory.save` — this file is only ever
written during a live run, so previewing a folder leaves no trace in it. The
separate "a dry run happened" confirmation lives in :mod:`fcsa.confirmations`,
inside fcsa's own state directory instead of the scanned folder.
"""

from __future__ import annotations

import json
import tempfile
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

MEMORY_FILENAME = "processing-csa.json"
MEMORY_SCHEMA = "fcsa.processing-memory.v1"


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class FileRecord:
    size: int
    mtime: float
    hash: str | None = None
    category: str | None = None
    actions_applied: list[str] = field(default_factory=list)
    last_processed_at: str | None = None
    status: str = "processed"  # processed | skipped_locked | error | dry_run_only
    note: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "size": self.size,
            "mtime": self.mtime,
            "hash": self.hash,
            "category": self.category,
            "actions_applied": list(self.actions_applied),
            "last_processed_at": self.last_processed_at,
            "status": self.status,
            "note": self.note,
        }

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> FileRecord:
        return cls(
            size=raw.get("size", -1),
            mtime=raw.get("mtime", 0.0),
            hash=raw.get("hash"),
            category=raw.get("category"),
            actions_applied=list(raw.get("actions_applied", [])),
            last_processed_at=raw.get("last_processed_at"),
            status=raw.get("status", "processed"),
            note=raw.get("note"),
        )


@dataclass
class ProcessingMemory:
    scan_path: Path
    settings_fingerprint: str | None = None
    updated_at: str | None = None
    files: dict[str, FileRecord] = field(default_factory=dict)
    stale: bool = False  # computed at load time, not persisted directly under this name

    @property
    def memory_path(self) -> Path:
        return self.scan_path / MEMORY_FILENAME

    def is_known(self, rel_path: str) -> bool:
        return rel_path in self.files

    def fs_changed(self, rel_path: str, size: int, mtime: float) -> bool:
        """True if this file is unknown to the memory, or its size/mtime
        changed since we last recorded it — a real filesystem change,
        independent of whether the settings fingerprint drifted."""
        record = self.files.get(rel_path)
        if record is None:
            return True
        return record.size != size or record.mtime != mtime

    def needs_rescan(self, rel_path: str, size: int, mtime: float) -> bool:
        """True if the file needs (re-)processing for *any* reason: it is new
        or changed on disk, or the whole memory is stale because the settings
        fingerprint drifted (a config change), which invalidates prior
        categorization decisions even for untouched files."""
        return self.stale or self.fs_changed(rel_path, size, mtime)

    def record(self, rel_path: str, record: FileRecord) -> None:
        self.files[rel_path] = record

    def forget(self, rel_path: str) -> None:
        self.files.pop(rel_path, None)

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": MEMORY_SCHEMA,
            "scan_path": str(self.scan_path),
            "settings_fingerprint": self.settings_fingerprint,
            "updated_at": self.updated_at,
            "files": {rel: rec.to_dict() for rel, rec in self.files.items()},
        }

    def save(self) -> None:
        self.updated_at = _now_iso()
        self.memory_path.parent.mkdir(parents=True, exist_ok=True)
        # The inbox is input, so an existing predictable name may be a link
        # to an unrelated file. Create a fresh file exclusively and retain
        # its handle for writing; only replace the final directory entry.
        tmp_path = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.memory_path.parent,
                prefix=".processing-csa.",
                suffix=".json.tmp",
                delete=False,
            ) as fh:
                tmp_path = Path(fh.name)
                json.dump(self.to_dict(), fh, ensure_ascii=False, indent=2, sort_keys=True)
            tmp_path.replace(self.memory_path)
        finally:
            if tmp_path is not None:
                tmp_path.unlink(missing_ok=True)


def load_memory(scan_path: Path, current_fingerprint: str) -> ProcessingMemory:
    """Load processing-csa.json for a scan path, or create an empty one.

    ``stale`` is set whenever the stored fingerprint differs from
    ``current_fingerprint`` — including the very first load (no stored
    fingerprint yet counts as "different", but an empty/new memory has no
    files to reassess anyway, so this is harmless).
    """

    memory_path = scan_path / MEMORY_FILENAME
    if not memory_path.is_file():
        return ProcessingMemory(scan_path=scan_path, settings_fingerprint=current_fingerprint, stale=False)

    with memory_path.open("r", encoding="utf-8") as fh:
        raw = json.load(fh)

    stored_fingerprint = raw.get("settings_fingerprint")
    files = {rel: FileRecord.from_dict(r) for rel, r in raw.get("files", {}).items()}
    is_stale = stored_fingerprint != current_fingerprint
    mem = ProcessingMemory(
        scan_path=scan_path,
        settings_fingerprint=stored_fingerprint,
        updated_at=raw.get("updated_at"),
        files=files,
        stale=is_stale,
    )
    return mem
