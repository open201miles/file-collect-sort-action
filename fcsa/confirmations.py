"""Dry-run confirmation tracking — deliberately kept OUT of the scanned folder.

The spec pins the *processing memory* (``processing-csa.json``) to each scan
path. It says nothing about where the "a dry run happened" record lives, and
putting that record inside the very folder a dry run is supposed to leave
untouched would break the "dry run has zero footprint on the scanned folder"
guarantee. So confirmations live entirely inside ``config.state_dir`` — a
directory fcsa owns, never inside a scan path.

A confirmation is valid only for the exact settings fingerprint it was
recorded under; a settings change (drift in config.json /
categories-definitions.json / action-rules.json) makes any stored
confirmation for that path stop counting, without any extra bookkeeping
needed — the fingerprint comparison handles it for free.
"""

from __future__ import annotations

import json
import tempfile
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

CONFIRMATIONS_FILENAME = "dry_run_confirmations.json"


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class ConfirmationStore:
    state_dir: Path
    data: dict[str, dict[str, Any]] = field(default_factory=dict)

    @property
    def _path(self) -> Path:
        return self.state_dir / CONFIRMATIONS_FILENAME

    def is_confirmed(self, scan_path: Path, fingerprint: str) -> bool:
        entry = self.data.get(str(scan_path.resolve()))
        return bool(entry) and entry.get("fingerprint") == fingerprint

    def confirm(self, scan_path: Path, fingerprint: str) -> None:
        self.data[str(scan_path.resolve())] = {
            "fingerprint": fingerprint,
            "confirmed_at": _now_iso(),
        }

    def save(self) -> None:
        self.state_dir.mkdir(parents=True, exist_ok=True)
        tmp_path = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.state_dir,
                prefix=".dry_run_confirmations.",
                suffix=".json.tmp",
                delete=False,
            ) as fh:
                tmp_path = Path(fh.name)
                json.dump(self.data, fh, ensure_ascii=False, indent=2, sort_keys=True)
            tmp_path.replace(self._path)
        finally:
            if tmp_path is not None:
                tmp_path.unlink(missing_ok=True)


def load(state_dir: Path) -> ConfirmationStore:
    path = state_dir / CONFIRMATIONS_FILENAME
    if not path.is_file():
        return ConfirmationStore(state_dir=state_dir, data={})
    with path.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    return ConfirmationStore(state_dir=state_dir, data=data)
