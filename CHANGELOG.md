# Changelog

All notable changes to this project are documented here.

## [Unreleased]

### Security contact fallback - 2026-12-14
- `SECURITY.md`, `CODE_OF_CONDUCT.md`, `README.md` and `README_de.md` no longer name `security@open-bricks.org`, which does not accept mail. Reports go through the GitHub advisory form; if private reporting is not enabled, through a detail-free "Security contact request" issue (for conduct: "Conduct contact request"). There is no monitored mailbox. The 48-hour / 5-business-day times are best-effort targets, not a contractual guarantee. `tests/test_metadata.py` checks the links and the absence of the dead addresses (no new test function, so the documented test count is unchanged).

### Repository Hygiene, CI-Matrix Hardening, PEP 621 Optional Deps & Privacy Gate (Pfad A) - 2026-11-14
- **Policy & Privacy Gate Alignment**: Untracked internal `internal marketing log` and `internal task list` from version control while keeping `.gitignore` defenses active (`*internal marketing log`, `internal task list`, `.claude/`, `.codex/`, `.gemini/`, `.agent/`, `LOCK-CACHE.*`, `*.prof`); scrubbed host-scoped device literals from `CHANGELOG.md` and `tests/test_metadata.py` so `repo_privacy_gate` passes cleanly.
- **Community & LLM Governance Files**: Added bilingual `CODE_OF_CONDUCT.md` (Contributor Covenant v2.1), `CONTRIBUTING.md`, `llm.txt` redirect to `llms.txt`, and structured `.github/ISSUE_TEMPLATE/` (`bug_report.md`, `feature_request.md`).
- **PEP 621 & CI-Matrix Hardening**: Added `[project.optional-dependencies].dev`, `xfail_strict = true`, and `Contributing`/`Code of Conduct` URLs in `pyproject.toml` (keeping version `0.1.4` and PEP 639 `license = "MIT"` intact); hardened `.github/workflows/ci.yml` with `workflow_dispatch`, `git diff --check`, `pip check`, `pip install --no-build-isolation --dry-run .`, and `fcsa --help` CLI smoke test, plus bot exclusion on `.github/workflows/auto-assign.yml`.
- **Documentation & Contract Tests**: Aligned `README.md`/`README_de.md` VIEW 1/SICHT 1 CLI subcommands with `fcsa/cli.py` (`init, run, status`), added bilingual `Install with your LLM` / `Mit deinem LLM installieren` subsections, corrected `THIRD_PARTY_LICENSES.md` (`applied action IDs`), and updated `tests/test_metadata.py` to 129 contract assertions.

### Repository Discoverability, Stepping Visual Dispatcher & Configuration Architecture (Pfad B) - 2026-11-01

- **Strikte Version-Freeze-Disziplin (T-20260920-167562623):** Version `0.1.4` strikt beibehalten (Release-Vorgang bleibt separater Autorisierung vorbehalten).
- **Stepping-Semantik Visualisierung & Dispatcher-Ablaufdiagramm (Section 10):**
  - Section 10 in `README.md` und `README_de.md` um ein präzises Mermaid-Flussdiagramm (`flowchart TD`) für die Aktions-Dispatch-Pipeline erweitert (`default_stepping: true` geordnete Sequenz inklusive beabsichtigter Mehrfachausführung vs. `default_stepping: false` Mengen-Modus mit Deduplizierung).
  - Vergleichende Ausführungs-Matrix ergänzt, die Dispatch-Verhalten, Duplikatbehandlung und typische Einsatzszenarien beider Modi dokumentiert.
- **Konfigurations-Triade & Datenfluss-Architektur (Section 09):**
  - Section 09 in `README.md` und `README_de.md` um eine detaillierte Spezifikationsübersicht der Konfigurations-Triade (`config.json`, `categories-definitions.json`, `action-rules.json`) und des folder-lokalen Verarbeitungsgedächtnisses (`processing-csa.json`) ergänzt.
- **Schnellstart-Workflow & Terminal-Leitfaden (Section 11):**
  - Section 11 um einen 4-stufigen visuellen Workflow-Ablauf (Init -> Preview/Dry-Run -> Confirmed Live Run -> Status/Audit) mit Sicherheits-Garantien und Fehlertoleranz erweitert.
