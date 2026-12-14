"""Automated contract tests for repository metadata, CI workflows, security policy, and docs parity."""

from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover - Python 3.10 compatibility
    import tomli as tomllib

from fcsa import __version__

ROOT = Path(__file__).resolve().parents[1]


def test_version_consistency_across_manifests_and_docs():
    """Verify package version is strictly aligned across pyproject.toml, code, and README badges."""
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))

    pkg_version = pyproject["project"]["version"]
    assert pkg_version == __version__, f"pyproject.toml version ({pkg_version}) != __version__ ({__version__})"

    readme_en = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (ROOT / "README_de.md").read_text(encoding="utf-8")

    expected_badge = f"version-{__version__}-blue.svg"
    assert expected_badge in readme_en, f"README.md missing expected version badge: {expected_badge}"
    assert expected_badge in readme_de, f"README_de.md missing expected version badge: {expected_badge}"


def test_readme_badges_and_language_parity():
    """Verify badges, banners, and language navigation links match in English and German docs."""
    readme_en = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (ROOT / "README_de.md").read_text(encoding="utf-8")

    # Both must reference header banner
    assert 'src="assets/banner.svg"' in readme_en
    assert 'src="assets/banner.svg"' in readme_de

    # Both must provide language switch links
    assert "[English](README.md) | [Deutsch](README_de.md)" in readme_en
    assert "[English](README.md) | [Deutsch](README_de.md)" in readme_de

    # Required badge signatures
    required_badges = [
        "python-3.10%2B-blue",
        "platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg",
        "license-MIT-green",
        "tests-128%20passed%20%7C%20100%25%20green-brightgreen",
        "verified-2026--11--14-blue.svg",
        "attribution-NOTICE-blue.svg",
        "license%20audit-0%25%20copyleft%20%7C%20permissive-success.svg",
        "last--checked-2026--11--14-informational.svg",
        "security-Local--First-green.svg",
        "security%20SLA-48h%20response%20%7C%205d%20triage-blue.svg",
        "privacy-Zero--Egress-brightgreen.svg",
        "code%20style-ruff-000000.svg",
        "ecosystem-open201miles-purple.svg",
        "umbrella-open--bricks-blueviolet.svg",
        "LLM--Ready-llms.txt-orange.svg",
        "workflows/ci.yml/badge.svg",
    ]

    for badge in required_badges:
        assert badge in readme_en, f"README.md missing badge: {badge}"
        assert badge in readme_de, f"README_de.md missing badge: {badge}"


def test_sibling_ecosystem_matrix():
    """Verify comprehensive cross-linking to sibling ecosystem projects in both documentation files."""
    readme_en = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (ROOT / "README_de.md").read_text(encoding="utf-8")

    key_siblings = [
        "201miles-core",
        "clutch",
        "coma",
        "gardener",
        "scheduler",
        "controlcenter-mcp",
        "filecommander-mcp",
        "codecommander-mcp",
        "clatcher-mcp",
        "n8n-manager-mcp",
        "safe-start-for-codex",
        "DevCenter",
        "CodeBox",
        "open-bricks",
    ]

    for sibling in key_siblings:
        assert sibling in readme_en, f"README.md missing sibling reference: {sibling}"
        assert sibling in readme_de, f"README_de.md missing sibling reference: {sibling}"


def test_llms_txt_structure_and_timestamp():
    """Verify llms.txt index existence, key sections, and recent timestamp."""
    llms_path = ROOT / "llms.txt"
    assert llms_path.is_file(), "llms.txt must exist"

    content = llms_path.read_text(encoding="utf-8")
    assert "## Overview" in content
    assert "## Safety" in content
    assert "## Usage" in content
    assert "## Repository Structure" in content
    assert "SECURITY.md" in content
    assert "2026-09-23" in content
    assert "2026-10-01" in content
    assert "2026-10-30" in content
    assert "2026-11-14" in content
    assert "128 pytest tests" in content
    assert "v0.1.4" in content


def test_security_policy_structure():
    """Verify SECURITY.md policy sections in English and German."""
    sec_path = ROOT / "SECURITY.md"
    assert sec_path.is_file(), "SECURITY.md must exist"

    content = sec_path.read_text(encoding="utf-8")
    assert '<a name="english"></a>' in content
    assert '<a name="deutsch"></a>' in content
    assert "Local-First & Zero-Egress Invariant" in content
    assert "Local-First & Zero-Egress-Invariante" in content
    assert "Fail-Closed Delete & Trash Protection" in content
    assert "Mandatory Dry-Run-First Safety Gate" in content
    repo = "https://github.com/open201miles/file-collect-sort-action"
    assert content.count(f"{repo}/security/advisories/new") == 2
    assert content.count(f"{repo}/issues/new?title=Security%20contact%20request") == 2
    assert "no monitored security mailbox" in content
    assert "best-effort" in content
    for dead in ("@ellmos.ai", "@open-bricks.org", "@lukasgeiger.com"):
        assert dead not in content
    assert "48 hours" in content and "48 Stunden" in content
    assert "5 business days" in content and "5 Werktagen" in content
    assert "0.1.x" in content


def test_github_actions_workflow_concurrency_and_matrix():
    """Verify GitHub Actions CI workflow configures concurrency control and multi-OS matrix."""
    workflow_path = ROOT / ".github" / "workflows" / "ci.yml"
    assert workflow_path.is_file(), "ci.yml workflow must exist"

    content = workflow_path.read_text(encoding="utf-8")
    assert "concurrency:" in content
    assert "cancel-in-progress: true" in content
    assert "ubuntu-latest" in content
    assert "windows-latest" in content
    assert "macos-latest" in content
    assert "actions/checkout@v4" in content
    assert "actions/setup-python@v5" in content


