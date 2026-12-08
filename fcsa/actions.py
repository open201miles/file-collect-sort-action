"""Action engine: turns a category's declared action sequence into concrete,
ordered handler dispatches — honouring the exact stepping semantics from the
spec.

Stepping semantics (``categories-definitions.json`` → ``default_stepping``):

- ``true``  — actions run **left to right, exactly as listed**. If an action
  id appears twice in ``default_actions``, it is dispatched twice.
- ``false`` — order does not matter, so the action list is treated as an
  unordered *set*: duplicates are collapsed (first occurrence wins) and each
  action id is dispatched once. Dispatch order is still deterministic
  (first-occurrence order) purely for reproducible logs, not because order is
  meaningful.

Every action id is *dispatched* even when a prior step already decided the
file should be skipped (e.g. ``duplicate_check`` resolved to "skip") — the
dispatch is recorded in ``ctx.call_log`` either way, but destructive handlers
(``move``/``copy``/``delete``) turn into a no-op and say so in the plan. This
keeps "an action id was listed N times → dispatched N times" true regardless
of what upstream steps decided, which is what the spec asks for.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from fcsa.config import ActionRuleSet, CategoryDef, Config
from fcsa.duplicates import (
    compute_file_hash,
    find_duplicate_in_target,
    move_or_copy,
    resolve_duplicate,
    resolve_target_path,
)
from fcsa.errors import ConfigError, HardDeleteNotAllowedError
from fcsa.ocr import OcrBackendError, run_ocr_backend
from fcsa.trash import hard_delete, move_to_trash


def get_action_sequence(category: CategoryDef) -> list[str]:
    if category.default_stepping:
        return list(category.default_actions)
    seen: list[str] = []
    for action_id in category.default_actions:
        if action_id not in seen:
            seen.append(action_id)
    return seen


@dataclass
class PlanStep:
    action: str
    detail: str
    would_mutate_fs: bool


@dataclass
class ActionContext:
    scan_root: Path
    original_path: Path
    category: CategoryDef
    rule: ActionRuleSet
    config: Config
    dry_run: bool

    current_path: Path = field(init=False)
    exists: bool = field(init=False, default=True)
    skip_remaining: bool = False
    src_hash: str | None = None
    pending_final_target: Path | None = None
    pending_duplicate_action: str | None = None
    collected_info: dict[str, str] = field(default_factory=dict)
    call_log: list[str] = field(default_factory=list)
    applied: list[str] = field(default_factory=list)
    plan: list[PlanStep] = field(default_factory=list)
    had_error: bool = False

    def __post_init__(self) -> None:
        self.current_path = self.original_path

    def note(self, action: str, detail: str, *, would_mutate_fs: bool) -> None:
        self.plan.append(PlanStep(action=action, detail=detail, would_mutate_fs=would_mutate_fs))


def _resolve_target_dir(category: CategoryDef, params: dict[str, Any]) -> Path:
    target = params.get("target", "default")
    if target in (None, "default"):
        if not category.default_target:
            raise ConfigError(
                f"Kategorie {category.id!r}: kein default_target gesetzt, aber "
                f"action-rules.json verlangt target='default'"
            )
        return Path(category.default_target)
    return Path(target)


# --------------------------------------------------------------------------
# handlers
# --------------------------------------------------------------------------


def _handle_duplicate_check(ctx: ActionContext) -> None:
    ctx.call_log.append("duplicate_check")
    if not ctx.exists:
        ctx.note("duplicate_check", "uebersprungen: Datei nicht mehr vorhanden", would_mutate_fs=False)
        return

    params = ctx.rule.duplicate_check
    if "target" in params:
        target_params = params
    else:
        fallback_target = ctx.rule.move.get("target") or ctx.rule.copy.get("target") or "default"
        target_params = {"target": fallback_target}
    target_dir = _resolve_target_dir(ctx.category, target_params)
    algorithm = ctx.config.duplication_rules.hash_algorithm
    mode = params.get("mode", ctx.config.duplication_rules.on_duplicate)

    if ctx.src_hash is None:
        ctx.src_hash = compute_file_hash(ctx.current_path, algorithm)

    existing = find_duplicate_in_target(target_dir, ctx.src_hash, algorithm)
    if existing is None:
        ctx.note("duplicate_check", f"keine Duplikate in {target_dir}", would_mutate_fs=False)
        return

    resolution = resolve_duplicate(ctx.current_path, target_dir, existing, mode)
    ctx.pending_duplicate_action = resolution.action_taken
    if resolution.action_taken == "skip":
        ctx.skip_remaining = True
        ctx.note(
            "duplicate_check",
            f"Duplikat von {existing} gefunden -> skip (weitere Aktionen entfallen)",
            would_mutate_fs=False,
        )
        return

    ctx.pending_final_target = resolution.final_target
    ctx.note(
        "duplicate_check",
        f"Duplikat von {existing} gefunden -> {resolution.action_taken} nach {resolution.final_target}",
        would_mutate_fs=False,
    )


def _dest_for_move_or_copy(ctx: ActionContext, params: dict[str, Any]) -> Path:
    if ctx.pending_final_target is not None:
        return ctx.pending_final_target
    target_dir = _resolve_target_dir(ctx.category, params)
    dest = target_dir / ctx.current_path.name
    if dest.exists():
        # No duplicate_check ran (or it found nothing to reconcile the name
        # against): avoid silently clobbering an unrelated file with the same
        # name by falling back to a collision-safe rename.
        dest = target_dir / resolve_target_path(target_dir, ctx.current_path.name, "rename")
    return dest


def _handle_move(ctx: ActionContext) -> None:
    ctx.call_log.append("move")
    if ctx.skip_remaining:
        ctx.note("move", "uebersprungen (duplicate_check=skip)", would_mutate_fs=False)
        return
    if not ctx.exists:
        ctx.note("move", "uebersprungen: Datei nicht mehr vorhanden", would_mutate_fs=False)
        return

    dest = _dest_for_move_or_copy(ctx, ctx.rule.move)
    if ctx.dry_run:
        ctx.note("move", f"(dry-run) wuerde verschieben nach {dest}", would_mutate_fs=True)
        return

    move_or_copy(ctx.current_path, dest, copy=False)
    ctx.current_path = dest
    ctx.applied.append("move")
    ctx.note("move", f"verschoben nach {dest}", would_mutate_fs=True)


def _handle_copy(ctx: ActionContext) -> None:
    ctx.call_log.append("copy")
    if ctx.skip_remaining:
        ctx.note("copy", "uebersprungen (duplicate_check=skip)", would_mutate_fs=False)
        return
    if not ctx.exists:
        ctx.note("copy", "uebersprungen: Datei nicht mehr vorhanden", would_mutate_fs=False)
        return

    dest = _dest_for_move_or_copy(ctx, ctx.rule.copy)
    if ctx.dry_run:
        ctx.note("copy", f"(dry-run) wuerde kopieren nach {dest}", would_mutate_fs=True)
        return

    move_or_copy(ctx.current_path, dest, copy=True)
    ctx.applied.append("copy")
    ctx.note("copy", f"kopiert nach {dest}", would_mutate_fs=True)


def _handle_delete(ctx: ActionContext) -> None:
    ctx.call_log.append("delete")
    if ctx.skip_remaining:
        ctx.note("delete", "uebersprungen (duplicate_check=skip)", would_mutate_fs=False)
        return
    if not ctx.exists:
        ctx.note("delete", "uebersprungen: Datei nicht mehr vorhanden", would_mutate_fs=False)
        return

    hard_delete_requested = bool(ctx.rule.delete.get("hard_delete", False))

    if ctx.dry_run:
        mode = "hart geloescht" if hard_delete_requested else "in den Papierkorb verschoben"
        ctx.note("delete", f"(dry-run) wuerde {mode} werden", would_mutate_fs=True)
        return

    if hard_delete_requested:
        try:
            hard_delete(
                ctx.current_path,
                category_hard_delete=hard_delete_requested,
                config_allow_hard_delete=ctx.config.allow_hard_delete,
            )
            ctx.exists = False
            ctx.applied.append("delete(hard)")
            ctx.note("delete", "hart geloescht", would_mutate_fs=True)
            return
        except HardDeleteNotAllowedError as exc:
            ctx.note(
                "delete",
                f"hard_delete verlangt, aber config verweigert -> fail-closed in Papierkorb ({exc})",
                would_mutate_fs=True,
            )
            # fall through to trash — never silently do nothing AND never
            # silently escalate to a hard delete the config did not grant.

    dest = move_to_trash(ctx.current_path, ctx.config.trash_dir, source_root=ctx.scan_root)
    ctx.current_path = dest
    ctx.exists = False
    ctx.applied.append("delete")
    ctx.note("delete", f"in Papierkorb verschoben: {dest}", would_mutate_fs=True)


def _handle_ocr_extract(ctx: ActionContext) -> None:
    ctx.call_log.append("ocr_extract")
    if not ctx.exists:
        ctx.note("ocr_extract", "uebersprungen: Datei nicht mehr vorhanden", would_mutate_fs=False)
        return

    backend_cfg = ctx.rule.ocr_extract.get("backend", ctx.config.ocr_backend)

    if ctx.dry_run:
        ctx.note(
            "ocr_extract",
            f"(dry-run) wuerde OCR-Backend aufrufen: {backend_cfg.get('type', 'none')}",
            would_mutate_fs=False,
        )
        return

    try:
        text = run_ocr_backend(backend_cfg, ctx.current_path)
    except OcrBackendError as exc:
        ctx.had_error = True
        ctx.note("ocr_extract", f"Fehler: {exc}", would_mutate_fs=False)
        return

    if text:
        ctx.collected_info["ocr_text"] = text
    ctx.applied.append("ocr_extract")
    ctx.note("ocr_extract", f"{len(text)} Zeichen extrahiert", would_mutate_fs=False)


_PLACEMENT_HANDLERS: dict[str, Callable[[ActionContext], str]] = {}


def _place_sidecar_file(ctx: ActionContext) -> str:
    sidecar = ctx.current_path.with_name(ctx.current_path.name + ".fcsa.txt")
    body = "\n\n".join(f"[{key}]\n{value}" for key, value in ctx.collected_info.items())
    sidecar.write_text(body, encoding="utf-8")
    return f"sidecar_file: {sidecar}"


def _place_processing_memory(ctx: ActionContext) -> str:
    # The actual write into processing-csa.json happens one layer up (the
    # pipeline owns the ProcessingMemory instance); here we just mark the
    # intent so the pipeline knows to carry collected_info into the record.
    ctx.collected_info["_placement_processing_memory"] = "requested"
    return "processing_memory: vorgemerkt fuer FileRecord.note"


def _place_filename_tag(ctx: ActionContext) -> str:
    if "__info" in ctx.current_path.stem:
        return f"filename_tag: bereits markiert ({ctx.current_path.name})"
    tagged = ctx.current_path.with_name(f"{ctx.current_path.stem}__info{ctx.current_path.suffix}")
    ctx.current_path.rename(tagged)
    ctx.current_path = tagged
    return f"filename_tag: umbenannt nach {tagged.name}"


_PLACEMENT_HANDLERS.update(
    {
        "sidecar_file": _place_sidecar_file,
        "processing_memory": _place_processing_memory,
        "filename_tag": _place_filename_tag,
    }
)


def _handle_place_information(ctx: ActionContext) -> None:
    ctx.call_log.append("place_information")
    if ctx.skip_remaining:
        ctx.note("place_information", "uebersprungen (duplicate_check=skip)", would_mutate_fs=False)
        return
    if not ctx.exists:
        ctx.note("place_information", "uebersprungen: Datei nicht mehr vorhanden", would_mutate_fs=False)
        return

    real_info = {k: v for k, v in ctx.collected_info.items() if not k.startswith("_placement_")}
    if ctx.dry_run:
        ctx.note(
            "place_information",
            f"(dry-run) wuerde platzieren via {list(ctx.rule.information_placement_order)} "
            f"(im echten Lauf gesammelte Informationen, hier keine gesammelt)",
            would_mutate_fs=True,
        )
        return
    if not real_info:
        ctx.note("place_information", "nichts zu platzieren (keine gesammelten Informationen)", would_mutate_fs=False)
        return

    for channel in ctx.rule.information_placement_order:
        handler = _PLACEMENT_HANDLERS.get(channel)
        if handler is None:
            ctx.note(
                "place_information",
                f"unbekannter Platzierungskanal ignoriert: {channel!r}",
                would_mutate_fs=False,
            )
            continue
        detail = handler(ctx)
        ctx.note("place_information", detail, would_mutate_fs=(channel != "processing_memory"))

    ctx.applied.append("place_information")


_HANDLERS: dict[str, Callable[[ActionContext], None]] = {
    "duplicate_check": _handle_duplicate_check,
    "move": _handle_move,
    "copy": _handle_copy,
    "delete": _handle_delete,
    "ocr_extract": _handle_ocr_extract,
    "place_information": _handle_place_information,
}


def execute(ctx: ActionContext, sequence: list[str]) -> ActionContext:
    for action_id in sequence:
        handler = _HANDLERS.get(action_id)
        if handler is None:
            raise ConfigError(f"Keine Handler-Implementierung fuer Aktion {action_id!r}")
        handler(ctx)
    return ctx