- **Bilinguale Dokumentations-Parität & RAG-Kontext:**
  - 100%ige Parität zwischen `README.md` und `README_de.md` unter Wahrung der 19 H2-Sektionen, 18 Schnellnavigations-Anker und Invarianten `INV-LOCAL-01` bis `INV-SLA-10`.
  - `llms.txt` auf Stand 2026-11-01 synchronisiert.

### CI-Matrix-Härtung, Safe Temporary Confirmation Storage & Vertragstest-Erweiterung (Pfad A) - 2026-10-30

- **Strikte Version-Freeze-Disziplin (T-20260920-167562623):** Version `0.1.4` strikt beibehalten (Release-Vorgang bleibt separater Autorisierung vorbehalten).
- **CI-Matrix-Härtung & Unyanked Build-Pin (`.github/workflows/ci.yml`):**
  - Zurückgezogenen CI-Pin `build==1.5.1` (auf PyPI wegen potenzieller Breaking Changes als yanked markiert) durch unyankten, offiziellen Standard `build==1.6.1` ersetzt.
  - Dedizierten CI-Schritt `Verify wheel packaging integrity` verankert, der prüft, dass das gebaute Wheel-Paket strikt frei von `.pyc`- und `__pycache__`-Alt-Artefakten ist.
- **Sichere temporäre Bestätigungsspeicherung (`fcsa/confirmations.py`):**
  - `ConfirmationStore.save` gehärtet: Schreibt Konfirmationen über `tempfile.NamedTemporaryFile` mit atomarem `replace` und `try...finally: unlink(missing_ok=True)`, wodurch vorhersehbare temporäre Namens-Kollisionen und Symlink-Angriffe ausgeschlossen werden (vollständige architektonische Parität zu `ProcessingMemory.save`).
- **Aktualisierung & Re-Audit Level 1 SBOM (`THIRD_PARTY_LICENSES.md`, `THIRD_PARTY_LICENSES.txt`):**
  - Stand 2026-10-30 re-auditiert; alle 10 Invarianten `INV-LOCAL-01` bis `INV-SLA-10` und `RunAsInvoker` Non-Elevation-Garantie unverändert bestätigt.
- **Shields.io Badges & RAG-Kontext:**
  - Badges synchronisiert auf `tests-125 passed | 100% green`, `verified-2026-10-30` und `last-checked-2026-10-30`.
  - `llms.txt` auf 125 Tests Baseline und Stand 2026-10-30 aktualisiert.
  - Lokales `internal marketing log` um Pfad A Revisionsbericht Stand 2026-10-30 erweitert.
- **Vertragstest-Erweiterung (`tests/test_metadata.py`):**
  - 5 neue automatisierte Vertragstests (`test_confirmations_store_safe_temporary_file_creation`, `test_wheel_packaging_clean_staging_and_zero_pycache_artifacts`, `test_ci_build_pin_unyanked_version_and_wheel_verification`, `test_marketing_log_pfad_a_2026_10_30_entry`, `test_changelog_recent_pfad_a_2026_10_30_entry`).
  - Gesamtsuite auf 125 Tests ausgebaut (100% grün).

### CI maintenance - 2026-10-07

- Quote the Setuptools requirement in the CI install command so POSIX shells
  pass the version constraint to pip instead of redirecting output to `=77.0`.
- Replace the vulnerable Wheel 0.45.1 CI pin with 0.48.0; the project version
  remains 0.1.4. The runtime still has no external dependencies.

### Security - 2026-10-03

- Processing memory now uses an exclusively created temporary file before
  atomic replacement. A preplanted `processing-csa.json.tmp` link can no
  longer overwrite an unrelated file during a live run.
- Four regression tests protect outside files, successful live processing,
  and cleanup after serialization or replacement failures. Version stays 0.1.4.

### Discoverability, Visual Architecture Topology, ASCII 4-View Parity, Level 1 SBOM & Design Parity (Pfad B) - 2026-10-01

- **Strikte Version-Freeze-Disziplin (T-20260920-167562623):** Version `0.1.4` strikt beibehalten (Release-Vorgang bleibt separater Autorisierung vorbehalten).
- **Visuelle Architektur & Vier-Sichten-Topologie (VIEW 1..VIEW 4 / SICHT 1..SICHT 4):**
  - Section 04 in `README.md` und `README_de.md` um eine strukturierte bilinguale ASCII-Systemtopologie ergänzt (CLI & Automation, Sovereign Triage Engine, Persistence & Audit Ledgers, Local-First Governance).