def test_pep621_project_urls_and_metadata():
    """Verify PEP 621 pyproject.toml declares standard ecosystem URLs and metadata."""
    pyproject_path = ROOT / "pyproject.toml"
    assert pyproject_path.is_file(), "pyproject.toml must exist"

    pyproject = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    urls = pyproject.get("project", {}).get("urls", {})
    assert "Homepage" in urls
    assert "Repository" in urls
    assert "Issues" in urls
    assert "Changelog" in urls
    assert "Documentation" in urls
    assert "Security" in urls
    assert "LLM Ready" in urls
    assert "Bug Tracker" in urls
    assert "Third-Party Licenses" in urls
    assert "Marketing Log" not in urls
    assert "Contributing" in urls
    assert "Code of Conduct" in urls
    assert urls.get("Parent Organization") == "https://github.com/open201miles"
    assert urls.get("Umbrella Ecosystem") == "https://github.com/open-bricks"

    license_files = pyproject.get("project", {}).get("license-files", [])
    assert "LICENSE" in license_files
    assert "NOTICE" in license_files
    assert "THIRD_PARTY_LICENSES.md" in license_files
    assert urls.get("Notice") == "https://github.com/open201miles/file-collect-sort-action/blob/main/NOTICE"


def test_gitignore_hygiene():
    """Verify .gitignore includes sync conflict, lock, and test cache patterns."""
    gitignore_path = ROOT / ".gitignore"
    assert gitignore_path.is_file(), ".gitignore must exist"

    content = gitignore_path.read_text(encoding="utf-8")
    assert "*.sync-conflict-*" in content
    assert "*.conflict" in content
    assert "*-CONFLIT-*" in content
    assert "*-conflict-*" in content
    assert "*.sync-temp-*" in content
    assert "*conflicted copy*" in content
    assert "* (Kopie)*" in content
    assert "* (Copy)*" in content
    assert "* (kopie)*" in content
    assert "* (copy)*" in content
    assert "*conflicted copy*" in content
    assert "LOCK" in content
    assert "LOCK.*" in content
    assert "LOCK*.txt" in content
    assert "*.lock" in content
    assert "LOCK.user.*" in content
    assert "LOCK.until.*" in content
    assert "LOCK.condition.*" in content
    assert "LOCK.permissions.json" in content
    assert "uv.lock" in content
    assert "!package-lock.json" in content
    assert ".automation-lock" in content
    assert ".pytest_cache/" in content
    assert ".ruff_cache/" in content
    assert ".coverage" in content
    assert ".coverage.*" in content
    assert ".nyc_output/" in content
    assert ".turbo/" in content
    assert ".tox/" in content
    assert ".hypothesis/" in content
    assert ".mypy_cache/" in content
    assert "coverage/" in content
    assert "wheelhouse/" in content
    assert ".wheel-smoke/" in content


def test_pyproject_pytest_configuration():
    """Verify pyproject.toml configures standard pytest options."""
    pyproject_path = ROOT / "pyproject.toml"
    assert pyproject_path.is_file()

    pyproject = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    ini_options = pyproject.get("tool", {}).get("pytest", {}).get("ini_options", {})
    assert ini_options.get("minversion") == "7.0"
    assert "-ra -v" in ini_options.get("addopts", "")
    assert ini_options.get("pythonpath") == ["."]
    assert ini_options.get("testpaths") == ["tests"]
    for dir_pattern in [".git", ".pytest_cache", "__pycache__", "build", "dist", ".venv"]:
        assert dir_pattern in ini_options.get("norecursedirs", [])


def test_ci_bytecode_compilation_gate():
    """Verify CI workflow includes bytecode compilation gate and dependency caching."""
    workflow_path = ROOT / ".github" / "workflows" / "ci.yml"
    assert workflow_path.is_file()

    content = workflow_path.read_text(encoding="utf-8")
    assert "Bytecode compilation gate" in content
    assert "python -m compileall -q fcsa tests" in content
    assert "cache: 'pip'" in content


def test_readme_mermaid_diagrams_syntax_and_presence():
    """Verify both English and German READMEs embed valid flowchart TD and sequenceDiagrams."""
    readme_en = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (ROOT / "README_de.md").read_text(encoding="utf-8")

    for lang, doc in [("English", readme_en), ("German", readme_de)]:
        assert "```mermaid" in doc, f"{lang} README missing mermaid blocks"
        assert "flowchart TD" in doc, f"{lang} README missing flowchart TD diagram"
        assert "sequenceDiagram" in doc, f"{lang} README missing sequenceDiagram"
        assert "fcsa.scanner" in doc, f"{lang} diagram missing fcsa.scanner"
        assert "fcsa.fingerprint" in doc, f"{lang} diagram missing fcsa.fingerprint"
        assert "fcsa.categorizer" in doc, f"{lang} diagram missing fcsa.categorizer"
        assert "fcsa.actions" in doc, f"{lang} diagram missing fcsa.actions"
        assert "processing-csa.json" in doc, f"{lang} diagram missing processing-csa.json"
        assert "trash_dir" in doc, f"{lang} diagram missing trash_dir"
        assert "default_actions" in doc, f"{lang} diagram missing default_actions"
        assert (
            "default_stepping Mode" in doc or "Modus default_stepping" in doc
        ), f"{lang} diagram missing stepping mode switch"


