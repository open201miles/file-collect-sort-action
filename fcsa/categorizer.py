"""Category matching: filename/extension/content templates plus checks & gates.

Detection order is the order categories appear in categories-definitions.json
(first match wins). A category only "wins" if every check and gate it
declares also passes; otherwise matching continues to the next category, and
if nothing matches, the configured fallback category is used.

Checks/gates are small declarative validators, e.g.::

    {"type": "min_size_bytes", "value": 1024}
    {"type": "max_size_bytes", "value": 52428800}
    {"type": "requires_extension_in", "value": [".pdf", ".docx"]}

The distinction between "checks" and "gates" is documentation-only at this
version (both must pass) — kept as two separate config keys because the spec
names them separately and a future version may give gates a stricter
all-or-nothing veto versus checks contributing to a score.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from fcsa.config import CategoriesDefinitions, CategoryDef


@dataclass
class MatchResult:
    category_id: str
    matched_category: bool  # False => fallback was used
    reason: str


def _read_text_snippet(path: Path, max_bytes: int = 65536) -> str | None:
    """Best-effort plain-text read for content_patterns matching. Returns
    None (never raises) for binary files, unreadable files, or files that
    fail to decode as UTF-8/Latin-1 — content matching is opportunistic, not
    a substitute for the OCR action."""
    try:
        if not path.is_file():
            return None
        with path.open("rb") as fh:
            chunk = fh.read(max_bytes)
    except OSError:
        return None
    for encoding in ("utf-8", "latin-1"):
        try:
            return chunk.decode(encoding)
        except UnicodeDecodeError:
            continue
    return None


_CHECK_HANDLERS: dict[str, Callable[[Path, int, dict[str, Any]], bool]] = {
    "min_size_bytes": lambda path, size, spec: size >= spec.get("value", 0),
    "max_size_bytes": lambda path, size, spec: size <= spec.get("value", float("inf")),
    "requires_extension_in": lambda path, size, spec: path.suffix.lower()
    in [str(x).lower() for x in spec.get("value", [])],
}


def _passes(path: Path, size: int, specs: tuple[dict[str, Any], ...]) -> bool:
    for spec in specs:
        handler = _CHECK_HANDLERS.get(spec.get("type", ""))
        if handler is None:
            # Unknown check type: fail closed rather than silently ignore —
            # a typo in a category's checks must not turn into "always pass".
            return False
        if not handler(path, size, spec):
            return False
    return True


def _category_matches(
    category: CategoryDef, path: Path, size: int, content: str | None
) -> bool:
    det = category.detection
    matched = False

    if det.extensions and path.suffix.lower() in det.extensions:
        matched = True

    if not matched and det.filename_patterns:
        name = path.name
        if any(p.search(name) for p in det.compiled_filename_patterns()):
            matched = True

    if not matched and det.content_patterns and content is not None and any(
        p.search(content) for p in det.compiled_content_patterns()
    ):
        matched = True

    if not matched:
        return False

    return _passes(path, size, category.checks) and _passes(path, size, category.gates)


def categorize(
    path: Path,
    size: int,
    categories: CategoriesDefinitions,
    *,
    read_content_for_matching: bool = True,
) -> MatchResult:
    content = _read_text_snippet(path) if read_content_for_matching else None

    for category in categories.ordered_for_matching():
        if category.id == categories.fallback_category_id:
            continue  # fallback is only used when nothing else matches
        if _category_matches(category, path, size, content):
            return MatchResult(category_id=category.id, matched_category=True, reason="detected")

    return MatchResult(
        category_id=categories.fallback_category_id,
        matched_category=False,
        reason="no category matched — fallback",
    )