- **Bilinguale 18-Punkte-Schnellnavigation & Reziproke Dual-Anker:**
  - 100%ige Parität zwischen `README.md` und `README_de.md` mit reziproken dualen HTML-Ankern (`<a id="sec-01"></a>` bis `<a id="sec-18"></a>`).
- **Level 1 SBOM Re-Audit & Plain-Text Begleitdatei:**
  - `THIRD_PARTY_LICENSES.md` und `THIRD_PARTY_LICENSES.txt` Stand 2026-10-01 re-auditiert mit Laufzeit-Invarianten `INV-LOCAL-01` bis `INV-SLA-10`, `RunAsInvoker` Non-Elevation-Zertifizierung und Zero-Copyleft Isolation (100% Python Standardbibliothek).
- **Live GitHub Topics Saturation & Discoverability:**
  - 20/20 GitHub Topics remote readback-verifiziert; kanonische Homepage `https://github.com/open201miles/file-collect-sort-action#readme`.
- **Shields.io Badges & Kontext-Synchronisation:**
  - Badges synchronisiert auf `tests-116 passed | 100% green`, `verified-2026-10-01` und `last-checked-2026-10-01`.
  - `llms.txt` auf 116 Tests Baseline und Stand 2026-10-01 aktualisiert.
  - Lokales `internal marketing log` um Pfad B Revision Stand 2026-10-01 erweitert.
- **Vertragstest-Erweiterung (`tests/test_metadata.py`):**
  - Testsuite um 6 Contract-Tests erweitert (Four-View ASCII Topology Parity, Level 1 SBOM Re-Audit Recency 2026-10-01 in MD und TXT, Discoverability-Log Pfad B Recency, CHANGELOG Pfad B Recency, Version-Freeze-Disziplin); Gesamtumfang 116 Tests (100% grün).

### Repository Hygiene, CI Lifecycle Workflows, Multi-Host Lock Defense, Level 1 SBOM Text Companion & Contract Tests (Pfad A) - 2026-09-29

- **Strikte Version-Freeze-Disziplin (T-20260920-167562623):** Version `0.1.4` strikt beibehalten (Release-Vorgang bleibt separater Autorisierung vorbehalten).
- **CI Lifecycle Workflows & Least-Privilege Hardening:**
  - Bereitstellung von `.github/workflows/auto-assign.yml`: PR-Auto-Assignment an Repo-Owner mittels `actions/github-script@v7`, `timeout-minutes: 5`, Concurrency-Gruppe `auto-assign-${{ github.ref }}` (`cancel-in-progress: true`), least-privilege `pull-requests: write` Permissions.
  - Bereitstellung von `.github/workflows/label-sync.yml`: Automatischer Label-Sync via `EndBug/label-sync@v2`, `timeout-minutes: 5`, Concurrency-Gruppe `label-sync-${{ github.ref }}` (`cancel-in-progress: true`), least-privilege `issues: write` Permissions.
  - Bereitstellung von `.github/labels.yml`: 11 kanonische Standard-Labels gemäß GOVERNANCE.md §4.2 (`bug`, `enhancement`, `good first issue`, `help wanted`, `documentation`, `duplicate`, `wontfix`, `priority: high`, `priority: low`, `needs-triage`, `stale`).
- **Multi-Host Cloud-Sync-, Lock- und Cache-Schutz (`.gitignore`):**
  - Multi-Host-Tokens und Wildcards gehärtet (Sync-Konflikttokens und Workstation-/Host-Präfixmuster).
  - Multi-Agent Lock-Schutz um `LOCK.dev.*`, `LOCK.antigravity.*`, `LOCK.bugsearch.*` erweitert.
  - Pytest Temp-Ordner und Caches geschützt (`.pytest_temp/`, `.pytest_tmp*/`).
  - OS- und Desktop-Artefakte ausgeschlossen (`Desktop.ini`, `ehthumbs.db`, `*.swo`).
- **PEP 621 Standardisierung & Packaging-Härtung (`pyproject.toml`):**
  - Deklaration `license-files` um `THIRD_PARTY_LICENSES.txt` erweitert.
  - `[project.urls]` um `Third-Party Licenses (Text)` URL ergänzt.
  - `[tool.pytest.ini_options]` um `addopts = "-ra -v --basetemp=.pytest_temp"` und erweiterte `norecursedirs` gehärtet.