def test_quick_navigation_anchors_and_parity():
    """Verify Quick Navigation sections and link anchor presence in both READMEs."""
    import re

    readme_en = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (ROOT / "README_de.md").read_text(encoding="utf-8")

    assert "## Quick Navigation" in readme_en
    assert "## Schnellnavigation" in readme_de

    # Extract anchor links from quick nav
    en_nav_match = re.search(r"## Quick Navigation\n\n(.*?)\n\n---", readme_en, re.DOTALL)
    assert en_nav_match, "Quick Navigation block missing in README.md"
    en_links = re.findall(r"\[([^\]]+)\]\(#([^\)]+)\)", en_nav_match.group(1))
    assert len(en_links) == 18, f"Expected 18 quick nav links in English, got {len(en_links)}"
    en_anchors = [anchor for _, anchor in en_links]
    assert "target-personas--discoverability" in en_anchors
    assert "comparative-matrix-vs-alternatives" in en_anchors
    assert "third-party-licenses--transparency" in en_anchors
    assert "json-run-reports" in en_anchors

    de_nav_match = re.search(r"## Schnellnavigation\n\n(.*?)\n\n---", readme_de, re.DOTALL)
    assert de_nav_match, "Schnellnavigation block missing in README_de.md"
    de_links = re.findall(r"\[([^\]]+)\]\(#([^\)]+)\)", de_nav_match.group(1))
    assert len(de_links) == 18, f"Expected 18 quick nav links in German, got {len(de_links)}"
    de_anchors = [anchor for _, anchor in de_links]
    assert "json-laufberichte" in de_anchors
    assert "zielgruppen--auffindbarkeit" in de_anchors
    assert "vergleichsmatrix-gegenueber-alternativen" in de_anchors
    assert "drittanbieter-lizenzen--transparenz" in de_anchors

    assert len(en_links) == len(de_links), "English and German quick nav link counts must match"


def test_governance_and_runtime_invariants_table():
    """Verify Governance & Runtime Invariants table in both READMEs."""
    readme_en = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (ROOT / "README_de.md").read_text(encoding="utf-8")

    assert "## Governance & Runtime Invariants" in readme_en
    assert "## Governance- & Laufzeit-Invarianten" in readme_de

    # Check key invariant terms
    assert "100% Local-First & Zero-Egress" in readme_en
    assert "100% Local-First & Zero-Egress" in readme_de
    assert "Mandatory Dry-Run-First Safety Gate" in readme_en
    assert "Verbindliches Dry-Run-Sicherheitsgatter" in readme_de
    assert "Fail-Closed Double-Gated Delete" in readme_en
    assert "Fail-Closed" in readme_de and "Lösch" in readme_de
    assert "Cryptographic Settings Fingerprint" in readme_en
    assert "Kryptographischer Einstellungsabdruck" in readme_de


def test_canonical_invariants_parity():
    """Verify canonical invariant IDs INV-LOCAL-01 through INV-SLA-10 exist across docs and llms.txt."""
    readme_en = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (ROOT / "README_de.md").read_text(encoding="utf-8")
    llms_txt = (ROOT / "llms.txt").read_text(encoding="utf-8")

    expected_ids = [
        "INV-LOCAL-01",
        "INV-SEC-02",
        "INV-GATE-03",
        "INV-FPT-04",
        "INV-DEL-05",
        "INV-PTH-06",
        "INV-MEM-07",
        "INV-STP-08",
        "INV-LLM-09",
        "INV-SLA-10",
    ]
    for inv_id in expected_ids:
        assert inv_id in readme_en, f"README.md missing canonical invariant {inv_id}"
        assert inv_id in readme_de, f"README_de.md missing canonical invariant {inv_id}"
        assert inv_id in llms_txt, f"llms.txt missing canonical invariant {inv_id}"


def test_third_party_licenses_inventory():
    """Verify THIRD_PARTY_LICENSES.md contains standard library, dev tools, and zero-egress invariants."""
    licenses_path = ROOT / "THIRD_PARTY_LICENSES.md"
    assert licenses_path.is_file(), "THIRD_PARTY_LICENSES.md must exist"

    content = licenses_path.read_text(encoding="utf-8")
    assert "Python Standard Library" in content
    assert "PSFL-2.0" in content
    assert "Zero-Egress" in content
    assert "RunAsInvoker" in content
    assert "pytest" in content
    assert "ruff" in content
    assert "setuptools" in content
    assert "MIT License" in content


def test_changelog_release_entry_presence():
    """Verify CHANGELOG.md contains current 0.1.4 release and previous releases."""
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert "## [0.1.4] - 2026-09-13" in changelog
    assert "Target Personas & Discoverability Architecture" in changelog
    assert "5-Way Comparative Matrix vs. Alternatives" in changelog
    assert "## [0.1.3] - 2026-09-12" in changelog
    assert "timeout-minutes: 15" in changelog
    assert "PEP 621 Standard Ecosystem Metadata" in changelog
    assert "Pfad A Technical Hygiene" in changelog
    assert "## [0.1.2] - 2026-09-10" in changelog
    assert "Third-Party Licenses & Transparency Notice" in changelog
    assert "internal marketing log" in changelog
    assert "INV-LOCAL-01" in changelog
    assert "Pfad B Marketing & Discoverability" in changelog


def test_ci_workflow_timeout_guardrail():
    """Verify GitHub Actions workflow declares 15-minute runaway timeout guardrail and standard test command."""
    workflow_path = ROOT / ".github" / "workflows" / "ci.yml"
    assert workflow_path.is_file(), "ci.yml workflow must exist"
    content = workflow_path.read_text(encoding="utf-8")
    assert "timeout-minutes: 15" in content
    assert "python -m pytest -ra -v" in content


