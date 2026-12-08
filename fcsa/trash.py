"""Fail-closed delete.

``delete`` is never a hard filesystem delete by default. A file is always
moved into the module's ``trash_dir`` first. A real, unrecoverable delete
only happens when BOTH gates agree:

1. the category's action-rules.json ``delete.hard_delete`` is ``true``, AND
2. the top-level config.json ``allow_hard_delete`` is ``true``.

Either gate alone is not enough — this is a deliberate double-flag design so
that a single wrong line in one file cannot enable permanent data loss.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from fcsa.errors import HardDeleteNotAllowedError


def _timestamp_suffix() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%f")


def move_to_trash(src: Path, trash_dir: Path, *, source_root: Path) -> Path:
    """Move src into trash_dir, preserving its path relative to source_root so
    the origin stays reconstructible, with a timestamp suffix to avoid
    collisions between repeated deletes of same-named files."""
    rel = src.relative_to(source_root)
    dest = trash_dir / rel.parent / f"{rel.stem}__{_timestamp_suffix()}{rel.suffix}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    src.replace(dest)
    return dest


def hard_delete(src: Path, *, category_hard_delete: bool, config_allow_hard_delete: bool) -> None:
    if not (category_hard_delete and config_allow_hard_delete):
        raise HardDeleteNotAllowedError(
            "hard_delete verlangt sowohl action-rules.json delete.hard_delete=true "
            "ALS AUCH config.json allow_hard_delete=true. "
            f"(category={category_hard_delete}, config={config_allow_hard_delete})"
        )
    src.unlink()