- **NOTICE Attribution & Level 1 SBOM Formalisierung:**
  - `NOTICE` im Repo-Root mit Urheber Lukas Geiger, open201miles Multi-Agent-Infrastruktur, open-bricks Umbrella und Referenzen auf `THIRD_PARTY_LICENSES.md` & `THIRD_PARTY_LICENSES.txt` formalisiert.
  - `THIRD_PARTY_LICENSES.txt`: Standalone Plain-Text Level 1 SBOM Begleitdatei erstellt (INV-LOCAL-01 bis INV-SLA-10, `RunAsInvoker` Non-Elevation, Zero-Copyleft Isolation, PSF-2.0, MIT und Apache-2.0 Volltexte).
  - `THIRD_PARTY_LICENSES.md`: Re-Audit auf Stand `2026-09-29` aktualisiert.
- **Dokumentations- & Kontext-Parität:**
  - `README.md` & `README_de.md`: Referenzen auf `THIRD_PARTY_LICENSES.txt` in Section 16 & Section 18 eingepflegt.
  - `llms.txt`: Last-checked Timestamp auf `2026-09-29`, neue CI Workflows und `THIRD_PARTY_LICENSES.txt` referenziert.
  - `internal marketing log`: Neuer Revisionsabschnitt für Pfad A Stand `2026-09-29` hinzugefügt.
- **Vertragstest-Erweiterung (`tests/test_metadata.py`):**
  - 8 neue Contract-Tests für CI Lifecycle Workflows, Standard-Labels, Gitignore Multi-Host/Cache Defense, Pytest basetemp/norecursedirs, Third-Party Text License URL & SBOM, Re-Audit Recency 2026-09-29 und Changelog/Discoverability-Parität implementiert.

### Added
- **18-Point Bilingual Navigation Parity & Dual Reciprocal Anchors**: Structured `README.md` and `README_de.md` into 18 symmetrical sections, each equipped with reciprocal dual HTML anchors (`<a id="sec-XX"></a><a id="..."></a>`) for seamless cross-language deep linking.
- **Section 18 Statutory Notice & Liability Disclaimer (§ 521 BGB)**: Embedded formal German statutory liability disclaimer for gratuitous open-source provision (§ 521 BGB Gefälligkeitsrecht) and 48-hour security response SLA in both English and German documentation.
- **Level 1 SBOM Invariant Cross-Reference Matrix**: Expanded `THIRD_PARTY_LICENSES.md` with Section 4 mapping invariants `INV-LOCAL-01` through `INV-SLA-10` to standard library implementations, OS process boundaries, and compliance assurances, along with `RunAsInvoker` non-elevation and zero-copyleft certification.
- **Live GitHub Discoverability & 20/20 Topic Saturation**: Populated 20 canonical repository topics on GitHub and registered canonical homepage URL; synchronized `keywords` array in `pyproject.toml`.
- **CI Lifecycle & Contributor Workflows**: Deployed `.github/workflows/stale.yml` (daily cron `30 1 * * *`, `actions/stale@v9`, `timeout-minutes: 10`, concurrency cancel-in-progress, least-privilege `issues: write`, `pull-requests: write`) and `.github/workflows/welcome.yml` (`actions/first-interaction@v3`, `timeout-minutes: 5`, concurrency, least-privilege permissions).
- **Open-Source NOTICE Attribution**: Added canonical root `NOTICE` attribution file designating Lukas Geiger, the `open201miles` family, and the `open-bricks` open-source umbrella ecosystem.
- **PEP 621 Standard URL & License Packaging**: Embedded `NOTICE` in `license-files` and added `Notice` URL in `[project.urls]` in `pyproject.toml`.
- **Automated Contract Test Suite Expansion**: Added contract tests in `tests/test_metadata.py` verifying root `NOTICE` attribution, `stale.yml` and `welcome.yml` workflow policies, timeouts, least-privilege permissions, and multi-host gitignore defenses.
- **Machine-readable run reports:** Added `fcsa run --json` with the stable
  `fcsa.run-report.v1` schema for per-path plans, applied actions, errors, and
  aggregate counts. Human-readable output and all safety gates remain unchanged.