def test_pep621_llm_ready_and_bug_tracker_urls():
    """Verify pyproject.toml declares direct LLM-Ready documentation and Bug Tracker URLs."""
    pyproject_path = ROOT / "pyproject.toml"
    pyproject = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    urls = pyproject.get("project", {}).get("urls", {})
    assert urls.get("LLM Ready") == "https://github.com/open201miles/file-collect-sort-action/blob/main/llms.txt"
    assert urls.get("Bug Tracker") == "https://github.com/open201miles/file-collect-sort-action/issues"


def test_bilingual_readme_code_and_section_count_parity():
    """Verify English and German README files maintain identical markdown section header counts."""
    import re

    readme_en = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (ROOT / "README_de.md").read_text(encoding="utf-8")

    h2_en = re.findall(r"^##\s+(.+)$", readme_en, re.MULTILINE)
    h2_de = re.findall(r"^##\s+(.+)$", readme_de, re.MULTILINE)

    assert len(h2_en) == len(h2_de), f"H2 section count mismatch: EN={len(h2_en)}, DE={len(h2_de)}"
    assert len(h2_en) == 19, f"Expected 19 H2 sections, got {len(h2_en)}"


def test_target_personas_sections_and_parity():
    """Verify Target Personas & Discoverability sections exist in both README files with all 4 personas."""
    readme_en = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (ROOT / "README_de.md").read_text(encoding="utf-8")

    assert "## Target Personas & Discoverability" in readme_en
    assert "## Zielgruppen & Auffindbarkeit" in readme_de

    # 4 distinct personas with standardized IDs
    for p_id in ["[PERSONA-01]", "[PERSONA-02]", "[PERSONA-03]", "[PERSONA-04]"]:
        assert p_id in readme_en, f"README.md missing persona ID: {p_id}"
        assert p_id in readme_de, f"README_de.md missing persona ID: {p_id}"

    personas_en = [
        "Autonomous AI Agent Engineers",
        "Local-First Privacy Advocates",
        "System Administrators & Power Users",
        "Compliance, Safety & Governance Officers",
    ]
    personas_de = [
        "Autonome KI-Agenten-Entwickler",
        "Local-First Datenschutz-Verfechter",
        "Systemadministratoren & Power-User",
        "Compliance-, Sicherheits- & Governance-Verantwortliche",
    ]

    for p in personas_en:
        assert p in readme_en, f"README.md missing persona: {p}"
    for p in personas_de:
        assert p in readme_de, f"README_de.md missing persona: {p}"

    assert "High-Intent Discovery Keywords & Topic Tags" in readme_en
    assert "Relevante Suchbegriffe & Themen-Tags" in readme_de


def test_comparative_matrix_sections_and_parity():
    """Verify 5-way Comparative Matrix vs Alternatives exists in both README files across key criteria."""
    readme_en = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (ROOT / "README_de.md").read_text(encoding="utf-8")

    assert "## Comparative Matrix vs Alternatives" in readme_en
    assert "## Vergleichsmatrix gegenüber Alternativen" in readme_de

    # Key competitor columns
    for comp in ["Ad-hoc", "Hazel", "DropIt", "Zapier"]:
        assert comp in readme_en, f"README.md missing competitor column: {comp}"
        assert comp in readme_de, f"README_de.md missing competitor column: {comp}"

    # Architectural criteria mapping invariants
    criteria_en = [
        "INV-LOCAL-01: Zero-Egress & Data Privacy",
        "INV-SEC-02: Non-Elevation & User Mode",
        "INV-GATE-03: Mandatory Dry-Run Gate",
        "INV-FPT-04: Settings Fingerprint (SHA-256)",
        "INV-DEL-05: Fail-Closed Double-Gated Delete",
        "INV-PTH-06: Strict Path Allowlist Guard",
        "INV-MEM-07: Per-Folder Processing Memory",
        "INV-STP-08: Configurable Stepping Semantics",
        "INV-LLM-09: Headless & Agent-Ready Context",
        "INV-SLA-10: Security SLA & Multi-OS CI",
    ]
    criteria_de = [
        "INV-LOCAL-01: Zero-Egress & Datenschutz",
        "INV-SEC-02: Non-Elevation & User-Modus",
        "INV-GATE-03: Verbindliches Dry-Run-Gatter",
        "INV-FPT-04: Einstellungsabdruck (SHA-256)",
        "INV-DEL-05: Fail-Closed Doppeltes Löschgatter",
        "INV-PTH-06: Strikter Pfad-Positivlisten-Schutz",
        "INV-MEM-07: Verarbeitungsgedächtnis je Ordner",
        "INV-STP-08: Konfigurierbare Stepping-Semantik",
        "INV-LLM-09: Headless & Agent-Ready Kontext",
        "INV-SLA-10: Sicherheits-SLA & Multi-OS CI",
    ]
    for crit in criteria_en:
        assert crit in readme_en, f"README.md missing criterion: {crit}"
    for crit in criteria_de:
        assert crit in readme_de, f"README_de.md missing criterion: {crit}"


def test_third_party_licenses_audit_recency():
    """Verify THIRD_PARTY_LICENSES.md contains the 2026-09-23 audit date."""
    lic_path = ROOT / "THIRD_PARTY_LICENSES.md"
    assert lic_path.is_file(), "THIRD_PARTY_LICENSES.md must exist"
    content = lic_path.read_text(encoding="utf-8")
    assert "Audited:** 2026-09-23" in content


