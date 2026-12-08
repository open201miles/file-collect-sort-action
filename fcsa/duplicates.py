"""Hash-based duplicate detection against a target folder.

Kept intentionally simple (stdlib ``hashlib`` only) so fcsa works standalone.
When the FileCommander MCP is available in an agent harness, ``fc_checksum``
/ ``fc_detect_duplicates`` may be faster for large trees, but fcsa's own core
must not depend on it — see the recycling note in README.md.
"""

from __future__ import annotations

import hashlib
import shutil
from dataclasses import dataclass
from pathlib import Path

CHUNK_SIZE = 1024 * 1024


def compute_file_hash(path: Path, algorithm: str = "sha256") -> str:
    hasher = hashlib.new(algorithm)
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(CHUNK_SIZE)
            if not chunk:
                break
            hasher.update(chunk)
    return hasher.hexdigest()


def find_duplicate_in_target(target_dir: Path, src_hash: str, algorithm: str = "sha256") -> Path | None:
    """Return the first existing file in target_dir whose content hash matches
    src_hash, or None. Non-recursive by design: a target folder is a sorted
    destination, not a tree to crawl for near-duplicates elsewhere."""
    if not target_dir.is_dir():
        return None
    for candidate in target_dir.iterdir():
        if not candidate.is_file():
            continue
        try:
            if compute_file_hash(candidate, algorithm) == src_hash:
                return candidate
        except OSError:
            continue
    return None


@dataclass
class DuplicateResolution:
    mode: str
    action_taken: str  # "skip" | "overwrite" | "renamed" | "quarantined"
    final_target: Path | None


def resolve_target_path(target_dir: Path, filename: str, mode: str) -> str:
    """Compute a collision-free filename inside target_dir for 'rename' mode."""
    stem = Path(filename).stem
    suffix = Path(filename).suffix
    candidate = target_dir / filename
    counter = 1
    while candidate.exists():
        candidate = target_dir / f"{stem}__dup{counter}{suffix}"
        counter += 1
    return candidate.name


def resolve_duplicate(
    src: Path,
    target_dir: Path,
    existing: Path,
    mode: str,
    *,
    quarantine_dir: Path | None = None,
) -> DuplicateResolution:
    """Decide (and, unless dry_run is handled by the caller, execute) what
    happens when ``src`` hashes identically to ``existing`` inside
    ``target_dir``. Execution of the filesystem side effect is the caller's
    responsibility for skip/overwrite/rename; quarantine is handled here
    because it needs its own directory."""

    if mode == "skip":
        return DuplicateResolution(mode=mode, action_taken="skip", final_target=None)
    if mode == "overwrite":
        return DuplicateResolution(mode=mode, action_taken="overwrite", final_target=existing)
    if mode == "rename":
        new_name = resolve_target_path(target_dir, src.name, mode)
        return DuplicateResolution(mode=mode, action_taken="renamed", final_target=target_dir / new_name)
    if mode == "quarantine":
        if quarantine_dir is None:
            quarantine_dir = target_dir / "_duplicates_quarantine"
        quarantine_dir.mkdir(parents=True, exist_ok=True)
        new_name = resolve_target_path(quarantine_dir, src.name, "rename")
        return DuplicateResolution(mode=mode, action_taken="quarantined", final_target=quarantine_dir / new_name)

    raise ValueError(f"Unbekannter duplicate-Modus: {mode!r}")


def move_or_copy(src: Path, dest: Path, *, copy: bool) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if copy:
        shutil.copy2(src, dest)
    else:
        shutil.move(str(src), str(dest))