### Changed
- **Shields.io Badge Synchronisation**: Synchronized verification date badges (`verified-2026--09--23`, `last--checked-2026--09--23`), Attribution badge (`attribution-NOTICE-blue.svg`), License Audit badge (`license audit-0% copyleft | permissive`), and Marketing Log badge (`marketing log-documented`).
- **Gitignore Multi-Host Cloud-Sync & Lock-System Hardening**: Hardened `.gitignore` against multi-host conflict files (`*conflicted copy*`, `* (Kopie)*`, `* (Copy)*`, host-specific sync conflict wildcards, `*Mac Studio*`, `*MacBook*`), canonical lock patterns (`LOCK.user.*`, `LOCK.until.*`, `LOCK.condition.*`, `uv.lock`, `!package-lock.json`, `.automation-lock`), and test/build caches (`.hypothesis/`).
- **Pytest Configuration Hardening**: Configured `minversion = "7.0"` and `norecursedirs = [".git", ".pytest_cache", "__pycache__", "build", "dist", ".venv"]` in `pyproject.toml`.
- **Third-Party License Audit (2026-09-23)**: Re-audited runtime invariants, standard library dependency isolation, and zero-egress compliance in `THIRD_PARTY_LICENSES.md`.

## [0.1.4] - 2026-09-13

### Added
- **Target Personas & Discoverability Architecture**: Embedded dedicated bilingual sections (`## Target Personas & Discoverability` and `## Zielgruppen & Auffindbarkeit`) in `README.md` and `README_de.md`, outlining 4 distinct user profiles (Autonomous AI Agent Engineers, Local-First Privacy Advocates, System Administrators & Power Users, Compliance & Governance Officers) alongside high-intent search keywords and SEO tags.
- **5-Way Comparative Matrix vs. Alternatives**: Added comprehensive bilingual comparative analysis tables across 10 technical criteria contrasting `fcsa` against Ad-hoc Python/Shell scripts, Hazel (macOS), DropIt/FileJuggler (Windows), and Cloud Automation platforms (Zapier/Make).
- **Quick Navigation Expansion to 17 Anchors**: Extended structured navigation index in both English and German READMEs with full reciprocal anchor parity (`#target-personas--discoverability`, `#zielgruppen--auffindbarkeit`, `#comparative-matrix-vs-alternatives`, `#vergleichsmatrix-gegenueber-alternativen`).
- **Automated Contract Test Suite Expansion**: Added 4 new contract tests (`test_target_personas_sections_and_parity`, `test_comparative_matrix_sections_and_parity`, `test_marketing_log_audit_v014_entry`, `test_quick_navigation_17_anchors_parity`) in `tests/test_metadata.py`, expanding test coverage to 88 automated tests (100% green).

### Changed
- **Version Alignment (0.1.4)**: Synchronized release version `0.1.4` across `pyproject.toml`, `fcsa/__init__.py`, `module manifest`, `README.md`, `README_de.md`, and `llms.txt`.
- **Badges & Context Verification**: Added verified badge (`verified-2026--09--13-blue.svg`), refreshed test count badge to `88 passed | 100% green`, and updated audit timestamps in `THIRD_PARTY_LICENSES.md`, `internal marketing log`, and `llms.txt`.
- **Pfad B Marketing & Discoverability**: Successfully completed single-repo marketing, discoverability, comparative positioning, and bilingual documentation run.

## [0.1.3] - 2026-09-12

### Added
- **CI Workflow Timeout Guardrail**: Added explicit `timeout-minutes: 15` runaway guardrail to GitHub Actions test matrix job (`.github/workflows/ci.yml`) and updated pytest execution to `-ra -v`.
- **PEP 621 Standard Ecosystem Metadata**: Added `"LLM Ready"` pointing directly to `llms.txt` and `"Bug Tracker"` pointing to issues in `[project.urls]` within `pyproject.toml`.
- **Gitignore Multi-Host Cloud-Sync & Canonical Lock Hardening**: Added pattern coverage for multi-host conflict files (`* (kopie)*`, `* (copy)*`, host-specific conflict wildcards), canonical lock artifacts (`LOCK.permissions.json`), coverage caches (`.coverage.*`, `.nyc_output/`), build caches (`.turbo/`, `.tox/`, `.mypy_cache/`).
- **Ruff Linter Configuration Expansion**: Added `C4` (comprehensions) and `RUF` (ruff-specific rules) to `[tool.ruff.lint.select]` in `pyproject.toml`.
- **Pytest Standard Execution Options**: Updated `addopts = "-ra -v"` in `[tool.pytest.ini_options]` in `pyproject.toml`.
- **Automated Contract Test Suite Expansion**: Added dedicated contract tests for CI timeout-minutes guardrail (`test_ci_workflow_timeout_guardrail`), PEP 621 LLM-Ready URL (`test_pep621_llm_ready_and_bug_tracker_urls`), and expanded gitignore pattern assertions in `tests/test_metadata.py` (bringing test suite to 84 tests, 100% green).