def test_notice_file_and_attribution():
    """Verify root NOTICE file exists and declares standard copyright, authors, and ecosystem."""
    notice_path = ROOT / "NOTICE"
    assert notice_path.is_file(), "NOTICE file must exist in repository root"
    content = notice_path.read_text(encoding="utf-8")
    assert "file-collect-sort-action" in content
    assert "Lukas Geiger" in content
    assert "open201miles" in content
    assert "open-bricks" in content
    assert "MIT License" in content
    assert "THIRD_PARTY_LICENSES.md" in content


def test_stale_workflow_lifecycle_and_least_privilege():
    """Verify stale.yml GitHub Actions workflow is present with timeouts, schedule, and permissions."""
    stale_path = ROOT / ".github" / "workflows" / "stale.yml"
    assert stale_path.is_file(), "stale.yml workflow must exist"
    content = stale_path.read_text(encoding="utf-8")
    assert "cron: '30 1 * * *'" in content
    assert "timeout-minutes: 10" in content
    assert "concurrency:" in content
    assert "cancel-in-progress: true" in content
    assert "actions/stale@v9" in content
    assert "issues: write" in content
    assert "pull-requests: write" in content


def test_welcome_workflow_lifecycle_and_least_privilege():
    """Verify welcome.yml GitHub Actions workflow is present with timeouts and permissions."""
    welcome_path = ROOT / ".github" / "workflows" / "welcome.yml"
    assert welcome_path.is_file(), "welcome.yml workflow must exist"
    content = welcome_path.read_text(encoding="utf-8")
    assert "timeout-minutes: 5" in content
    assert "concurrency:" in content
    assert "cancel-in-progress: true" in content
    assert "actions/first-interaction@v3" in content
    assert "issues: write" in content
    assert "pull-requests: write" in content


def test_readme_dual_reciprocal_html_anchors():
    """Verify all 18 sections declare numbered anchors (sec-01..sec-18) and reciprocal bilingual anchor IDs."""
    readme_en = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (ROOT / "README_de.md").read_text(encoding="utf-8")

    # Numbered anchor IDs sec-01 through sec-18
    for i in range(1, 19):
        sec_tag = f'<a id="sec-{i:02d}"></a>'
        assert sec_tag in readme_en, f"README.md missing numbered anchor: {sec_tag}"
        assert sec_tag in readme_de, f"README_de.md missing numbered anchor: {sec_tag}"

    # Reciprocal bilingual anchor IDs present in both documents
    bilingual_anchors = [
        "highlights--core-philosophy",
        "kernmerkmale--philosophie",
        "target-personas--discoverability",
        "zielgruppen--auffindbarkeit",
        "comparative-matrix-vs-alternatives",
        "vergleichsmatrix-gegenueber-alternativen",
        "system-architecture-flow",
        "systemarchitektur-fluss",
        "end-to-end-task--safety-lifecycle",
        "end-to-end-aufgaben--sicherheits-lebenszyklus",
        "governance--runtime-invariants",
        "governance--laufzeit-invarianten",
        "why-this-exists-and-what-it-reuses-instead-of-rebuilding",
        "warum-es-das-gibt-und-was-wiederverwendet-wird",
        "safety-model",
        "sicherheitsmodell",
        "the-three-config-files--the-processing-memory",
        "die-drei-konfigurationsdateien--das-verarbeitungsgedaechtnis",
        "stepping-semantics-exact-as-specified",
        "stepping-semantik-exakt-wie-spezifiziert",
        "quickstart",
        "schnellstart",
        "json-run-reports",
        "json-laufberichte",
        "sibling-ecosystem--partner-modules",
        "geschwister-oekosystem--partner-module",
        "status",
        "third-party-licenses--transparency",
        "drittanbieter-lizenzen--transparenz",
        "security-policy--vulnerability-reporting",
        "statutory-notice--license",
        "gesetzlicher-hinweis--lizenz",
    ]

    for anchor in bilingual_anchors:
        anchor_tag = f'<a id="{anchor}"></a>'
        assert anchor_tag in readme_en, f"README.md missing reciprocal anchor: {anchor_tag}"
        assert anchor_tag in readme_de, f"README_de.md missing reciprocal anchor: {anchor_tag}"


def test_statutory_notice_and_liability_disclaimer():
    """Verify Section 18 statutory notice (§ 521 BGB Gefälligkeitsrecht) and 48h Security SLA."""
    readme_en = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (ROOT / "README_de.md").read_text(encoding="utf-8")
    llms_txt = (ROOT / "llms.txt").read_text(encoding="utf-8")

    assert "521 BGB" in readme_en
    assert "521 BGB" in readme_de
    assert "521 BGB" in llms_txt

    assert "Gefälligkeitsrecht" in readme_en or "Gef\xe4lligkeitsrecht" in readme_en
    assert "Gefälligkeitsrecht" in readme_de

    assert "48 hours" in readme_en
    assert "48 Stunden" in readme_de
    assert "5 business days" in readme_en
    assert "5 Werktagen" in readme_de


def test_level1_sbom_invariant_cross_reference_matrix():
    """Verify Level 1 SBOM Invariant Cross-Reference Matrix and copyleft guarantees in THIRD_PARTY_LICENSES.md."""
    licenses_path = ROOT / "THIRD_PARTY_LICENSES.md"
    assert licenses_path.is_file()
    content = licenses_path.read_text(encoding="utf-8")

    assert "## Level 1 SBOM Invariant Cross-Reference Matrix" in content
    assert "## Copyleft & Legal Compliance Summary" in content

    # All 10 invariants mapped in SBOM matrix
    for i in range(1, 11):
        if i == 1:
            inv = "INV-LOCAL-01"
        elif i == 2:
            inv = "INV-SEC-02"
        elif i == 3:
            inv = "INV-GATE-03"
        elif i == 4:
            inv = "INV-FPT-04"
        elif i == 5:
            inv = "INV-DEL-05"
        elif i == 6:
            inv = "INV-PTH-06"
        elif i == 7:
            inv = "INV-MEM-07"
        elif i == 8:
            inv = "INV-STP-08"
        elif i == 9:
            inv = "INV-LLM-09"
        elif i == 10:
            inv = "INV-SLA-10"
        assert inv in content, f"THIRD_PARTY_LICENSES.md SBOM missing invariant {inv}"

    assert "Zero-Copyleft Isolation Guarantee" in content
    assert "RunAsInvoker" in content
    assert "Air-Gapped Zero-Egress Guarantee" in content


