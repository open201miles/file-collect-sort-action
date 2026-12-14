<img src="assets/banner.svg" width="100%" alt="file-collect-sort-action Animated Banner">

# file-collect-sort-action (fcsa)

[![CI](https://github.com/open201miles/file-collect-sort-action/actions/workflows/ci.yml/badge.svg)](https://github.com/open201miles/file-collect-sort-action/actions/workflows/ci.yml)
[![Version](https://img.shields.io/badge/version-0.1.4-blue.svg)](pyproject.toml)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](pyproject.toml)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)](pyproject.toml)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-128%20passed%20%7C%20100%25%20green-brightgreen)](#tests)
[![Verified: 2026-11-14](https://img.shields.io/badge/verified-2026--11--14-blue.svg)](#tests)
[![Attribution](https://img.shields.io/badge/attribution-NOTICE-blue.svg)](NOTICE)
[![License Audit](https://img.shields.io/badge/license%20audit-0%25%20copyleft%20%7C%20permissive-success.svg)](THIRD_PARTY_LICENSES.md)
[![Last Checked](https://img.shields.io/badge/last--checked-2026--11--14-informational.svg)](CHANGELOG.md)
[![Security](https://img.shields.io/badge/security-Local--First-green.svg)](SECURITY.md)
[![Security SLA](https://img.shields.io/badge/security%20SLA-48h%20response%20%7C%205d%20triage-blue.svg)](SECURITY.md)
[![Privacy](https://img.shields.io/badge/privacy-Zero--Egress-brightgreen.svg)](SECURITY.md)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)
[![Ecosystem](https://img.shields.io/badge/ecosystem-open201miles-purple.svg)](https://github.com/open201miles)
[![Umbrella](https://img.shields.io/badge/umbrella-open--bricks-blueviolet.svg)](https://github.com/open-bricks)
[![LLM-Ready](https://img.shields.io/badge/LLM--Ready-llms.txt-orange.svg)](llms.txt)

[English](README.md) | [Deutsch](README_de.md)

> **LLM-Ready:** machine-readable context in [`llms.txt`](llms.txt).

A configuration-driven agent that scans folders, categorizes files against
declared detection templates, and applies a stepped sequence of actions:
duplicate-check, move, copy, delete, OCR/text extraction, and information
placement. Nothing runs on a real folder by accident — every scan path,
target path and destructive action is explicit configuration, and a live run
refuses to execute until a dry run for that path has been confirmed.

---

## Quick Navigation

1. [✨ Highlights & Core Philosophy](#highlights--core-philosophy)
2. [🎯 Target Personas & Discoverability](#target-personas--discoverability)
3. [⚖️ Comparative Matrix vs Alternatives](#comparative-matrix-vs-alternatives)
4. [🏗️ System Architecture Flow](#system-architecture-flow)
5. [🔄 End-to-End Task & Safety Lifecycle](#end-to-end-task--safety-lifecycle)
6. [🛡️ Governance & Runtime Invariants](#governance--runtime-invariants)
7. [💡 Why this exists (Reuse vs. Rebuild)](#why-this-exists-and-what-it-reuses-instead-of-rebuilding)
8. [🔒 Safety Model](#safety-model)
9. [📁 The Three Config Files & Processing Memory](#the-three-config-files--the-processing-memory)
10. [⚡ Stepping Semantics (Ordered vs. Set Mode)](#stepping-semantics-exact-as-specified)
11. [🚀 Quickstart](#quickstart)
12. [🤖 JSON Run Reports](#json-run-reports)
13. [🧪 Tests & Quality Assurance](#tests)
14. [🌐 Sibling Ecosystem & Partner Modules](#sibling-ecosystem--partner-modules)
15. [📊 Status & Readiness](#status)
16. [📄 Third-Party Licenses & Transparency](#third-party-licenses--transparency)
17. [🔐 Security Policy & Vulnerability Reporting](#security-policy--vulnerability-reporting)
18. [📜 Statutory Notice (§ 521 BGB) & License](#statutory-notice--license)

---

<a id="sec-01"></a><a id="highlights--core-philosophy"></a><a id="kernmerkmale--philosophie"></a>
## Highlights & Core Philosophy

- 🎯 **Configuration-Driven File Triage**: Scans folders, matches declared file detection templates (extension, filename regex, content signatures), and executes custom action chains without hardcoded file paths.
- 🛡️ **Mandatory Dry-Run-First Gate**: Prevents accidental mutations on live folders. Live runs (`fcsa run`) fail-closed until an operator or agent has confirmed a prior dry-run preview for that exact path.
- 🔑 **Cryptographic Settings Fingerprint (`fcsa.fingerprint`)**: Computes a combined SHA-256 digest of `config.json`, `categories-definitions.json`, and `action-rules.json`. Any rule change automatically re-arms the dry-run gate.
- 🗑️ **Fail-Closed Double-Gated Delete**: Files targeted for deletion are relocated non-destructively to `trash_dir` by default; permanent unlinking requires explicit opt-in in two independent config files.
- 🧠 **Per-Folder Processing Memory (`processing-csa.json`)**: Tracks categorized files, executed action IDs, and timestamps inside each scanned directory, ensuring idempotent execution and replay safety.
- ⚡ **Strict Stepping Semantics**: Supports deterministic ordered sequence dispatching (`default_stepping: true`, preserving intentional duplicate invocations) or set reduction (`default_stepping: false`).
- 🔌 **Zero Runtime Dependencies & Pluggable Extensibility**: Standard library core requires no external dependencies. Optional OCR text extraction connects smoothly to `fc_ocr`, Tesseract, or custom agent tools.

---

<a id="sec-02"></a><a id="target-personas--discoverability"></a><a id="zielgruppen--auffindbarkeit"></a>
## Target Personas & Discoverability

| Persona | Core Profile & Tech Stack | Architectural Friction & Pain Point | How `fcsa` Solves It |
|:---|:---|:---|:---|
| **[PERSONA-01] Autonomous AI Agent Engineers** | Building agent ingestion loops & multi-agent swarms (BACH, USMC, LangChain, AutoGen). | Uncontrolled file mutations, race conditions when moving assets, runaway rescan loops, and missing idempotent records. | Declarative detection templates, cryptographic settings fingerprint (`fcsa.fingerprint`), per-folder processing ledger (`processing-csa.json`), and deterministic action pipelines. |
| **[PERSONA-02] Local-First Privacy Advocates** | Organizing sensitive personal data (financial records, medical data, legal briefs, photos). | Commercial tools and cloud automation services silently exfiltrate document metadata or trigger unwanted remote telemetry. | 100% Zero-Egress core standard library, zero network sockets, unprivileged user mode (`RunAsInvoker`), and full data locality. |
| **[PERSONA-03] System Administrators & Power Users** | Managing crowded inboxes, downloads, dropboxes, and shared network directories. | Fragile shell/cron scripts lack preview safety, silently overwrite existing files, or permanently delete user data on errors. | Mandatory dry-run-first gate (`fcsa run` requires confirmed preview), SHA-256 duplicate collision handling, and fail-closed trash relocation (`trash_dir`). |
| **[PERSONA-04] Compliance, Safety & Governance Officers** | Regulating data governance policies and directory boundaries in enterprise environments. | Unconstrained scripts escaping allowed paths, deleting protected data, or modifying directories without cryptographic receipts. | Strict explicit `scan_paths` allowlist, defensive rejection of sensitive paths (`.PRIVAT`, `CREDENTIALS`), and auditable dry-run confirmation state. |

**High-Intent Discovery Keywords & Topic Tags:** `file-organizer`, `file-triage`, `sorting-agent`, `config-driven`, `local-first`, `zero-egress`, `dry-run`, `safety-gate`, `sha256-deduplication`, `declarative-pipeline`, `automation`, `developer-tools`, `python`, `cli`, `fail-closed`, `batch-processing`, `desktop-automation`, `open201miles`, `open-bricks`, `privacy-first`.

---

<a id="sec-03"></a><a id="comparative-matrix-vs-alternatives"></a><a id="vergleichsmatrix-gegenueber-alternativen"></a>
## Comparative Matrix vs Alternatives

| Architectural & Invariant Criterion | `fcsa` (`file-collect-sort-action`) | Ad-hoc Python/Shell Scripts | Hazel (macOS) | DropIt / FileJuggler (Windows) | Cloud Automation (Zapier / Make) |
|:---|:---|:---|:---|:---|:---|
| **INV-LOCAL-01: Zero-Egress & Data Privacy** | **100% Offline / Local-First (0 Sockets)** | Variable / Undefined | Local (Proprietary) | Local (Proprietary) | Unsafe (Cloud payload egress) |
| **INV-SEC-02: Non-Elevation & User Mode** | **Unprivileged (`RunAsInvoker`)** | Variable / Script-level | Standard User | Standard User | Cloud Multi-tenant Worker |
| **INV-GATE-03: Mandatory Dry-Run Gate** | **Enforced (Cryptographically Re-armed)** | None (runs live immediately) | Manual rule preview only | Partial manual preview | None |
| **INV-FPT-04: Settings Fingerprint (SHA-256)** | **Yes (`fcsa.fingerprint`)** | None (silent drifts) | None | None | None |
| **INV-DEL-05: Fail-Closed Double-Gated Delete** | **Yes (Default to `trash_dir`)** | No (`os.remove` unlinks instantly) | Move to Trash | Move to Trash / Hard delete | Instant permanent delete |
| **INV-PTH-06: Strict Path Allowlist Guard** | **Strict Allowlist + Sensitive Traversal Blocks** | Missing (arbitrary path writes) | Folder-scoped GUI | Folder-scoped GUI | Restricted Cloud Drives |
| **INV-MEM-07: Per-Folder Processing Memory** | **Yes (`processing-csa.json`)** | None (stateless re-triggers) | Internal opaque database | Internal application log | Cloud execution log |
| **INV-STP-08: Configurable Stepping Semantics** | **Ordered Sequence vs. Deduplicated Set** | Procedural script logic | Single-pass rules | Single-pass rules | Linear graph actions |
| **INV-LLM-09: Headless & Agent-Ready Context** | **Yes (CLI, JSON schema, `llms.txt`)** | Scripting only | No (GUI-centric only) | No (GUI-centric only) | Webhook-driven only |
| **INV-SLA-10: Security SLA & Multi-OS CI** | **48h Response SLA & Multi-OS CI** | None | Commercial vendor support | Sporadic / Inactive | Enterprise SLA tier |

---

<a id="sec-04"></a><a id="system-architecture-flow"></a><a id="systemarchitektur-fluss"></a>
## System Architecture Flow

### Four-View Architectural Topology

```
+=======================================================================================+
| VIEW 1: CLI RUNTIMES, CI WORKFLOWS & AUTOMATION ENTRY POINTS                         |
+=======================================================================================+
|  - CLI Interface: fcsa (init, run [--dry-run, --force-first-run, --json], status)     |
|  - GitHub Actions CI (ci.yml, stale.yml, welcome.yml, auto-assign.yml, label-sync.yml)|
|  - Developer & Integration Scripts (python -m fcsa.cli, pip install -e .)             |
+-------------------------------------------+-------------------------------------------+
                                            |
                                            v
+=======================================================================================+
| VIEW 2: FCSA SOVEREIGN TRIAGE ENGINE & PIPELINE ORCHESTRATOR                          |
+=======================================================================================+
|  - Incremental Scanner: fcsa.scanner (directory traversal, size & mtime tracking)    |
|  - Multi-Gate Categorizer: fcsa.categorizer (ext, name regex, content pattern match)  |
|  - Stepping Dispatcher: fcsa.actions (ordered sequence vs. deduplicated set dispatch) |
|  - Cryptographic Fingerprint Engine: fcsa.fingerprint (SHA-256 settings drift detector|
|  - Collision & Duplicate Arbiter: fcsa.duplicates (SHA-256 content match, rename/skip)|
|  - Pluggable OCR Backend Bridge: fcsa.ocr (optional external CLI / tool invocation)  |
+-------------------------------------------+-------------------------------------------+
                                            |
                                            v
+=======================================================================================+
| VIEW 3: RUNTIME PERSISTENCE, DECLARATIVE CONFIGS & AUDIT LEDGERS                      |
+=======================================================================================+
|  - Declarative Config Triad: config.json, categories-definitions.json, action-rules.js|
|  - Scanned Folder Ledger: processing-csa.json (idempotent memory & action IDs)     |
|  - Safety Confirmation State: dry_run_confirmations.json (cryptographic dry-run gate)|
|  - Machine-Readable Receipts: fcsa.run-report.v1 JSON Schema (structured execution)  |
|  - Level 1 SBOM Plain-Text Companion (THIRD_PARTY_LICENSES.txt Stand 2026-11-14)      |
+-------------------------------------------+-------------------------------------------+
                                            |
                                            v
+=======================================================================================+
| VIEW 4: LOCAL-FIRST PRIVACY, FAIL-CLOSED SAFETY & GOVERNANCE INVARIANTS               |
+=======================================================================================+
|  - 100% Local-First / Zero-Egress Network Isolation Perimeter (INV-LOCAL-01, 0 sockets|
|  - Unprivileged RunAsInvoker Non-Elevation Guarantee (INV-SEC-02, zero admin elevation|
|  - Mandatory Cryptographically Re-armed Dry-Run-First Safety Gate (INV-GATE-03)       |
|  - Fail-Closed Double-Gated Delete with Default Trash Relocation (INV-DEL-05)         |
|  - Strict Path Allowlist Defense & Sensitive Directory Rejection (INV-PTH-06)         |
|  - Statutory Notice § 521 BGB Gefälligkeitsrecht & 48h Security Response SLA (INV-SLA-10|
+=======================================================================================+
```

```mermaid
flowchart TD
    subgraph Intake ["Folder & Config Intake"]
        CFG["config.json<br/>(scan_paths, allowlists)"] --> FP["fcsa.fingerprint<br/>SHA-256 Settings Digest"]
        CAT["categories-definitions.json<br/>(Templates & Stepping)"] --> FP
        ACT["action-rules.json<br/>(Parameters & Targets)"] --> FP
        SCAN_DIR["Target Scan Directory"] --> SCN["fcsa.scanner<br/>Incremental Scanner"]
    end

    subgraph Gate ["Safety & Verification Gate"]
        FP --> CHK{"Settings Fingerprint<br/>Match?"}
        CHK -->|Drift Detected| REARM["Re-arm Dry-Run Gate<br/>(Invalidate Confirmation)"]
        CHK -->|Valid| CONF{"Dry-Run<br/>Confirmed?"}
        CONF -->|No| FAIL["ABORT (Fail-Closed)<br/>Dry-Run Required"]
        CONF -->|Yes / Confirmed| RUN["Dispatch to Pipeline"]
    end

    subgraph Pipeline ["Categorizer & Stepping Pipeline"]
        SCN --> CTG["fcsa.categorizer<br/>Template Matcher"]
        CTG --> STP["fcsa.actions<br/>Stepping Dispatcher"]
        STP -->|default_stepping: true| SEQ["Ordered Sequence Execution<br/>(Duplicates Preserved)"]
        STP -->|default_stepping: false| SET["Deduplicated Set Mode"]
    end

    subgraph Handlers ["Action Handlers & Mutators"]
        SEQ --> HND["Action Handlers"]
        SET --> HND
        HND --> DUP["duplicate_check<br/>SHA-256 Hashing"]
        HND --> MOV["move / copy<br/>Target Relocation"]
        HND --> DEL{"delete<br/>Hard Delete Allowed?"}
        DEL -->|No / Default| TRASH["trash_dir<br/>Safe Trash Relocation"]
        DEL -->|Double-Gated Yes| UNLINK["Permanent Unlink"]
        HND --> OCR["ocr_extract<br/>Pluggable Backend / fc_ocr"]
        HND --> PLC["place_information<br/>Sidecar / Memory / Filename Tag"]
    end

    subgraph Storage ["Processing State & Ledger"]
        HND --> MEM["processing-csa.json<br/>Per-Folder Processing Memory"]
        CONF -.->|Dry-Run Record| DRF["dry_run_confirmations.json<br/>state_dir (Safe Storage)"]
    end
```

---

<a id="sec-05"></a><a id="end-to-end-task--safety-lifecycle"></a><a id="end-to-end-aufgaben--sicherheits-lebenszyklus"></a>
## End-to-End Task & Safety Lifecycle

```mermaid
sequenceDiagram
    autonumber
    actor Operator as Operator / Agent
    participant CLI as fcsa CLI (run/status)
    participant Gate as Safety Gate & Fingerprint
    participant Scanner as fcsa.scanner
    participant Cat as fcsa.categorizer
    participant Actions as Action Stepper
    participant FS as Local Filesystem & Trash
    participant Mem as processing-csa.json

    Operator->>CLI: fcsa run --config-dir <dir> [--dry-run]
    CLI->>Gate: Evaluate Settings Fingerprint & Confirmation State
    alt Dry-Run Mode (--dry-run)
        Gate-->>CLI: Preview Mode Permitted (Zero Filesystem Side Effects)
        CLI->>Scanner: Scan target directory (mtime, size, new files)
        Scanner-->>CLI: Discovered candidate files
        CLI->>Cat: Match templates & preview stepped actions
        Cat-->>CLI: Action execution preview plan
        CLI->>FS: Write dry_run_confirmation to state_dir
        CLI-->>Operator: Display planned actions (Scan folder 100% untouched)
    else Live Run (Unconfirmed / Fingerprint Drift)
        Gate-->>CLI: Gate Re-armed / Confirmation Missing
        CLI-->>Operator: Error: DryRunRequired (Fail-Closed Safety)
    else Live Run (Confirmed Gate)
        Gate-->>CLI: Gate Cleared (Confirmation Valid)
        CLI->>Scanner: Scan target directory & read processing-csa.json
        Scanner-->>CLI: Unprocessed / modified files
        loop For each matching file
            CLI->>Cat: Categorize by extension, filename pattern, content
            Cat-->>Actions: Resolved category & ordered action pipeline
            loop For each stepped action
                Actions->>FS: Apply safe mutation (Copy / Move / Safe Trash)
                FS-->>Actions: Mutation success & checksum/metadata
            end
            Actions->>Mem: Record file status, actions applied, and fingerprint
        end
        Mem->>FS: Atomic write processing-csa.json to scan folder
        CLI-->>Operator: Execution Complete (100% Deterministic & Safe)
    end
```

---

<a id="sec-06"></a><a id="governance--runtime-invariants"></a><a id="governance--laufzeit-invarianten"></a>
## Governance & Runtime Invariants

| Invariant ID | Name / Protection | Enforcement Level & Mechanism | Architectural Guarantee & Failure Mode |
|:---|:---|:---|:---|
| `INV-LOCAL-01` | **100% Local-First & Zero-Egress** | Architectural / Zero Network Sockets | The core engine imports zero networking libraries and performs no HTTP/TCP/UDP operations. File scans, deduplication, and movements never leave the local device. |
| `INV-SEC-02` | **Unprivileged User-Mode (RunAsInvoker)** | Operating System / Process Security | Runs entirely under standard user credentials without requesting Administrator or root elevation, guaranteeing least privilege. |
| `INV-GATE-03` | **Mandatory Dry-Run-First Safety Gate** | Cryptographic State Verification (`fcsa.confirmations`) | Refuses live execution (`fcsa run`) on any scan path unless a prior dry-run preview is recorded for that exact path and settings hash. |
| `INV-FPT-04` | **Cryptographic Settings Fingerprint** | SHA-256 Digest (`fcsa.fingerprint`) | Serializes `config.json`, `categories-definitions.json`, and `action-rules.json`. Any drift immediately invalidates prior confirmations and re-arms the dry-run requirement. |
| `INV-DEL-05` | **Fail-Closed Double-Gated Delete** | Boolean Conjunction Guard (`fcsa.trash`) | Defaults to non-destructive relocation into `trash_dir`. Hard permanent unlinking requires explicit authorization in *both* `action-rules.json` and `config.json`. |
| `INV-PTH-06` | **Strict Path Allowlist & Sensitive Guard** | Path Traversal & Lexical Scanner (`fcsa.config`) | Scans only explicitly configured `scan_paths`. Rejects paths containing `.PRIVAT`, `CREDENTIALS`, or recursive intersections with `state_dir`/`trash_dir`. |
| `INV-MEM-07` | **Per-Folder Processing Memory Ledger** | JSON Ledger (`processing-csa.json`) | Maintains idempotency by recording categorized files, applied action IDs, and mtimes directly inside each target directory, preventing re-execution loops. |
| `INV-STP-08` | **Configurable Stepping Semantics** | Pipeline Dispatcher (`fcsa.actions`) | Supports deterministic ordered sequential stepping (`default_stepping: true`, preserving duplicate action invocations) or set reduction (`false`). |
| `INV-LLM-09` | **Bilingual Parity & LLM-Ready Context** | Documentation Architecture (`llms.txt`) | Full structural and semantic parity between English (`README.md`) and German (`README_de.md`), paired with structured `llms.txt`. |
| `INV-SLA-10` | **48-Hour Response & 5-Day Triage SLA** | Security Policy (`SECURITY.md`) | GitHub advisory form plus a detail-free fallback issue (no mailbox), with best-effort targets of 48-hour response and 5-business-day triage. |

---

<a id="sec-07"></a><a id="why-this-exists-and-what-it-reuses-instead-of-rebuilding"></a><a id="warum-es-das-gibt-und-was-wiederverwendet-wird"></a>
## Why this exists (Reuse vs. Rebuild)

fcsa's job — "watch a folder, recognize what a file is, act on it under a
rule" — overlaps with several existing pieces in this ecosystem. Before
building, each was checked:

| Candidate | Verdict |
|---|---|
| `gardener` observe engine | Reuse pattern, not code: its mtime/offset incremental-scan idea is exactly what `fcsa.scanner` implements, but gardener indexes text into a search DB — it does not move/copy/delete files, so there is nothing to import. |
| `work-autonomous` guard | Reuse pattern: its "fingerprint = situation + settings" idea is the direct model for fcsa's settings fingerprint (`fcsa.fingerprint`). No shared code (different domain). |
| `filecommander` (`fc_detect_duplicates`, `fc_ocr`, `fc_checksum`) | Not adopted as a hard dependency: fcsa's core must stay standalone (usable without any MCP server present), so duplicate hashing is a small stdlib implementation (`fcsa.duplicates`) and OCR is a pluggable backend (`fcsa.ocr`) that an *agent* running fcsa can wire to `fc_ocr` via the `command` backend type. |
| `dokument-ingest` skill | Not a fit: it answers "how do I read this document's content", fcsa answers "what folder does this file belong in and what happens to it" — orthogonal concerns. Its backend selection could plug into `ocr_extract` the same way `fc_ocr` can. |
| `n8n-workflow-manager`, `KnowledgeDigest`, doc-handler-bundle members (`report-forge`, `worksheet-generator`, `anonymizer`, `llm-note`) | Not a fit: none of them declare a configuration-driven scan→categorize→act pipeline over arbitrary folders; they are generation/indexing/pseudonymization tools further downstream. |
| MailProcessor / UniversalDocsGrabber | Sibling desktop products (mail-specific triage), not a shared library fcsa could import; the *concept* (sort incoming files by rule) is the closest prior art but no code to reuse. |

Conclusion: no existing module does "generic, config-driven scan + categorize
+ stepped act with a processing memory and a settings fingerprint" — this is
genuinely new, built on proven patterns rather than from a blank slate.

---

<a id="sec-08"></a><a id="safety-model"></a><a id="sicherheitsmodell"></a>
## Safety Model

- **Dry-run is mandatory before the first live run**, per scan path. `fcsa run`
  (without `--dry-run`) refuses with a clear error until a dry run for that
  exact path has been recorded — `--force-first-run` is the explicit,
  deliberate override.
- **A settings change re-arms the gate.** The dry-run confirmation is tied to
  the settings fingerprint that was current when it happened. Change
  `config.json`, `categories-definitions.json` or `action-rules.json` and the
  next live run needs a fresh dry run again, even if a previous path was
  already confirmed.
- **Delete is fail-closed.** `delete` always moves the file into the module's
  `trash_dir` unless *both* `action-rules.json` (`delete.hard_delete: true`)
  *and* `config.json` (`allow_hard_delete: true`) agree — a single wrong flag
  in one file can never cause a permanent delete.
- **No action outside configured territory.** `scan_paths` is an explicit
  allowlist; scanning any other path raises `PathNotAllowedError`. Any config
  path containing a `.PRIVAT` or `CREDENTIALS` segment is rejected at load
  time, defensively, on top of "just don't put those in the example".
- **Nothing is auto-activated on real folders.** `fcsa init` only ever writes
  `scan_paths` pointing at a fresh `inbox/` folder inside the config
  directory itself. Pointing fcsa at a real folder is always a deliberate,
  manual edit to `config.json`.
- **Dry run leaves the scanned folder byte-for-byte untouched.** No file is
  moved/copied/deleted, no OCR backend is invoked (not even to preview
  output), and `processing-csa.json` — the per-folder processing memory — is
  only ever written during a live run, never during a dry run. The one thing
  a dry run does write is its own confirmation record, and that record is
  kept in `config.json`'s `state_dir` (fcsa's own directory) — never inside
  a scanned folder.

---

<a id="sec-09"></a><a id="the-three-config-files--the-processing-memory"></a><a id="die-drei-konfigurationsdateien--das-verarbeitungsgedaechtnis"></a>
## The Three Config Files & Processing Memory

```
<config-dir>/
  config.json                    # scan_paths, format include/exclude, duplication rules, safety gates
  categories-definitions.json    # detection templates, checks/gates, default_target, default_actions + stepping
  action-rules.json              # per-category action parameters (targets, duplicate mode, delete mode, OCR backend, placement order)

<scan-path>/
  processing-csa.json            # written INTO each scanned folder: which files are known, their category,
                                 # the actions already applied, and the settings fingerprint in force
```

### Configuration Triad & Ledger Specification

| Component | Path / Location | Scope & Purpose | Fingerprint Guard |
|:---|:---|:---|:---|
| **Environment & Safety** | `<config-dir>/config.json` | Explicit `scan_paths`, extension allowlists/denylists, deduplication modes (`skip`, `overwrite`, `rename`, `quarantine`), fail-closed hard delete master switch (`allow_hard_delete`). | Included in SHA-256 digest |
| **Category Templates** | `<config-dir>/categories-definitions.json` | File matching templates (`extensions`, `filename_patterns`, `content_patterns`), fallback handling, `default_actions` pipeline, and `default_stepping` mode. | Included in SHA-256 digest |
| **Action Parameters** | `<config-dir>/action-rules.json` | Action-specific parameters per category (target folder routes, OCR backend commands, filename tagging, double-gated `delete.hard_delete`). | Included in SHA-256 digest |
| **Folder Processing Memory** | `<scan-path>/processing-csa.json` | Per-folder runtime ledger: discovered file sizes, mtimes, resolved category, applied action IDs, and currently active settings fingerprint. | Folder-local idempotency ledger |

---

<a id="sec-10"></a><a id="stepping-semantics-exact-as-specified"></a><a id="stepping-semantik-exakt-wie-spezifiziert"></a>
## Stepping Semantics (Ordered vs. Set Mode)

`categories-definitions.json` → `default_actions` is an ordered list of
action ids; `default_stepping` decides how it is read:

- `true` — actions run **left to right, exactly as listed**. An action id
  listed twice is dispatched **twice**.
- `false` — order does not matter; the list is treated as a set (duplicates
  collapse to one dispatch, first occurrence order kept only for
  reproducible logs).

Known action ids: `duplicate_check`, `move`, `copy`, `delete`, `ocr_extract`,
`place_information`.

### Stepping Dispatcher Architecture

```mermaid
flowchart TD
    subgraph Declaration ["Action Pipeline Declaration"]
        DEC["default_actions: [duplicate_check, ocr_extract, place_information, duplicate_check, move]"]
    end

    subgraph Evaluation ["Stepping Dispatcher Evaluation"]
        DEC --> SW{"default_stepping Mode"}
    end

    subgraph OrderedBranch ["Ordered Sequence Mode (default_stepping: true)"]
        SW -->|"true (Sequential)"| S1["1. duplicate_check (Initial Hash & Check)"]
        S1 --> S2["2. ocr_extract (Text Extraction)"]
        S2 --> S3["3. place_information (Write Sidecar / Tag)"]
        S3 --> S4["4. duplicate_check (Re-verify Target Collision)"]
        S4 --> S5["5. move (Relocate Asset to Final Destination)"]
    end

    subgraph SetBranch ["Deduplicated Set Mode (default_stepping: false)"]
        SW -->|"false (Set Mode)"| U1["duplicate_check (Dispatched Exactly Once)"]
        U1 --> U2["ocr_extract (Dispatched Exactly Once)"]
        U2 --> U3["place_information (Dispatched Exactly Once)"]
        U3 --> U4["move (Dispatched Exactly Once)"]
    end
```

### Stepping Mode Execution Matrix

| Semantic Dimension | Ordered Sequence Mode (`default_stepping: true`) | Deduplicated Set Mode (`default_stepping: false`) |
|:---|:---|:---|
| **Execution Order** | Strict left-to-right sequential dispatch | First-occurrence order preserved for reproducible logging |
| **Duplicate Action IDs** | Dispatched multiple times (intentional multi-pass) | Automatically collapsed to a single dispatch |
| **Typical Use Case** | Two-phase validation (pre-check before OCR, re-check before move) | Simple batch actions where duplicate rules are redundant |
| **Caught OCR Errors** | File is marked as errored; subsequent configured actions may still run | File is marked as errored; subsequent configured actions may still run |

---

<a id="sec-11"></a><a id="quickstart"></a><a id="schnellstart"></a>
## Quickstart

```powershell
pip install -e .
fcsa init C:\path\to\config-dir
# edit C:\path\to\config-dir\config.json -> point scan_paths at real folders when ready
fcsa run --config-dir C:\path\to\config-dir --dry-run
fcsa run --config-dir C:\path\to\config-dir
fcsa status --config-dir C:\path\to\config-dir
```

### 4-Step Operational Lifecycle

| Step | Command | Operation & Safety Invariant | Expected Outcome |
|:---:|:---|:---|:---|
| **1** | `fcsa init <config-dir>` | Bootstraps declarative configs with default safety limits; creates sandboxed local `inbox/`. | Zero mutation outside `<config-dir>`. |
| **2** | `fcsa run --config-dir <config-dir> --dry-run` | Scans directory, evaluates templates, simulates action steps without touching files. | Writes cryptographic confirmation to `state_dir`. |
| **3** | `fcsa run --config-dir <config-dir>` | Clears dry-run gate; executes stepped actions; writes `processing-csa.json`. | Deterministic local-first file triage complete. |
| **4** | `fcsa status --config-dir <config-dir>` | Shows the current fingerprint, known-file counts, dry-run confirmation, and stale-memory flags. | Summary printed to stdout; per-file action IDs are stored in `processing-csa.json`. |

### Install with your LLM

Let an AI coding assistant set up and test `fcsa` from the machine-readable manifest [`llms.txt`](llms.txt) (or [`llm.txt`](llm.txt)):

```bash
pip install -e ".[dev]"
python -m fcsa.cli --help
```

---

<a id="sec-12"></a><a id="json-run-reports"></a><a id="json-laufberichte"></a>
## JSON Run Reports

Automation callers can request one stable JSON document on stdout:

```powershell
fcsa run --config-dir C:\path\to\config-dir --dry-run --json
```

The contract is versioned as `fcsa.run-report.v1` and is formally described
in [`fcsa/run_report.schema.json`](fcsa/run_report.schema.json). The top-level
document contains the selected `mode`, unchanged `dry_run` and
`force_first_run` flags, a `results` entry per scan path, and a numeric
`summary`. Each processed file exposes its category, `plan` steps, ordered
`call_log`, and `applied_actions`; a path or file error is represented in
`error`/`errors` rather than mixed into human-readable output.

`--json` changes only the presentation channel. Text mode, exit codes, the
mandatory dry-run confirmation, the `--force-first-run` override, the
fail-closed delete gate, and the configured path allowlist retain their
existing behavior. Configuration errors return exit code 2, while processing
errors return exit code 1; successful reports return exit code 0. No live
user-folder execution is implied by this interface.

---

<a id="sec-13"></a><a id="tests"></a><a id="tests--qualitaetssicherung"></a>
## Tests & Quality Assurance

```powershell
python -m pytest -q
python -m ruff check .
```

129 tests cover incremental scanning (new/unchanged/changed/locked files),
categorization (extension/filename/content templates, checks, fallback),
stepping semantics (including double-dispatch of a duplicated action id),
the settings fingerprint (drift detection, dry-run gate re-arming),
duplicate resolution (skip/overwrite/rename/quarantine), the dry-run
safety gate, fail-closed delete (trash vs. the double-gated hard delete),
OCR extraction + information placement (sidecar file / processing
memory / filename tag), and automated repository metadata/contract validation.

---

<a id="sec-14"></a><a id="sibling-ecosystem--partner-modules"></a><a id="geschwister-oekosystem--partner-module"></a>
## Sibling Ecosystem & Partner Modules

`file-collect-sort-action` is part of the `open201miles` ecosystem under the `open-bricks` open-source umbrella. It integrates cleanly with sibling modules and tools across the architecture:

| Component / Layer | Module / Tool | Role in Ecosystem |
|---|---|---|
| **Core & Authority** | `201miles-core` | Core contracts, capability descriptors, and foundational protocols |
| **Orchestration & State** | `clutch`, `coma` | Multi-agent state preservation, execution snapshots, context compaction |
| **Knowledge & Observe** | `gardener` | Incremental file indexing, memory consolidation, and SQLite text search |
| **Automation & Scheduling** | `scheduler` | Local-first cron, interval, and authority-leased background job execution |
| **Control & Governance** | `controlcenter-mcp` | Ecosystem capability routing, stack inspection, and tool mediation |
| **Filesystem & Operations** | `filecommander-mcp` | Safe filesystem manipulation, checksumming, and desktop file triage |
| **Code Intelligence** | `codecommander-mcp` | Structural code manipulation, import diagnostics, and AST analysis |
| **System Event Capture** | `clatcher-mcp` | Real-time desktop and shell event capture, clipboard and log triage |
| **Workflow Automation** | `n8n-manager-mcp` | Workflow lifecycle automation, safety governance, and API integration |
| **Agent Bootstrap** | `safe-start-for-codex` | Deterministic local runtime initialization, permission gating, lock checks |
| **Desktop Workspaces** | `DevCenter`, `CodeBox` | Interactive developer workspaces, pipeline monitoring, and UI surfaces |
| **Umbrella Ecosystem** | `open-bricks` | Open-source standard libraries, toolkits, and desktop applications |

---

<a id="sec-15"></a><a id="status"></a><a id="status--einsatzbereitschaft"></a>
## Status & Readiness

Development, first build pass (Durchgang 1). The core pipeline, CLI, and
safety gates are implemented and tested against synthetic temp-directory
fixtures only — **no real user folder has been scanned or activated**.
Turning this on for actual folders is a deliberate next step for the user once configurations and dry-run previews are verified.

---

<a id="sec-16"></a><a id="third-party-licenses--transparency"></a><a id="drittanbieter-lizenzen--transparenz"></a>
## Third-Party Licenses & Transparency

`file-collect-sort-action` maintains an audited inventory of all standard library, optional tooling, and development components in [`THIRD_PARTY_LICENSES.md`](THIRD_PARTY_LICENSES.md) and [`THIRD_PARTY_LICENSES.txt`](THIRD_PARTY_LICENSES.txt). Formal copyright and attribution notices are maintained in [`NOTICE`](NOTICE), and contribution/governance guidelines are documented in [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).

---

<a id="sec-17"></a><a id="security-policy--vulnerability-reporting"></a><a id="sicherheitsrichtlinie--schwachstellenmeldung"></a>
## Security Policy & Vulnerability Reporting

`file-collect-sort-action` maintains a comprehensive bilingual security policy in [`SECURITY.md`](SECURITY.md). It establishes strict 48-hour response SLAs, private vulnerability disclosure channels via GitHub Security Advisories, and verified zero-network-egress invariants.

---

<a id="sec-18"></a><a id="statutory-notice--license"></a><a id="gesetzlicher-hinweis--lizenz"></a><a id="license"></a><a id="lizenz"></a>
## Statutory Notice (§ 521 BGB) & License

### Statutory Liability Disclaimer (§ 521 BGB)

This software is provided free of charge ("as-is") in the spirit of open-source collaboration. Under German statutory law governing gratuitous software provision (§ 521 BGB - *Gefälligkeitsrecht*), the author and contributors are liable only for intent (*Vorsatz*) and gross negligence (*grobe Fahrlässigkeit*). In no event shall the author or copyright holders be held liable for indirect, incidental, or consequential damages resulting from the use or inability to use this software, including but not limited to loss of data, file corruption, or system interruptions.

### Security Response SLA

In alignment with our open-source commitment to safe local-first automation, we aim to acknowledge vulnerability reports (GitHub advisory form, or the detail-free fallback issue if private reporting is off) within **48 hours** and to triage them within **5 business days**, as best-effort targets (see [`SECURITY.md`](SECURITY.md)).

### Open-Source License

This project is licensed under the terms of the [MIT License](LICENSE). Full third-party license terms and Level 1 SBOM invariants are cataloged in [`THIRD_PARTY_LICENSES.md`](THIRD_PARTY_LICENSES.md) and [`THIRD_PARTY_LICENSES.txt`](THIRD_PARTY_LICENSES.txt). Formal copyright notices and ecosystem attributions are maintained in [`NOTICE`](NOTICE).