### Changed
- **Version Alignment (0.1.3)**: Synchronized version `0.1.3` across `pyproject.toml`, `fcsa/__init__.py`, `module manifest`, `README.md`, `README_de.md`, and `llms.txt`.
- **Documentation & Badge Synchronization**: Updated test count badges to `84 passed | 100% green`, version badges to `version-0.1.3-blue.svg`, and refreshed `llms.txt` timestamp (Last-checked: 2026-09-12).
- **Pfad A Technical Hygiene**: Successfully completed full repository hygiene, hardening, and contract audit.

## [0.1.2] - 2026-09-10

### Added
- **Third-Party Licenses & Transparency Notice (`THIRD_PARTY_LICENSES.md`)**: Complete audited inventory of standard library core (PSFL-2.0), optional external OCR command integration (Tesseract Apache-2.0, `fc_ocr` MIT), dev tooling (`pytest` MIT, `ruff` MIT/Apache-2.0, `setuptools` MIT), and formal zero-egress/RunAsInvoker unprivileged execution invariants.
- **Local Marketing & Strategy Log (`internal marketing log`)**: Documented 4 target personas (Autonomous AI Agent Engineers, Local-First Privacy Advocates, System Administrators & Power Users, Compliance & Safety Officers), high-intent bilingual search queries, competitive comparison matrix against unmanaged scripts, Hazel, DropIt/FileJuggler, and cloud automation services, and ecosystem distribution strategy.
- **Canonical Runtime Invariants (`INV-LOCAL-01` through `INV-SLA-10`)**: Standardized canonical invariant IDs in bilingual Governance & Runtime Invariants tables across `README.md`, `README_de.md`, and `llms.txt`.
- **Contract Test Suite Expansion**: Added 4 new contract tests (`test_third_party_licenses_inventory`, `test_marketing_log_and_personas`, `test_canonical_invariants_parity`, `test_project_urls_third_party_and_marketing`) in `tests/test_metadata.py` (bringing test suite to 82 tests, 100% green).
- **PEP 621 Standard URLs**: Added `"Third-Party Licenses"` and `"Marketing Log"` to `[project.urls]` in `pyproject.toml`, alongside expanded metadata keywords and `license-files`.

### Changed
- **Version Alignment (0.1.2)**: Synchronized version `0.1.2` across `pyproject.toml`, `fcsa/__init__.py`, `module manifest`, `README.md`, `README_de.md`, and `llms.txt`.
- **15-Point Quick Navigation Parity**: Enhanced quick navigation tables in both English and German documentation with verified `#third-party-licenses--transparency` and `#drittanbieter-lizenzen--transparenz` anchors.
- **Pfad B Marketing & Discoverability**: Successfully completed full repository discoverability, license audit, and marketing run.

## [0.1.1] - 2026-09-09

### Added
- **CI Bytecode Compilation Gate**: Added dedicated `python -m compileall -q fcsa tests` step and `cache: 'pip'` dependency caching to GitHub Actions workflow (`.github/workflows/ci.yml`).
- **Official Security SLAs & Umbrella Contact**: Added `security@open-bricks.org` and formal 5-business-day / 5-Werktage triage commitment to `SECURITY.md` alongside existing 48h response SLA.
- **Contract Test Suite Hardening**: Added 2 new contract tests (`test_pyproject_pytest_configuration`, `test_ci_bytecode_compilation_gate`) and expanded `.gitignore` and security contract assertions in `tests/test_metadata.py` (bringing test suite to 78 tests, 100% green).

### Changed
- **Pytest Configuration Standardisation**: Explicitly configured `addopts = "-v"` in `[tool.pytest.ini_options]` (`pyproject.toml`).
- **Gitignore Hardening**: Expanded `.gitignore` with multi-host conflict patterns (`*-conflict-*`, `*.sync-temp-*`), multi-agent locks (`LOCK.*`, `LOCK`), test coverage directories (`coverage/`), and packaging caches (`wheelhouse/`).
- **Context & Badge Alignment**: Synchronized test badges and counts across `README.md`, `README_de.md`, and `llms.txt` (Last Checked: 2026-09-09).
- **Pfad A Technical Hygiene**: Successfully completed full repository hygiene and contract audit.