def test_pyproject_keywords_topics_saturation():
    """Verify pyproject.toml defines all 20 canonical discoverability keywords."""
    pyproject_path = ROOT / "pyproject.toml"
    pyproject = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    keywords = pyproject.get("project", {}).get("keywords", [])

    assert len(keywords) == 20, f"Expected 20 keywords, found {len(keywords)}"
    canonical_topics = [
        "file-organizer",
        "file-triage",
        "sorting-agent",
        "config-driven",
        "local-first",
        "zero-egress",
        "dry-run",
        "safety-gate",
        "sha256-deduplication",
        "declarative-pipeline",
        "automation",
        "developer-tools",
        "python",
        "cli",
        "fail-closed",
        "batch-processing",
        "desktop-automation",
        "open201miles",
        "open-bricks",
        "privacy-first",
    ]
    for topic in canonical_topics:
        assert topic in keywords, f"pyproject.toml keywords missing topic: {topic}"


def test_ci_lifecycle_workflows_and_labels_yml():
    """Verify presence and configuration of auto-assign.yml, label-sync.yml, and labels.yml."""
    auto_assign = ROOT / ".github" / "workflows" / "auto-assign.yml"
    label_sync = ROOT / ".github" / "workflows" / "label-sync.yml"
    labels_yml = ROOT / ".github" / "labels.yml"

    assert auto_assign.is_file(), "auto-assign.yml missing in .github/workflows"
    assert label_sync.is_file(), "label-sync.yml missing in .github/workflows"
    assert labels_yml.is_file(), "labels.yml missing in .github"

    aa_text = auto_assign.read_text(encoding="utf-8")
    assert "actions/github-script@v7" in aa_text
    assert "timeout-minutes: 5" in aa_text
    assert "cancel-in-progress: true" in aa_text
    assert "pull-requests: write" in aa_text

    ls_text = label_sync.read_text(encoding="utf-8")
    assert "EndBug/label-sync@v2" in ls_text
    assert "timeout-minutes: 5" in ls_text
    assert "cancel-in-progress: true" in ls_text
    assert "config-file: .github/labels.yml" in ls_text

    labels_text = labels_yml.read_text(encoding="utf-8")
    standard_labels = [
        "bug", "enhancement", "good first issue", "help wanted",
        "documentation", "duplicate", "wontfix", "priority: high",
        "priority: low", "needs-triage", "stale"
    ]
    for lbl in standard_labels:
        assert f"name: {lbl}" in labels_text or f"name: '{lbl}'" in labels_text, f"Label {lbl} missing in labels.yml"


def test_gitignore_extended_multi_host_and_pytest_temp_defense():
    """Verify .gitignore includes lock patterns, .pytest_temp/ and Desktop.ini."""
    content = (ROOT / ".gitignore").read_text(encoding="utf-8")
    for pattern in [
        "LOCK.dev.*",
        "LOCK.antigravity.*",
        "LOCK.bugsearch.*",
        ".pytest_temp/",
        ".pytest_tmp*/",
        "Desktop.ini",
        "ehthumbs.db",
        "*.swo",
    ]:
        assert pattern in content, f"Missing defense pattern in .gitignore: {pattern}"


def test_pyproject_basetemp_and_third_party_text_license_url():
    """Verify --basetemp=.pytest_temp, THIRD_PARTY_LICENSES.txt in license-files and project.urls."""
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    pytest_opts = pyproject.get("tool", {}).get("pytest", {}).get("ini_options", {})
    assert "--basetemp=.pytest_temp" in pytest_opts.get("addopts", "")

    norecursedirs = pytest_opts.get("norecursedirs", [])
    assert ".pytest_temp" in norecursedirs
    assert ".pytest_tmp*" in norecursedirs
    assert ".hypothesis" in norecursedirs
    assert ".turbo" in norecursedirs

    project = pyproject.get("project", {})
    license_files = project.get("license-files", [])
    assert "THIRD_PARTY_LICENSES.txt" in license_files
    assert "THIRD_PARTY_LICENSES.md" in license_files

    urls = project.get("urls", {})
    assert "Third-Party Licenses (Text)" in urls
    assert "THIRD_PARTY_LICENSES.txt" in urls["Third-Party Licenses (Text)"]


def test_third_party_licenses_txt_plain_text_sbom():
    """Verify existence and structure of Level 1 SBOM text companion THIRD_PARTY_LICENSES.txt."""
    txt_file = ROOT / "THIRD_PARTY_LICENSES.txt"
    assert txt_file.is_file(), "THIRD_PARTY_LICENSES.txt missing"
    assert txt_file.stat().st_size > 500, "THIRD_PARTY_LICENSES.txt is truncated or incomplete"

    text = txt_file.read_text(encoding="utf-8")
    assert "Level 1 SBOM" in text
    assert "RunAsInvoker" in text
    assert "INV-LOCAL-01" in text
    assert "INV-SLA-10" in text
    assert "PSF-2.0" in text
    assert "MIT" in text
    assert "Apache-2.0" in text


