"""Pluggable OCR / text-extraction backend.

fcsa does not ship an OCR engine (per spec: "vorhandene Werkzeuge einbinden,
nicht neu bauen"). Instead ``ocr_extract`` calls out to whatever the config
declares:

- ``{"type": "none"}``      — no-op, returns "" (the safe default)
- ``{"type": "command", "command": ["tool", "{file}"], "timeout": 60}``
  — runs an external CLI, substituting ``{file}`` with the absolute file
  path, and captures stdout as the extracted text. This is the integration
  point for existing tools such as the FileCommander MCP's ``fc_ocr``, the
  ``dokument-ingest`` skill's backends, or a plain ``tesseract`` install —
  none of which fcsa needs to know about directly.
"""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any


class OcrBackendError(Exception):
    pass


def run_ocr_backend(backend_cfg: dict[str, Any], file_path: Path) -> str:
    backend_type = backend_cfg.get("type", "none")

    if backend_type == "none":
        return ""

    if backend_type == "command":
        command = backend_cfg.get("command")
        if not command:
            raise OcrBackendError("ocr backend type 'command' braucht ein 'command'-Array")
        substituted = [str(part).replace("{file}", str(file_path)) for part in command]
        timeout = backend_cfg.get("timeout", 60)
        try:
            result = subprocess.run(
                substituted,
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise OcrBackendError(f"OCR-Backend-Aufruf fehlgeschlagen: {exc}") from exc
        if result.returncode != 0:
            raise OcrBackendError(
                f"OCR-Backend beendete mit Code {result.returncode}: {result.stderr.strip()}"
            )
        return result.stdout

    raise OcrBackendError(f"Unbekannter ocr_backend.type: {backend_type!r}")
