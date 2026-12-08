# Third-Party Licenses & Transparency Notice

> **Project:** `open201miles/file-collect-sort-action` (`fcsa`)<br/>
> **Audited:** 2026-09-23 (Pfad B Discoverability) / 2026-09-29 (Pfad A Repository Hygiene, CI Lifecycle & Plaintext SBOM Audit) / 2026-10-01 (Pfad B Discoverability, Visual Architecture & Level 1 SBOM Re-Audit) / 2026-10-30 (Pfad A CI-Matrix-Härtung, Safe Temp Storage & Level 1 SBOM Re-Audit) / 2026-11-14 (Pfad A Repository Hygiene, PEP 621 Optional-Deps, Privacy Gate & Contract Audit)<br/>
> **Repository License:** [MIT License](LICENSE)<br/>
> **Attribution:** [NOTICE](NOTICE)<br/>
> **Architecture & Privacy:** 100% Local-First, Zero-Egress Core, Unprivileged User-Mode (`RunAsInvoker`)

---

## Executive Summary & Compliance Assurance

`file-collect-sort-action` (`fcsa`) is architected with a strict standard: **the core file triage, scanning, fingerprinting, and action pipeline has zero mandatory external runtime dependencies**. The runtime is built entirely on the Python Standard Library. Optional extensions (such as command-based OCR via Tesseract or `fc_ocr`) are invoked exclusively through isolated subprocess abstractions without bundling external binaries or embedding network clients into the core distribution.

All direct, optional, and development dependencies used or referenced in `file-collect-sort-action` are licensed under strictly **permissive open-source licenses** (MIT, Apache 2.0, PSFL). There are **zero copyleft or AGPL-style viral dependencies**, ensuring full compatibility for corporate environments, automation pipelines, academic deployments, and proprietary integrations. Canonical attribution for Lukas Geiger, the `open201miles` family, and the `open-bricks` ecosystem is formally preserved in the root `NOTICE` file.

Furthermore, `file-collect-sort-action` operates under an uncompromising **Zero-Egress Privacy Boundary**:
1. The core engine initializes no HTTP, WebSocket, or TCP/UDP network sockets; file operations remain 100% local to the host machine.
2. File contents, metadata, and OCR-extracted text are processed in-memory or persisted strictly to local destination folders and sidecars, never leaving the local device.
3. Execution runs strictly in unprivileged user mode (`RunAsInvoker`), never requesting root or Administrator privileges.

---

## Runtime & Optional Dependency Matrix