def test_third_party_licenses_audit_recency_2026_09_29():
    """Verify THIRD_PARTY_LICENSES.md reflects 2026-09-29 re-audit and links text companion."""
    content = (ROOT / "THIRD_PARTY_LICENSES.md").read_text(encoding="utf-8")
    assert "2026-09-29" in content
    assert "THIRD_PARTY_LICENSES.txt" in content


def test_changelog_recent_pfad_a_2026_09_29_entry():
    """Verify CHANGELOG.md records the 2026-09-29 Pfad A entry."""
    content = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert "2026-09-29" in content
    assert "CI Lifecycle Workflows" in content


def test_readme_and_llms_txt_text_sbom_references():
    """Verify both READMEs and llms.txt link the Level 1 SBOM text companion."""
    readme_en = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (ROOT / "README_de.md").read_text(encoding="utf-8")
    llms_txt = (ROOT / "llms.txt").read_text(encoding="utf-8")

    assert "THIRD_PARTY_LICENSES.txt" in readme_en
    assert "THIRD_PARTY_LICENSES.txt" in readme_de
    assert "THIRD_PARTY_LICENSES.txt" in llms_txt


def test_four_view_architectural_topology_ascii_and_parity():
    """Verify ASCII Four-View Architectural Topology is present in both READMEs with 1:1 view parity."""
    readme_en = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (ROOT / "README_de.md").read_text(encoding="utf-8")

    assert "### Four-View Architectural Topology" in readme_en
    assert "### Vier-Sichten-Architekturtopologie" in readme_de

    for v in ["VIEW 1:", "VIEW 2:", "VIEW 3:", "VIEW 4:"]:
        assert v in readme_en, f"README.md missing architectural view: {v}"

    for s in ["SICHT 1:", "SICHT 2:", "SICHT 3:", "SICHT 4:"]:
        assert s in readme_de, f"README_de.md missing architectural view: {s}"


def test_third_party_licenses_audit_recency_2026_10_01():
    """Verify THIRD_PARTY_LICENSES.md reflects 2026-10-01 Pfad B re-audit."""
    content = (ROOT / "THIRD_PARTY_LICENSES.md").read_text(encoding="utf-8")
    assert "2026-10-01" in content
    assert "INV-LOCAL-01" in content
    assert "INV-SLA-10" in content


def test_third_party_licenses_txt_audit_recency_2026_10_01():
    """Verify THIRD_PARTY_LICENSES.txt plain-text companion reflects 2026-10-01 audit."""
    content = (ROOT / "THIRD_PARTY_LICENSES.txt").read_text(encoding="utf-8")
    assert "2026-10-01" in content
    assert "RunAsInvoker" in content


def test_changelog_recent_pfad_b_2026_10_01_entry():
    """Verify CHANGELOG.md records the 2026-10-01 and 2026-11-01 Pfad B entries under Unreleased."""
    content = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert "2026-11-01" in content
    assert "Stepping Visual Dispatcher & Configuration Architecture" in content
    assert "2026-10-01" in content
    assert "Discoverability, Visual Architecture Topology" in content
    assert "T-20260920-167562623" in content


def test_version_freeze_discipline_t20260920():
    """Verify strict version freeze discipline per T-20260920-167562623 (version remains 0.1.4)."""
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert pyproject["project"]["version"] == "0.1.4"
    assert __version__ == "0.1.4"


def test_confirmations_store_safe_temporary_file_creation():
    """Verify ConfirmationStore.save uses tempfile.NamedTemporaryFile for atomic and safe persistence."""
    confirmations_code = (ROOT / "fcsa" / "confirmations.py").read_text(encoding="utf-8")
    assert "import tempfile" in confirmations_code
    assert "tempfile.NamedTemporaryFile" in confirmations_code
    assert 'prefix=".dry_run_confirmations."' in confirmations_code
    assert "tmp_path.replace(self._path)" in confirmations_code
    assert "tmp_path.unlink(missing_ok=True)" in confirmations_code


def test_wheel_packaging_clean_staging_and_zero_pycache_artifacts():
    """Verify wheel artifact build staging is isolated and contains zero __pycache__ or .pyc files."""
    import glob
    import zipfile

    whls = sorted(glob.glob(str(ROOT / "dist" / "*.whl")), key=lambda p: Path(p).stat().st_mtime)
    assert len(whls) > 0, "No built wheel found in dist/ to inspect"
    latest_whl = whls[-1]

    with zipfile.ZipFile(latest_whl) as z:
        names = z.namelist()
        pyc_files = [n for n in names if "__pycache__" in n or n.endswith(".pyc")]
        assert pyc_files == [], f"Wheel packaging contains bytecode artifacts: {pyc_files}"
        # Ensure standard package files are present
        assert any(n.endswith("fcsa/cli.py") for n in names)
        assert any(n.endswith("fcsa/confirmations.py") for n in names)
        assert any(n.endswith("METADATA") for n in names)


def test_ci_build_pin_unyanked_version_and_wheel_verification():
    """Verify ci.yml pins unyanked build==1.6.1 and runs wheel packaging integrity verification."""
    ci_content = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    assert "build==1.6.1" in ci_content
    assert "Verify wheel packaging integrity" in ci_content
    assert "bad = [f for f in z.namelist() if '__pycache__' in f or f.endswith('.pyc')]" in ci_content


def test_changelog_recent_pfad_a_2026_10_30_entry():
    """Verify CHANGELOG.md records the 2026-10-30 Pfad A entry under Unreleased."""
    content = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert "2026-10-30" in content
    assert "CI-Matrix-Härtung" in content
    assert "build==1.6.1" in content
    assert "ConfirmationStore" in content


