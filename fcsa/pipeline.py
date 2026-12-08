"""Wires scanner + categorizer + action engine + processing memory together.

This is the single entry point both the CLI and any embedding caller
(another module, a test) should use — nobody should have to hand-assemble
scanner/categorizer/actions themselves.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fcsa.actions import ActionContext, execute, get_action_sequence
from fcsa.categorizer import categorize
from fcsa.config import CategoryDef, Detection, LoadedConfig
from fcsa.confirmations import load as load_confirmations
from fcsa.errors import SafetyGateError
from fcsa.fingerprint import compute_settings_fingerprint
from fcsa.memory import FileRecord
from fcsa.scanner import ScannedFile, scan_path


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class FileRunResult:
    rel_path: str
    category_id: str
    matched_category: bool
    applied: list[str]
    call_log: list[str]
    plan: list[dict[str, Any]]
    had_error: bool
    status: str


@dataclass
class PathRunResult:
    scan_path: Path
    dry_run: bool
    files: list[FileRunResult] = field(default_factory=list)
    skipped_locked: list[str] = field(default_factory=list)
    unchanged_count: int = 0
    was_stale: bool = False


def _synthetic_fallback_category(category_id: str) -> CategoryDef:
    """A fallback id that has no explicit entry in categories-definitions.json
    gets a harmless no-op category: unclassified files are left exactly where
    they are until the config is extended to say what should happen to them."""
    return CategoryDef(
        id=category_id,
        display_name=category_id,
        detection=Detection(),
        checks=(),
        gates=(),
        default_target=None,
        default_actions=(),
        default_stepping=True,
    )


def compute_fingerprint(loaded: LoadedConfig) -> str:
    return compute_settings_fingerprint(loaded.raw_config, loaded.raw_categories, loaded.raw_action_rules)


def run_scan_path(
    loaded: LoadedConfig,
    scan_dir: Path,
    *,
    dry_run: bool,
    force_first_run: bool = False,
) -> PathRunResult:
    fingerprint = compute_fingerprint(loaded)
    confirmations = load_confirmations(loaded.config.state_dir)

    if (
        not dry_run
        and loaded.config.require_dry_run_before_live
        and not confirmations.is_confirmed(scan_dir, fingerprint)
        and not force_first_run
    ):
        raise SafetyGateError(
            f"{scan_dir}: noch kein bestaetigter Dry-Run vorhanden. "
            "Erst 'fcsa run --dry-run' fuer diesen Pfad ausfuehren, "
            "oder bewusst --force-first-run setzen."
        )

    # Reading processing-csa.json is not a side effect — only *writing* it
    # back is. A dry run reads it (to know what is new/changed for the
    # preview) but never calls memory.save(), so it leaves the scanned
    # folder exactly as it found it.
    outcome = scan_path(scan_dir, loaded.config, fingerprint)
    memory = outcome.memory

    result = PathRunResult(
        scan_path=scan_dir,
        dry_run=dry_run,
        skipped_locked=list(outcome.skipped_locked),
        was_stale=outcome.was_stale,
    )

    for scanned in outcome.scanned:
        if not scanned.needs_reassessment:
            result.unchanged_count += 1
            continue
        result.files.append(_process_one(loaded, scan_dir, scanned, memory, dry_run=dry_run))

    if dry_run:
        # The only persistent trace of a dry run: a confirmation record
        # inside fcsa's own state_dir (never inside scan_dir).
        confirmations.confirm(scan_dir, fingerprint)
        confirmations.save()
    else:
        memory.save()
    return result


def _process_one(
    loaded: LoadedConfig,
    scan_dir: Path,
    scanned: ScannedFile,
    memory,
    *,
    dry_run: bool,
) -> FileRunResult:
    match = categorize(scanned.path, scanned.size, loaded.categories)
    category = loaded.categories.get(match.category_id) or _synthetic_fallback_category(match.category_id)
    rule = loaded.action_rules.for_category(category.id)
    sequence = get_action_sequence(category)

    ctx = ActionContext(
        scan_root=scan_dir,
        original_path=scanned.path,
        category=category,
        rule=rule,
        config=loaded.config,
        dry_run=dry_run,
    )
    execute(ctx, sequence)

    status = "error" if ctx.had_error else ("dry_run_only" if dry_run else "processed")

    if not dry_run:
        note = None
        if "_placement_processing_memory" in ctx.collected_info:
            note = ctx.collected_info.get("ocr_text")
        record = FileRecord(
            size=scanned.size,
            mtime=scanned.mtime,
            hash=ctx.src_hash,
            category=category.id,
            actions_applied=list(ctx.applied),
            last_processed_at=_now_iso(),
            status=status,
            note=note,
        )
        memory.record(scanned.rel_path, record)

    return FileRunResult(
        rel_path=scanned.rel_path,
        category_id=category.id,
        matched_category=match.matched_category,
        applied=list(ctx.applied),
        call_log=list(ctx.call_log),
        plan=[{"action": p.action, "detail": p.detail, "would_mutate_fs": p.would_mutate_fs} for p in ctx.plan],
        had_error=ctx.had_error,
        status=status,
    )
