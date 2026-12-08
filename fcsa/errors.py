"""Exceptions raised across fcsa."""

from __future__ import annotations


class FcsaError(Exception):
    """Base class for all fcsa errors."""


class ConfigError(FcsaError):
    """Raised when config.json / categories-definitions.json / action-rules.json
    is missing, malformed, or violates a safety rule (forbidden path segment,
    unknown category reference, ...)."""


class PathNotAllowedError(FcsaError):
    """Raised when an operation is attempted outside the configured scan_paths
    or against a path segment that is categorically forbidden
    (e.g. ``.PRIVAT`` / ``CREDENTIALS``)."""


class SafetyGateError(FcsaError):
    """Raised when a live (non-dry-run) run is attempted for a scan path that
    has not yet had a confirmed dry run, and ``--force-first-run`` was not
    passed explicitly."""


class HardDeleteNotAllowedError(FcsaError):
    """Raised when a category rule requests ``hard_delete`` but the top-level
    config does not carry the matching ``allow_hard_delete: true`` gate."""