## [0.1.1] - 2026-09-08

### Added
- **Dual Mermaid Visual Architecture & Workflow Diagrams**: Embedded interactive `flowchart TD` (System Architecture Flow) and `sequenceDiagram` (End-to-End Task & Safety Lifecycle) in both `README.md` and `README_de.md`.
- **14-Point Quick Navigation**: Added comprehensive structured navigation tables with verified markdown anchor targets in both English and German documentation.
- **Governance & Runtime Invariants Matrix**: Integrated a 10-row architectural invariants specification table covering 100% Local-First / Zero-Egress, Unprivileged User-Mode, Mandatory Dry-Run-First Safety Gate, Cryptographic Settings Fingerprint, Fail-Closed Double-Gated Delete, Strict Path Allowlists, Per-Folder Processing Memory, Configurable Stepping Semantics, Pluggable Standalone OCR, and Multi-OS CI Contract Integrity.
- **Contract Test Suite Expansion**: Added 4 new automated contract tests in `tests/test_metadata.py` verifying Mermaid diagram presence/syntax, Quick Navigation anchors, Governance Invariants table presence, and release notes completeness (bringing the test suite to 76 tests).

### Changed
- **Version Alignment (0.1.1)**: Synchronized version `0.1.1` across `pyproject.toml`, `fcsa/__init__.py`, `module manifest`, `README.md`, `README_de.md`, and `llms.txt`.
- **LLM-Ready Context Update (`llms.txt`)**: Updated timestamp to 2026-09-08 and added runtime invariants summary.

## [0.1.0] - 2026-09-06

### Added
- **GitHub Actions CI Workflow**: Multi-OS (`ubuntu-latest`, `windows-latest`, `macos-latest`) and multi-version Python matrix (`3.10`, `3.11`, `3.12`, `3.13`) in `.github/workflows/ci.yml` with concurrency control (`cancel-in-progress: true`), ruff linting, pytest suite, and isolated wheel smoke test.
- **Bilingual Security Policy (`SECURITY.md`)**: Comprehensive security and privacy invariants covering Local-First, Zero-Egress, Fail-Closed Delete & Trash protection, Mandatory Dry-Run-First safety gate, strict path allowlists, supported versions (`0.1.x`), 48-hour response SLA, and official vulnerability reporting channels.
- **Automated Metadata & Contract Test Suite**: `tests/test_metadata.py` verifying version parity across manifests and docs, bilingual README badge & language switch consistency, cross-ecosystem matrix linking, security policy structure, GitHub Actions workflow configuration, PEP 621 URL declarations, and `.gitignore` hygiene (72 total tests).

### Changed
- **PEP 621 Metadata Expansion**: Hardened `pyproject.toml` with standard ecosystem URLs (`Homepage`, `Repository`, `Issues`, `Changelog`, `Documentation`, `Security`, `Parent Organization`, `Umbrella Ecosystem`), PyPI classifiers, and `[tool.pytest.ini_options]`.
- **Gitignore Hardening**: Added synchronization conflict patterns (`*.sync-conflict-*`, `*.conflict`, `*-CONFLIT-*`), lock patterns (`LOCK*.txt`, `*.lock`), test coverage, and wheel smoke artifacts to `.gitignore`.
- **Documentation Parity & Ecosystem Badges**: Synchronized English and German `README.md`/`README_de.md` badges (CI, Version, Python, Platform, License, Tests, Security, Privacy, Ecosystem, Umbrella, LLM-Ready) and cross-ecosystem sibling matrix.

## [Unreleased] - 2026-08-18 (fixes within Durchgang 1, before first user review)

### Fixed

- **Packaging bug: `fcsa init` was broken outside an editable install.** The example
  config templates lived in a top-level `examples/` directory that
  `[tool.setuptools.packages.find]` never shipped, so `fcsa.cli.EXAMPLES_DIR` pointed
  at a path that only happened to exist under `pip install -e .`. Moved the templates to
  `fcsa/_examples/` (declared via `[tool.setuptools.package-data]`), verified by building
  an actual wheel and installing it — not just editable — into a fresh venv and running
  `fcsa init` there. Added `tests/test_cli_init.py`.