| Package / Tool | Role / Functional Scope | License | Project Repository / Source |
|:---|:---|:---|:---|
| **Python Standard Library** | Core scanning, cryptographic hashing (`hashlib`), file mutations (`shutil`), JSON parsing, dataclasses, CLI | [PSFL-2.0](https://docs.python.org/3/license.html) | [python/cpython](https://github.com/python/cpython) |
| **Tesseract OCR** *(optional CLI tool)* | Optical character recognition binary for image-to-text extraction via command backend | [Apache-2.0](https://github.com/tesseract-ocr/tesseract/blob/main/LICENSE) | [tesseract-ocr/tesseract](https://github.com/tesseract-ocr/tesseract) |
| **fc_ocr** *(optional tool adapter)* | MCP OCR tool provided by `filecommander-mcp` for desktop automation agents | [MIT](https://github.com/open201miles/filecommander-mcp) | [open201miles/filecommander-mcp](https://github.com/open201miles/filecommander-mcp) |

---

## Development & Quality Assurance Tooling

| Package | Usage & Purpose | License | Source / Upstream |
|:---|:---|:---|:---|
| **pytest** | Automated test runner, contract validation suites, tmp_path fixtures | [MIT](https://github.com/pytest-dev/pytest/blob/main/LICENSE) | [pytest-dev/pytest](https://github.com/pytest-dev/pytest) |
| **ruff** | High-performance Python linter and code style enforcement | [MIT / Apache-2.0](https://github.com/astral-sh/ruff/blob/main/LICENSE-MIT) | [astral-sh/ruff](https://github.com/astral-sh/ruff) |
| **build 1.6.1** | PEP 517 build frontend; unyanked PyPA standard packaging tool | [MIT](https://github.com/pypa/build/blob/main/LICENSE) | [pypa/build](https://github.com/pypa/build) |
| **setuptools** | Package build backend (PEP 517 / PEP 621 compliant packaging) | [MIT](https://github.com/pypa/setuptools/blob/main/LICENSE) | [pypa/setuptools](https://github.com/pypa/setuptools) |
| **wheel 0.48.0** | CI wheel tooling; includes the CVE-2026-24049 fix | [MIT](https://github.com/pypa/wheel/blob/main/LICENSE.txt) | [pypa/wheel](https://github.com/pypa/wheel) |

CI pin updated on 2026-10-30. The build frontend pin was updated to unyanked `build==1.6.1`. The patched `wheel unpack` release starts at
0.46.2 ([upstream advisory](https://github.com/pypa/wheel/security/advisories/GHSA-8rrh-rw8j-w5fx)).

---

## Level 1 SBOM Invariant Cross-Reference Matrix

The following matrix maps the architectural runtime invariants (`INV-LOCAL-01` to `INV-SLA-10`) to the underlying open-source components, operating system interfaces, and verification mechanisms:

| Invariant ID | Invariant Scope | Underlying Implementation / Component | Applicable License | Compliance Assurance |
|:---:|---|---|---|---|
| **INV-LOCAL-01** | Zero-Egress / 100% Offline | Python Standard Library (`pathlib`, `hashlib`, `shutil`) | PSFL-2.0 | Pure offline execution; zero external HTTP/TCP/UDP network sockets |
| **INV-SEC-02** | Non-Elevation (RunAsInvoker) | Native Operating System Process Execution | N/A | Strictly unprivileged user-mode execution; zero Administrator elevation |
| **INV-GATE-03** | Mandatory Dry-Run Gate | `fcsa.confirmations` / `dry_run_confirmations.json` | MIT (fcsa) | Live runs fail-closed until prior dry-run preview is recorded |
| **INV-FPT-04** | Cryptographic Settings Digest | `fcsa.fingerprint` (`hashlib.sha256`) | PSFL-2.0 | Combined SHA-256 hash of 3 configs; drifts immediately re-arm gate |
| **INV-DEL-05** | Fail-Closed Double-Gated Delete | `fcsa.trash` (`trash_dir` relocation) | MIT (fcsa) | Defaults to non-destructive trash; hard unlink requires dual opt-in |
| **INV-PTH-06** | Strict Path Allowlist Guard | `fcsa.config` (`PathNotAllowedError`, `.PRIVAT`) | MIT (fcsa) | Rejects paths outside allowlist or containing sensitive segments |
| **INV-MEM-07** | Per-Folder Processing Memory | `fcsa.memory` (`processing-csa.json`) | MIT (fcsa) | Local folder ledger records applied action IDs for idempotency |
| **INV-STP-08** | Configurable Stepping Semantics | `fcsa.actions` (Ordered vs. Set Dispatch) | MIT (fcsa) | Deterministic sequential execution preserving intentional duplicates |
| **INV-LLM-09** | Bilingual Parity & LLM-Ready | Documentation Architecture (`llms.txt`, READMEs) | MIT (fcsa) | 18-point bilingual navigation with dual reciprocal HTML anchors |
| **INV-SLA-10** | 48h Security Response SLA | Coordinated Vulnerability Policy (`SECURITY.md`) | MIT (fcsa) | Binding 48h initial response and 5-business-day triage commitment |

---

## Copyleft & Legal Compliance Summary

1. **Zero-Copyleft Isolation Guarantee**: 0% viral copyleft dependencies (no GPL, AGPL, or LGPL components in core runtime). 100% Python Standard Library core.
2. **Unprivileged RunAsInvoker Non-Elevation Certification**: The core engine runs strictly under standard user permissions without administrative elevation.
3. **Air-Gapped Zero-Egress Guarantee**: No external telemetry, phone-home, or unverified network connections during execution.
4. **Attribution & Notice**: Canonical root attribution notice is maintained in [`NOTICE`](NOTICE).
5. **Audit Certification**: Formally audited on **2026-09-23** for Pfad B Discoverability, Level 1 SBOM & Design Parity, and re-verified on **2026-09-29** for Pfad A Repository Hygiene, CI Lifecycle & Plaintext SBOM Audit. A standalone plaintext version of this inventory is provided in [`THIRD_PARTY_LICENSES.txt`](THIRD_PARTY_LICENSES.txt).

---

## Full License Texts (Excerpts & Notices)

### 1. Python Software Foundation License Version 2 (PSFL-2.0)
Python standard library modules (e.g. `hashlib`, `json`, `pathlib`, `re`, `shutil`, `sys`, `time`, `dataclasses`, `argparse`) are used under the PSF License Agreement.
Copyright (c) 2001-2026 Python Software Foundation. All rights reserved.

### 2. MIT License (MIT)
Used by `pytest`, `ruff`, `setuptools`, and `fc_ocr`.
> Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:  
> The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

### 3. Apache License, Version 2.0 (Apache-2.0)
Used by `ruff` (dual-licensed) and `tesseract`.
> Licensed under the Apache License, Version 2.0 (the "License"); you may not use this file except in compliance with the License. You may obtain a copy of the License at `http://www.apache.org/licenses/LICENSE-2.0`.
