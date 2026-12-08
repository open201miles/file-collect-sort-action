"""fcsa — file-collect-sort-action.

A configuration-driven agent that scans folders, categorizes files against
declared templates, and applies a stepped sequence of actions (move, copy,
duplicate-check, delete, OCR extraction, information placement).

Public entry points live in :mod:`fcsa.pipeline`. The CLI is in
:mod:`fcsa.cli`.
"""

__version__ = "0.1.4"
