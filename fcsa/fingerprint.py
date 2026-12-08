"""Settings fingerprint — the "Einstellungsabdruck" from the spec.

A hash over the three effective config files (config.json,
categories-definitions.json, action-rules.json). Stored inside every
processing-csa.json. When the fingerprint recorded in a scan path's memory no
longer matches the fingerprint of the config currently in force, the memory
is considered stale: files that were already categorized under the old rules
must be reassessed, because the same file could now match a different
category or a different action sequence.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any

FINGERPRINT_VERSION = "fcsa.fingerprint.v1"


def _canonical(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(",", ":"))


def compute_settings_fingerprint(
    raw_config: dict[str, Any],
    raw_categories: dict[str, Any],
    raw_action_rules: dict[str, Any],
) -> str:
    """Deterministic sha256 over the three raw config dicts.

    Uses the *raw* JSON dicts (not the parsed dataclasses) so that even a
    change the parser currently ignores (a stray key, a reordered but
    semantically identical list is NOT ignored — see note below) is caught by
    re-scan logic upstream. Key order never matters (canonical JSON sorts
    keys), but *list* order does matter for categories-definitions.json,
    because default-actions order is meaningful (stepping semantics).
    """

    payload = _canonical(
        {
            "version": FINGERPRINT_VERSION,
            "config": raw_config,
            "categories": raw_categories,
            "action_rules": raw_action_rules,
        }
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()