- **`README.md`/`README_de.md` overclaimed "dry run has zero side effects" while it
  actually wrote `processing-csa.json` into the scanned folder.** `run_scan_path` called
  `memory.save()` unconditionally, so a dry run left a new file inside the very folder it
  was previewing. Split the "a dry run happened" confirmation out of the per-scan-path
  processing memory into a new `fcsa.confirmations` module, stored entirely inside
  `config.json`'s `state_dir` (fcsa's own directory) — never inside a scanned folder. A
  dry run now only *reads* `processing-csa.json` (to plan the preview) and never calls
  `.save()` on it; that file is written exclusively during a live run. Verified end-to-end
  against a real wheel install: dry run leaves the scan folder's directory listing
  unchanged, live run afterwards writes `processing-csa.json` into the scan folder and
  `dry_run_confirmations.json` into `state_dir`.

- **A `state_dir`/`trash_dir` configured inside a `scan_path` could create a self-feeding
  loop.** A live run's own `processing-csa.json` (and trashed originals) would land inside
  the very tree being scanned, get discovered as "new" input on the next scan, and be
  categorized/moved/deleted again — silently re-breaking the dry-run-purity fix above too,
  since `dry_run_confirmations.json` lives in `state_dir`. Added
  `_forbid_state_inside_scan_paths()` to `fcsa.config` (same shape as the existing
  `_forbid_sensitive_path` guard) so this is rejected at config-load time with a clear
  `ConfigError` instead of surfacing as a confusing runtime loop. 4 new tests in
  `tests/test_config_safety.py`.

### Documented as assumptions (not specified verbatim by the ticket)

Two behaviours this build chose that the spec left implicit — flagged here so a
Durchgang 2 can overrule them if the user's intent was different:

- `default_stepping: false` collapses a repeated action id to a single dispatch, not just
  "order doesn't matter, but still run N times". The spec's own wording ties
  `default_stepping` to *order* ("ob Reihenfolge zählt"); this build additionally reads it
  as governing multiplicity.
- `duplicate_check` resolving to `skip` cancels every remaining action in that file's
  sequence, not just the `move`/`copy` that would have collided. Nothing in
  `action-rules.json`'s spec says a skip cancels unrelated later actions (e.g. an
  `ocr_extract` listed afterwards).

## [0.1.0] - 2026-08-18

### Added

- Initial build (Durchgang 1) per ticket `T-20260818-916568570`: configuration-driven
  file scan/categorize/act agent.
- `fcsa.config` — loading and validation of `config.json`, `categories-definitions.json`,
  `action-rules.json`; forbidden-path guard for `.PRIVAT`/`CREDENTIALS` segments; fail-closed
  unknown-check-type handling.
- `fcsa.fingerprint` — deterministic settings fingerprint over the three config files.
- `fcsa.memory` — per-scan-path `processing-csa.json` (written into the scanned folder),
  staleness detection on fingerprint drift, dry-run confirmation re-armed on settings change.
- `fcsa.scanner` — incremental, config-driven scan with include/exclude formats, robust
  against locked/unreadable files (`OSError` caught per file, never aborts the scan).
- `fcsa.categorizer` — filename/extension/content-pattern detection with checks/gates,
  fallback category.
- `fcsa.actions` — action engine with exact stepping semantics (ordered dispatch incl.
  double-execution of duplicated action ids when `default_stepping: true`; deduped set
  dispatch when `false`); handlers for `duplicate_check`, `move`, `copy`, `delete`,
  `ocr_extract`, `place_information` (sidecar file / processing memory / filename tag).
- `fcsa.duplicates` — sha256-based duplicate detection and skip/overwrite/rename/quarantine
  resolution.
- `fcsa.trash` — fail-closed delete: always to `trash_dir`, hard delete only with the
  double gate (`action-rules.json` + `config.json` both `true`).
- `fcsa.ocr` — pluggable OCR backend (`none` / `command`), no OCR engine bundled.
- `fcsa.pipeline` + `fcsa.cli` — orchestration and CLI (`init`, `run --dry-run`, `run`,
  `status`), with the dry-run-before-live safety gate (`--force-first-run` override).
- Safe example configs in `examples/` (`fcsa init` never points at a real folder).
- 53 pytest tests covering scanner, categorizer, stepping, fingerprint/staleness,
  duplicates, dry-run safety gate, fail-closed delete, and OCR + information placement.
- `module manifest` (category `tools`, kind `tool`, status `development`,
  visibility `private`).

### Not included in this pass

- No real user folder has been scanned or configured — activation on actual folders is
  an explicit, separate user decision (see `internal task list`).
- No OCR engine ships with this module by design; only the pluggable backend interface.