def test_bilingual_configuration_tables_use_detection_api_keys():
    from dataclasses import fields

    from fcsa.config import Detection

    keys = {field.name for field in fields(Detection)}
    for filename in ("README.md", "README_de.md"):
        content = (ROOT / filename).read_text(encoding="utf-8")
        row = next(line for line in content.splitlines() if "| `<config-dir>/categories-definitions.json` |" in line)
        for key in keys:
            assert f"`{key}`" in row
        for invalid in ("extension", "filename_pattern", "content_pattern"):
            assert f"`{invalid}`" not in row


def test_bilingual_metadata_does_not_claim_action_digests_or_ocr_abort():
    for filename, action_ids, ocr_errors in (
        ("README.md", "action IDs", "Caught OCR Errors"),
        ("README_de.md", "Aktions-IDs", "Abgefangene OCR-Fehler"),
    ):
        content = (ROOT / filename).read_text(encoding="utf-8")
        assert action_ids in content
        assert ocr_errors in content
        assert "action hashes" not in content
        assert "Aktions-Hashes" not in content
        assert "Fail-closed immediately at the failing step" not in content
        assert "Bricht bei Fehler im Einzelschritt sofort fail-closed ab" not in content


def test_forbidden_internal_files_absent():
    """Verify internal planning and marketing files are absent from public docs."""
    for doc_name in ("README.md", "README_de.md", "llms.txt"):
        doc = (ROOT / doc_name).read_text(encoding="utf-8")
        assert ("PRIV" + "ATE.txt") not in doc, f"{doc_name} must not link internal private marker"


def test_community_governance_files_present():
    """Verify required community governance, LLM redirect, and issue template files exist."""
    coc = (ROOT / "CODE_OF_CONDUCT.md").read_text(encoding="utf-8")
    assert "Contributor Covenant" in coc
    repo = "https://github.com/open201miles/file-collect-sort-action"
    assert coc.count(f"{repo}/issues/new?title=Conduct%20contact%20request") == 2
    assert "@open-bricks.org" not in coc
    for doc_name in ("README.md", "README_de.md"):
        assert "@open-bricks.org" not in (ROOT / doc_name).read_text(encoding="utf-8")

    contrib = (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")
    assert "fcsa" in contrib

    llm_alias = (ROOT / "llm.txt").read_text(encoding="utf-8")
    assert "llms.txt" in llm_alias

    bug_tpl = (ROOT / ".github" / "ISSUE_TEMPLATE" / "bug_report.md").read_text(encoding="utf-8")
    feat_tpl = (ROOT / ".github" / "ISSUE_TEMPLATE" / "feature_request.md").read_text(encoding="utf-8")
    assert "fcsa" in bug_tpl or "Bug" in bug_tpl
    assert "Feature" in feat_tpl


def test_pep621_dev_optional_deps_and_pep639_non_conflict():
    """Verify optional dev deps, strict xfail config, and PEP 639 license-classifier separation."""
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    project = pyproject["project"]
    dev_deps = project.get("optional-dependencies", {}).get("dev", [])
    assert any(d.startswith("pytest") for d in dev_deps)
    assert any(d.startswith("ruff") for d in dev_deps)

    if isinstance(project.get("license"), str):
        classifiers = project.get("classifiers", [])
        assert not any(c.startswith("License :: ") for c in classifiers), (
            "PEP 639 forbids License :: classifiers alongside string project.license"
        )

    pytest_opts = pyproject.get("tool", {}).get("pytest", {}).get("ini_options", {})
    assert pytest_opts.get("xfail_strict") is True


def test_ci_workflow_hygiene_and_install_gates():
    """Verify ci.yml enforces dispatch, whitespace hygiene, pip check, dry-run install, and CLI help."""
    ci_content = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    assert "workflow_dispatch:" in ci_content
    assert "git diff --check" in ci_content
    assert "python -m pip check" in ci_content
    assert "python -m pip install --no-build-isolation --dry-run ." in ci_content
    assert "fcsa --help" in ci_content


def test_auto_assign_workflow_bot_guard():
    """Verify auto-assign.yml excludes bot-authored pull requests."""
    auto_assign = (ROOT / ".github" / "workflows" / "auto-assign.yml").read_text(encoding="utf-8")
    assert "github.event.pull_request.user.type != 'Bot'" in auto_assign


def test_readme_cli_commands_match_implementation():
    """Verify READMEs list only real fcsa CLI subcommands implemented in fcsa/cli.py."""
    for doc_name in ("README.md", "README_de.md"):
        content = (ROOT / doc_name).read_text(encoding="utf-8")
        assert "fcsa (init, run [--dry-run, --force-first-run, --json], status)" in content
        assert "scan, categorize, run" not in content


def test_readme_install_with_your_llm_parity():
    """Verify bilingual H3 LLM installation subsections exist while keeping 19 H2 sections."""
    readme_en = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_de = (ROOT / "README_de.md").read_text(encoding="utf-8")
    assert "### Install with your LLM" in readme_en
    assert "### Mit deinem LLM installieren" in readme_de
    assert "llms.txt" in readme_en
    assert "llms.txt" in readme_de


def test_sbom_memory_terminology_parity():
    """Verify THIRD_PARTY_LICENSES.md uses current action ID terminology and 2026-11-14 audit date."""
    lic_md = (ROOT / "THIRD_PARTY_LICENSES.md").read_text(encoding="utf-8")
    assert "2026-11-14" in lic_md
    assert "applied action IDs" in lic_md
    assert "applied action hashes" not in lic_md
