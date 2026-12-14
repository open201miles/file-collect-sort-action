<img src="assets/banner.svg" width="100%" alt="file-collect-sort-action Animierter Banner">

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

> **LLM-Ready:** maschinenlesbarer Kontext in [`llms.txt`](llms.txt).

Ein konfigurationsgetriebener Agent, der Ordner scannt, Dateien gegen
deklarierte Erkennungs-Schablonen kategorisiert und eine gestufte Abfolge von
Aktionen anwendet: Duplikatprüfung, Verschieben, Kopieren, Löschen,
OCR-/Textextraktion und Informationsplatzierung. Nichts läuft versehentlich
auf einem echten Ordner — jeder Scan-Pfad, Zielpfad und jede destruktive
Aktion ist explizite Konfiguration, und ein Scharfbetrieb verweigert die
Ausführung, solange kein bestätigter Dry-Run für diesen Pfad vorliegt.

---

## Schnellnavigation

1. [✨ Kernmerkmale & Philosophie](#kernmerkmale--philosophie)
2. [🎯 Zielgruppen & Auffindbarkeit](#zielgruppen--auffindbarkeit)
3. [⚖️ Vergleichsmatrix gegenüber Alternativen](#vergleichsmatrix-gegenueber-alternativen)
4. [🏗️ Systemarchitektur-Fluss](#systemarchitektur-fluss)
5. [🔄 End-to-End Aufgaben- & Sicherheits-Lebenszyklus](#end-to-end-aufgaben--sicherheits-lebenszyklus)
6. [🛡️ Governance- & Laufzeit-Invarianten](#governance--laufzeit-invarianten)
7. [💡 Warum es das gibt (Wiederverwendung vs. Neubau)](#warum-es-das-gibt-und-was-wiederverwendet-wird)
8. [🔒 Sicherheitsmodell](#sicherheitsmodell)
9. [📁 Die drei Konfigurationsdateien & das Verarbeitungsgedächtnis](#die-drei-konfigurationsdateien--das-verarbeitungsgedaechtnis)
10. [⚡ Stepping-Semantik (Sequentiell vs. Mengenmodus)](#stepping-semantik-exakt-wie-spezifiziert)
11. [🚀 Schnellstart](#schnellstart)
12. [🤖 JSON-Laufberichte](#json-laufberichte)
13. [🧪 Tests & Qualitätssicherung](#tests)
14. [🌐 Geschwister-Ökosystem & Partner-Module](#geschwister-oekosystem--partner-module)
15. [📊 Status & Einsatzbereitschaft](#status)
16. [📄 Drittanbieter-Lizenzen & Transparenz](#drittanbieter-lizenzen--transparenz)
17. [🔐 Sicherheitsrichtlinie & Schwachstellen-Meldung](#sicherheitsrichtlinie--schwachstellen-meldung)
18. [📜 Gesetzlicher Hinweis (§ 521 BGB) & Lizenz](#gesetzlicher-hinweis--lizenz)

---

<a id="sec-01"></a><a id="kernmerkmale--philosophie"></a><a id="highlights--core-philosophy"></a>
## Kernmerkmale & Philosophie

- 🎯 **Konfigurationsgesteuerte Datei-Triage**: Scannt Ordner, gleicht deklarierte Erkennungsschablonen ab (Dateiendungen, Dateinamen-Muster, Inhaltssignaturen) und führt flexible Aktionsketten ohne fest codierte Pfade aus.
- 🛡️ **Verbindliches Dry-Run-Sicherheitsgatter**: Verhindert unbeabsichtigte Dateiveränderungen. Scharfbetrieb (`fcsa run`) schlägt fail-closed fehl, bis ein erfolgreicher Dry-Run für exakt diesen Pfad protokolliert wurde.
- 🔑 **Kryptographischer Einstellungsabdruck (`fcsa.fingerprint`)**: Berechnet einen kombinierten SHA-256 Hash aus `config.json`, `categories-definitions.json` und `action-rules.json`. Jede Anpassung reaktiviert die Schutzsperre automatisch.
- 🗑️ **Fail-Closed Doppelt Gesichertes Löschen**: Zu löschende Dateien werden standardmäßig zerstörungsfrei in den `trash_dir` verschoben; permanentes Unlinken verlangt die explizite Freigabe in zwei voneinander unabhängigen Konfigurationsdateien.
- 🧠 **Verarbeitungsgedächtnis je Ordner (`processing-csa.json`)**: Protokolliert erkannte Dateien, angewandte Aktions-IDs und Zeitstempel direkt im Zielordner für garantierte Idempotenz und Replay-Sicherheit.
- ⚡ **Präzise Stepping-Semantik**: Unterstützt deterministische sequentielle Abarbeitung (`default_stepping: true`, inklusive bewusster Mehrfachausführung) oder Mengenreduktion (`default_stepping: false`).
- 🔌 **Keine Fremdabhängigkeiten & Modulare Erweiterbarkeit**: 100% Python-Standardbibliothek im Kern. Optionale OCR-Textextraktion lässt sich nahtlos an `fc_ocr`, Tesseract oder Agenten-Tools anbinden.

---

<a id="sec-02"></a><a id="zielgruppen--auffindbarkeit"></a><a id="target-personas--discoverability"></a>
## Zielgruppen & Auffindbarkeit

| Zielgruppe / Persona | Profil & Technologie-Stack | Typische Hürde & Schmerzpunkt | Lösung durch `fcsa` |
|:---|:---|:---|:---|
| **[PERSONA-01] Autonome KI-Agenten-Entwickler** | Entwicklung autonomer Ingestions-Pipelines und Agenten-Schwärme (BACH, USMC, LangChain, AutoGen). | Unkontrollierte Datei-Mutationen, Race Conditions beim Verschieben, Endlosschleifen bei Re-Scans und fehlende Idempotenz. | Deklarative Erkennungsschablonen, kryptographischer Einstellungsabdruck (`fcsa.fingerprint`), Verarbeitungsgedächtnis (`processing-csa.json`) und deterministische Aktionsketten. |
| **[PERSONA-02] Local-First Datenschutz-Verfechter** | Strukturierung hochsensibler privater Daten (Finanzunterlagen, Patientendaten, Verträge, Notizen). | Kommerzielle Tools und Cloud-Dienste leiten Metadaten unbemerkt an Server weiter oder erzwingen Cloud-Telemetrie. | 100% Zero-Egress Standardbibliothek-Kern, keine Netzwerk-Sockets, unprivilegierter User-Modus (`RunAsInvoker`) und volle Datenhoheit. |
| **[PERSONA-03] Systemadministratoren & Power-User** | Automatisierte Organisation von `Downloads/`, `Inbox/` und gemeinsamen Netzwerkfreigaben. | Fragile Shell-/Batch-Skripte ohne Vorschau-Absicherung überschreiben Dateien stillschweigend oder löschen Daten unwiderruflich. | Verbindliches Dry-Run-Sicherheitsgatter (`fcsa run` erfordert bestätigten Probelauf), SHA-256 Duplikaterkennung und sichere Papierkorb-Ablage (`trash_dir`). |
| **[PERSONA-04] Compliance-, Sicherheits- & Governance-Verantwortliche** | Durchsetzung strenger Governance-Vorgaben und Verzeichnisgrenzen in regulierten Umgebungen. | Skripte brechen aus zugewiesenen Verzeichnissen aus, löschen Schutzbereiche oder verändern Bestände ohne Prüfprotokoll. | Strikte Positivliste (`scan_paths`), automatische Abweisung sensibler Pfade (`.PRIVAT`, `CREDENTIALS`) und kryptographische Auditierbarkeit. |

**Relevante Suchbegriffe & Themen-Tags:** `file-organizer`, `file-triage`, `sorting-agent`, `config-driven`, `local-first`, `zero-egress`, `dry-run`, `safety-gate`, `sha256-deduplication`, `declarative-pipeline`, `automation`, `developer-tools`, `python`, `cli`, `fail-closed`, `batch-processing`, `desktop-automation`, `open201miles`, `open-bricks`, `privacy-first`.

---

<a id="sec-03"></a><a id="vergleichsmatrix-gegenueber-alternativen"></a><a id="comparative-matrix-vs-alternatives"></a>
## Vergleichsmatrix gegenüber Alternativen

| Architektur- & Invarianten-Kriterium | `fcsa` (`file-collect-sort-action`) | Ad-hoc Python-/Shell-Skripte | Hazel (macOS) | DropIt / FileJuggler (Windows) | Cloud-Automatisierung (Zapier / Make) |
|:---|:---|:---|:---|:---|:---|
| **INV-LOCAL-01: Zero-Egress & Datenschutz** | **100% Offline / Local-First (0 Sockets)** | Variabel / Undefiniert | Lokal (proprietär) | Lokal (proprietär) | Unsicher (Cloud-Egress aller Daten) |
| **INV-SEC-02: Non-Elevation & User-Modus** | **Unprivilegiert (`RunAsInvoker`)** | Variabel / Skriptebene | Standard-Benutzer | Standard-Benutzer | Cloud Multi-Tenant Worker |
| **INV-GATE-03: Verbindliches Dry-Run-Gatter** | **Erzwungen (Kryptographisch reaktiviert)**| Fehlt (führt direkt scharf aus) | Nur manuelle Regel-Vorschau | Eingeschränkte Vorschau | Fehlt |
| **INV-FPT-04: Einstellungsabdruck (SHA-256)** | **Ja (`fcsa.fingerprint`)** | Fehlt (stille Abweichungen) | Fehlt | Fehlt | Fehlt |
| **INV-DEL-05: Fail-Closed Doppeltes Löschgatter** | **Ja (Standardablage in `trash_dir`)** | Nein (`os.remove` löscht sofort) | Papierkorb | Papierkorb / Hard delete | Endgültiges Löschen |
| **INV-PTH-06: Strikter Pfad-Positivlisten-Schutz** | **Strikte Positivliste + Sensitiv-Sperren** | Fehlt (beliebige Schreibzugriffe) | Verzeichnisbezogene GUI | Verzeichnisbezogene GUI | Zugriffsbeschränkte Cloud-Drives |
| **INV-MEM-07: Verarbeitungsgedächtnis je Ordner** | **Ja (`processing-csa.json`)** | Fehlt (Zustandslosigkeit) | Intransparente SQLite-DB | Anwendungs-Logfile | Cloud-Verlaufsprotokoll |
| **INV-STP-08: Konfigurierbare Stepping-Semantik** | **Geordnete Sequenz vs. Mengen-Modus** | Prozedurale Skriptlogik | Einzeldurchlauf-Regeln | Einzeldurchlauf-Regeln | Lineare Graph-Aktionen |
| **INV-LLM-09: Headless & Agent-Ready Kontext** | **Ja (CLI, JSON-Schema, `llms.txt`)** | Nur Skriptebene | Nein (reine GUI-Anwendung) | Nein (reine GUI-Anwendung) | Nur Webhook-getrieben |
| **INV-SLA-10: Sicherheits-SLA & Multi-OS CI** | **48h Reaktions-SLA & Multi-OS CI** | Fehlt | Herstellersupport | Sporadisch / Inaktiv | Enterprise-SLA-Klasse |

---

<a id="sec-04"></a><a id="systemarchitektur-fluss"></a><a id="system-architecture-flow"></a>
## Systemarchitektur-Fluss

### Vier-Sichten-Architekturtopologie

```
+=======================================================================================+
| SICHT 1: CLI-LAUFZEITEN, CI-WORKFLOWS & AUTOMATISIERUNGS-EINSTIEGSPUNKTE               |
+=======================================================================================+
|  - CLI-Schnittstelle: fcsa (init, run [--dry-run, --force-first-run, --json], status) |
|  - GitHub Actions CI (ci.yml, stale.yml, welcome.yml, auto-assign.yml, label-sync.yml)|
|  - Entwickler- & Integrations-Befehle (python -m fcsa.cli, pip install -e .)          |
+-------------------------------------------+-------------------------------------------+
                                            |
                                            v
+=======================================================================================+
| SICHT 2: FCSA-TRIAGE-KERN & PIPELINE-ORCHESTRIERUNG                                   |
+=======================================================================================+
|  - Inkrementeller Scanner: fcsa.scanner (Ordner-Traversierung, mtime/Dateigrößen)    |
|  - Multi-Gatter-Kategorisierer: fcsa.categorizer (Endungen, Namens-Regex, Signaturen) |
|  - Stepping-Dispatcher: fcsa.actions (geordnete Sequenz vs. Mengen-Modus)            |
|  - Kryptographischer Einstellungs-Hash: fcsa.fingerprint (SHA-256 Einstellungs-Drift) |
|  - Kollisions- & Duplikaterkennung: fcsa.duplicates (SHA-256 Inhalts-Hash, Rename/Skip)|
|  - Modulare OCR-Backend-Brücke: fcsa.ocr (optionale CLI-/Tool-Aufrufe)                |
+-------------------------------------------+-------------------------------------------+
                                            |
                                            v
+=======================================================================================+
| SICHT 3: LAUFZEIT-PERSISTENZ, DEKLARATIVE KONFIGURATIONEN & AUDIT-REGISTER            |
+=======================================================================================+
|  - Deklarative Konfigurations-Triade: config.json, categories-definitions.json, etc. |
|  - Verarbeitungsgedächtnis: processing-csa.json (idempotente Aktions-IDs im Ordner)|
|  - Freigaberegister: dry_run_confirmations.json (kryptographisches Dry-Run-Gatter)    |
|  - Maschinenlesbare Quittungen: fcsa.run-report.v1 JSON-Schema (Laufberichte)         |
|  - Level 1 SBOM Text-Begleitdatei (THIRD_PARTY_LICENSES.txt Stand 2026-11-14)        |
+-------------------------------------------+-------------------------------------------+
                                            |
                                            v
+=======================================================================================+
| SICHT 4: LOCAL-FIRST DATENSCHUTZ, FAIL-CLOSED SICHERHEIT & GOVERNANCE-INVARIANTEN      |
+=======================================================================================+
|  - 100% Local-First / Zero-Egress Netzwerk-Isolation (INV-LOCAL-01, 0 Sockets)        |
|  - Unprivilegierte RunAsInvoker Ausführung ohne Admin-Rechte (INV-SEC-02)             |
|  - Verbindliches kryptographisch reaktiviertes Dry-Run-Sicherheitsgatter (INV-GATE-03) |
|  - Fail-Closed doppelt gesichertes Löschen mit Papierkorb-Default (INV-DEL-05)        |
|  - Strikte Pfad-Positivliste & Abweisung sensibler Verzeichnisse (INV-PTH-06)         |
|  - Gesetzlicher Hinweis § 521 BGB Gefälligkeitsrecht & 48h Sicherheits-SLA (INV-SLA-10)|
+=======================================================================================+
```

```mermaid
flowchart TD
    subgraph Intake ["Ordner- & Konfigurations-Einlesung"]
        CFG["config.json<br/>(scan_paths, Positivlisten)"] --> FP["fcsa.fingerprint<br/>SHA-256 Einstellungsabdruck"]
        CAT["categories-definitions.json<br/>(Schablonen & Stepping)"] --> FP
        ACT["action-rules.json<br/>(Parameter & Ziele)"] --> FP
        SCAN_DIR["Ziel-Scan-Verzeichnis"] --> SCN["fcsa.scanner<br/>Inkrementeller Scanner"]
    end

    subgraph Gate ["Sicherheits- & Freigabegatter"]
        FP --> CHK{"Einstellungsabdruck<br/>übereinstimmend?"}
        CHK -->|Abweichung erkannt| REARM["Sicherheitsgatter sperren<br/>(Freigabe ungültig)"]
        CHK -->|Gültig| CONF{"Dry-Run<br/>bestätigt?"}
        CONF -->|Nein| FAIL["ABBRUCH (Fail-Closed)<br/>Dry-Run erforderlich"]
        CONF -->|Ja / Bestätigt| RUN["Freigabe an Pipeline"]
    end

    subgraph Pipeline ["Kategorisierung & Stepping-Pipeline"]
        SCN --> CTG["fcsa.categorizer<br/>Schablonen-Matcher"]
        CTG --> STP["fcsa.actions<br/>Stepping-Dispatcher"]
        STP -->|default_stepping: true| SEQ["Geordnete Sequenz-Ausführung<br/>(Duplikate erhalten)"]
        STP -->|default_stepping: false| SET["Mengen-Modus (dedupliziert)"]
    end

    subgraph Handlers ["Aktions-Handler & Mutatoren"]
        SEQ --> HND["Aktions-Handler"]
        SET --> HND
        HND --> DUP["duplicate_check<br/>SHA-256 Hashing"]
        HND --> MOV["move / copy<br/>Ziel-Verschiebung"]
        HND --> DEL{"delete<br/>Hartes Löschen erlaubt?"}
        DEL -->|Nein / Standard| TRASH["trash_dir<br/>Sichere Papierkorb-Ablage"]
        DEL -->|Doppelt bestätigt Ja| UNLINK["Endgültiges Löschen"]
        HND --> OCR["ocr_extract<br/>Pluggable Backend / fc_ocr"]
        HND --> PLC["place_information<br/>Sidecar / Gedächtnis / Dateiname"]
    end

    subgraph Storage ["Verarbeitungszustand & Hauptbuch"]
        HND --> MEM["processing-csa.json<br/>Verarbeitungsgedächtnis je Ordner"]
        CONF -.->|Dry-Run Protokoll| DRF["dry_run_confirmations.json<br/>state_dir (Sichere Ablage)"]
    end
```

---

<a id="sec-05"></a><a id="end-to-end-aufgaben--sicherheits-lebenszyklus"></a><a id="end-to-end-task--safety-lifecycle"></a>
## End-to-End Aufgaben- & Sicherheits-Lebenszyklus

```mermaid
sequenceDiagram
    autonumber
    actor Operator as Operator / Agent
    participant CLI as fcsa CLI (run/status)
    participant Gate as Sicherheitsgatter & Fingerprint
    participant Scanner as fcsa.scanner
    participant Cat as fcsa.categorizer
    participant Actions as Aktions-Stepper
    participant FS as Lokales Dateisystem & Papierkorb
    participant Mem as processing-csa.json

    Operator->>CLI: fcsa run --config-dir <dir> [--dry-run]
    CLI->>Gate: Einstellungsabdruck & Freigabezustand auswerten
    alt Dry-Run-Modus (--dry-run)
        Gate-->>CLI: Vorschau erlaubt (Keine Dateisystem-Seiteneffekte)
        CLI->>Scanner: Zielverzeichnis scannen (mtime, Größe, neue Dateien)
        Scanner-->>CLI: Erkannte Kandidatendateien
        CLI->>Cat: Schablonen abgleichen & Aktionen planen
        Cat-->>CLI: Geplanter Aktionsablauf
        CLI->>FS: dry_run_confirmation in state_dir schreiben
        CLI-->>Operator: Geplante Aktionen anzeigen (Zielordner 100% unberührt)
    else Scharfbetrieb (Unbestätigt / Drift erkannt)
        Gate-->>CLI: Gatter gesperrt / Freigabe fehlt
        CLI-->>Operator: Fehler: DryRunRequired (Fail-Closed Sicherheit)
    else Scharfbetrieb (Bestätigtes Gatter)
        Gate-->>CLI: Gatter freigegeben (Freigabe gültig)
        CLI->>Scanner: Zielverzeichnis scannen & processing-csa.json lesen
        Scanner-->>CLI: Unverarbeitete / geänderte Dateien
        loop Für jede passende Datei
            CLI->>Cat: Nach Endung, Dateinamenmuster und Inhalt kategorisieren
            Cat-->>Actions: Ermittelte Kategorie & geordnete Aktionspipeline
            loop Für jeden Aktionsschritt
                Actions->>FS: Sichere Mutation anwenden (Kopieren / Verschieben / Papierkorb)
                FS-->>Actions: Mutationsbestätigung & Prüfsumme/Metadaten
            end
            Actions->>Mem: Dateistatus, ausgeführte Aktionen und Fingerprint eintragen
        end
        Mem->>FS: processing-csa.json atomar in Scan-Ordner schreiben
        CLI-->>Operator: Ausführung abgeschlossen (100% deterministisch & sicher)
    end
```

---

<a id="sec-06"></a><a id="governance--laufzeit-invarianten"></a><a id="governance--runtime-invariants"></a>
## Governance- & Laufzeit-Invarianten

| Invarianten-ID | Name / Schutzfunktion | Durchsetzungs-Ebene & Mechanismus | Architektur-Garantie & Ausfallverhalten |
|:---|:---|:---|:---|
| `INV-LOCAL-01` | **100% Local-First & Zero-Egress** | Architektonisch / Zero Network Sockets | Der Kern importiert keine Netzwerkbibliotheken und öffnet keine Sockets. Scans, Hashes und Dateioperationen verlassen niemals das lokale Gerät. |
| `INV-SEC-02` | **Unprivilegierter Modus (RunAsInvoker)** | Betriebssystem / Prozess-Sicherheit | Läuft vollständig mit normalen Benutzerrechten ohne Administrator- oder Root-Rechte, um das Least-Privilege-Prinzip sicherzustellen. |
| `INV-GATE-03` | **Verbindliches Dry-Run-Gatter** | Kryptographische Statusprüfung (`fcsa.confirmations`) | Verweigert Scharfbetrieb (`fcsa run`), solange kein vorheriger Probelauf für exakt diesen Pfad und Einstellungs-Hash protokolliert wurde. |
| `INV-FPT-04` | **Kryptographischer Einstellungsabdruck** | SHA-256 Digest (`fcsa.fingerprint`) | Serialisiert die 3 Konfigurationsdateien. Jede Änderung entwertet vorherige Freigaben sofort und reaktiviert die Dry-Run-Pflicht. |
| `INV-DEL-05` | **Fail-Closed Doppeltes Löschgatter** | Boolesche Konjunktionsprüfung (`fcsa.trash`) | Standardmäßige Verschiebung in `trash_dir`. Endgültiges Löschen verlangt explizite Freigabe in *beiden* Konfigurationsdateien. |
| `INV-PTH-06` | **Strikte Positivliste & Sensitiv-Schutz** | Pfad-Traversal- & Lexikalischer Scanner (`fcsa.config`) | Scannt nur explizit deklarierte Pfade. Blockiert Pfade mit `.PRIVAT`, `CREDENTIALS` oder Rekursionen mit `state_dir`/`trash_dir`. |
| `INV-MEM-07` | **Verarbeitungsgedächtnis je Ordner** | JSON-Hauptbuch (`processing-csa.json`) | Gewährleistet Idempotenz durch Protokollierung von Kategorien, Aktions-IDs und Zeitstempeln im Zielordner. |
| `INV-STP-08` | **Konfigurierbare Stepping-Semantik** | Pipeline-Dispatcher (`fcsa.actions`) | Unterstützt deterministische geordnete Sequenzausführung (`default_stepping: true`, Duplikate bleiben erhalten) oder Mengenmodus (`false`). |
| `INV-LLM-09` | **Zweisprachige Parität & LLM-Ready Kontext** | Dokumentationsarchitektur (`llms.txt`) | Vollständige strukturelle Parität zwischen Englisch (`README.md`) und Deutsch (`README_de.md`), ergänzt durch maschinenlesbares `llms.txt`. |
| `INV-SLA-10` | **48h Reaktions- & 5-Tage Triage-SLA** | Sicherheitsrichtlinie (`SECURITY.md`) | GitHub-Meldeformular plus detailfreies Ausweich-Issue (kein Postfach), mit Bemühenszielen von 48 Stunden Reaktion und 5 Werktagen Triage. |

---

<a id="sec-07"></a><a id="warum-es-das-gibt-und-was-wiederverwendet-wird"></a><a id="why-this-exists-and-what-it-reuses-instead-of-rebuilding"></a>
## Warum es das gibt (Wiederverwendung vs. Neubau)

Die Aufgabe von fcsa — „einen Ordner überwachen, erkennen was eine Datei
ist, sie nach einer Regel bearbeiten" — überschneidet sich mit mehreren
bestehenden Komponenten in diesem Ökosystem. Vor dem Bau wurde jede geprüft:

| Kandidat | Urteil |
|---|---|
| `gardener` Beobachtungs-Engine | Muster wiederverwendet, nicht den Code: Das mtime/Offset-Inkrementell-Scan-Prinzip ist genau das, was `fcsa.scanner` implementiert. Doch gardener indiziert Texte in eine Such-DB — es verschiebt/kopiert/löscht keine Dateien, also gab es keinen importierbaren Code. |
| `work-autonomous` Schutzwächter | Muster wiederverwendet: Die Idee „Fingerprint = Situation + Einstellungen" stand Pate für den Einstellungsabdruck (`fcsa.fingerprint`). Kein gemeinsamer Code (anderer Aufgabenbereich). |
| `filecommander` (`fc_detect_duplicates`, `fc_ocr`, `fc_checksum`) | Nicht als feste Abhängigkeit übernommen: Der fcsa-Kern muss eigenständig bleiben (auch ohne MCP-Server lauffähig). Duplikat-Hashing ist daher eine schlanke Standardbibliotheks-Lösung (`fcsa.duplicates`), und OCR ist ein ansteckbares Backend (`fcsa.ocr`), das ein *Agent* bei Bedarf an `fc_ocr` anbinden kann. |
| `dokument-ingest` Fähigkeit | Passt nicht: Sie beantwortet „wie lese ich den Inhalt dieses Dokuments", fcsa beantwortet „in welchen Ordner gehört diese Datei und was passiert mit ihr" — orthogonale Aufgaben. Ihre Backend-Auswahl kann in `ocr_extract` ähnlich wie `fc_ocr` eingehängt werden. |
| `n8n-workflow-manager`, `KnowledgeDigest`, Werkzeuge des doc-handler-bundle (`report-forge`, `worksheet-generator`, `anonymizer`, `llm-note`) | Passen nicht: Keines davon deklariert eine konfigurationsgetriebene Scan→Kategorisier→Aktions-Pipeline über beliebige Ordner; es sind nachgelagerte Erzeugungs-/Indizierungs-/Pseudonymisierungs-Tools. |
| MailProcessor / UniversalDocsGrabber | Desktop-Geschwisterprodukte (speziell auf E-Mail-Sortierung ausgelegt), keine gemeinsam nutzbare Bibliothek. Das *Konzept* (Eingangsdateien nach Regeln sortieren) ist die engste Vorlage, aber ohne wiederverwendbaren Quellcode. |

Ergebnis: Kein bestehendes Modul bot bisher „generische, konfigurationsgesteuerte
Scan- + Kategorisier- + gestufte Aktions-Pipeline mit Verarbeitungsgedächtnis
und Einstellungsabdruck" — dies ist ein echter Neuzugang, der sich auf
bewährte Architekturmuster stützt.

---

<a id="sec-08"></a><a id="sicherheitsmodell"></a><a id="safety-model"></a>
## Sicherheitsmodell

- **Dry-Run ist vor dem ersten Scharfbetrieb verpflichtend** (je Scan-Pfad). `fcsa run`
  (ohne `--dry-run`) verweigert die Arbeit mit einer eindeutigen Fehlermeldung,
  bis ein Probelauf für exakt diesen Pfad protokolliert wurde — `--force-first-run`
  dient als bewusste, manuelle Übersteuerung.
- **Eine Einstellungsänderung sperrt das Sicherheitsgatter erneut.** Die
  Dry-Run-Bestätigung ist an den zum Ausführungszeitpunkt gültigen
  Einstellungsabdruck gekoppelt. Wird `config.json`, `categories-definitions.json`
  oder `action-rules.json` editiert, verlangt der nächste Scharfbetrieb zwingend
  einen erneuten Dry-Run.
- **Löschen ist fail-closed.** `delete` verschiebt die Datei grundsätzlich
  zerstörungsfrei in den konfigurierten `trash_dir`, es sei denn, *sowohl*
  `action-rules.json` (`delete.hard_delete: true`) *als auch* `config.json`
  (`allow_hard_delete: true`) stimmen überein — ein einzelner versehentlicher
  Schalter in nur einer Datei kann niemals eine endgültige Löschung auslösen.
- **Keine Aktionen außerhalb freigegebener Verzeichnisse.** `scan_paths` ist eine
  strikte Positivliste; das Scannen anderer Pfade löst `PathNotAllowedError` aus.
  Konfigurationspfade mit `.PRIVAT` oder `CREDENTIALS` werden defensiv bereits
  beim Laden abgewiesen.
- **Keine automatische Aktivierung auf echten Ordnern.** `fcsa init` erzeugt
  ausschließlich Beispielpfade auf einen frischen `inbox/`-Ordner im
  Konfigurationsverzeichnis. Das Zuweisen echter Arbeitsordner erfordert stets
  einen bewussten, manuellen Eingriff in `config.json`.
- **Dry-Run belässt den Scan-Ordner bytegenau unberührt.** Es werden keine
  Dateien bewegt, kopiert oder gelöscht. Es wird kein OCR-Backend aufgerufen
  (nicht einmal zur Test-Vorschau), und das Verarbeitungsgedächtnis
  `processing-csa.json` wird niemals während eines Dry-Runs erzeugt. Die
  einzige Schreibaktion eines Dry-Runs ist das Bestätigungsprotokoll selbst,
  und dieses wird ausschließlich im `state_dir` von fcsa hinterlegt.

---

<a id="sec-09"></a><a id="die-drei-konfigurationsdateien--das-verarbeitungsgedaechtnis"></a><a id="the-three-config-files--the-processing-memory"></a>
## Die drei Konfigurationsdateien & das Verarbeitungsgedächtnis

```
<config-dir>/
  config.json                    # scan_paths, Format-Ein-/Ausschlüsse, Duplikatregeln, Schutzschalter
  categories-definitions.json    # Erkennungsschablonen, Prüfungen/Gatter, default_target, default_actions + Stepping
  action-rules.json              # Aktionsparameter je Kategorie (Ziele, Duplikatmodus, Löschmodus, OCR-Backend, Platzierung)

<scan-path>/
  processing-csa.json            # WIRD IN JEDEN SCAN-ORDNER GESCHRIEBEN: bekannte Dateien, Kategorie,
                                 # ausgeführte Aktionen und jeweils gültiger Einstellungsabdruck
```

### Spezifikation der Konfigurations-Triade & des Ledgers

| Komponente | Pfad / Speicherort | Geltungsbereich & Zweck | Schutzsperren-Einfluss |
|:---|:---|:---|:---|
| **Umgebung & Sicherheit** | `<config-dir>/config.json` | Explizite `scan_paths`, Format-Positiv-/Negativlisten, Duplikatmodi (`skip`, `overwrite`, `rename`, `quarantine`), Fail-Closed Hauptschalter (`allow_hard_delete`). | Bestandteil des SHA-256-Abdrucks |
| **Kategorie-Schablonen** | `<config-dir>/categories-definitions.json` | Erkennungsregeln (`extensions`, `filename_patterns`, `content_patterns`), Fallback-Routing, `default_actions`-Aktionskette und `default_stepping`-Schalter. | Bestandteil des SHA-256-Abdrucks |
| **Aktions-Parameter** | `<config-dir>/action-rules.json` | Kategoriespezifische Aktionsparameter (Zielverzeichnisse, OCR-Befehle, Metadaten-Tags, doppelt gesichertes `delete.hard_delete`). | Bestandteil des SHA-256-Abdrucks |
| **Verarbeitungsgedächtnis** | `<scan-path>/processing-csa.json` | Ordner-lokales Laufzeitprotokoll: Dateigrößen, Zeitstempel (mtime), zugeordnete Kategorie, angewandte Aktions-IDs und Einstellungsabdruck. | Ordner-lokale Idempotenz |

---

<a id="sec-10"></a><a id="stepping-semantik-exakt-wie-spezifiziert"></a><a id="stepping-semantics-exact-as-specified"></a>
## Stepping-Semantik (Sequentiell vs. Mengenmodus)

`categories-definitions.json` → `default_actions` ist eine geordnete Liste von
Aktions-IDs; `default_stepping` steuert die Auswertung:

- `true` — Aktionen laufen **von links nach rechts exakt wie gelistet**. Eine
  doppelt gelistete Aktions-ID wird **zweimal** ausgeführt.
- `false` — Reihenfolge spielt keine Rolle; die Liste wird als Menge behandelt
  (Duplikate werden auf einen Durchlauf zusammengefasst).

Bekannte Aktions-IDs: `duplicate_check`, `move`, `copy`, `delete`, `ocr_extract`,
`place_information`.

### Stepping-Dispatcher-Architektur

```mermaid
flowchart TD
    subgraph Declaration ["Deklaration der Aktionskette"]
        DEC["default_actions: [duplicate_check, ocr_extract, place_information, duplicate_check, move]"]
    end

    subgraph Evaluation ["Auswertung im Stepping-Dispatcher"]
        DEC --> SW{"Modus default_stepping"}
    end

    subgraph OrderedBranch ["Sequentieller Modus (default_stepping: true)"]
        SW -->|"true (Sequentiell)"| S1["1. duplicate_check (Initiale Hash-Prüfung)"]
        S1 --> S2["2. ocr_extract (Textextraktion)"]
        S2 --> S3["3. place_information (Sidecar/Tag schreiben)"]
        S3 --> S4["4. duplicate_check (Zweitprüfung vor Verschieben)"]
        S4 --> S5["5. move (Verschieben in Zielverzeichnis)"]
    end

    subgraph SetBranch ["Mengenmodus mit Deduplizierung (default_stepping: false)"]
        SW -->|"false (Mengenmodus)"| U1["duplicate_check (Exakt einmal ausgeführt)"]
        U1 --> U2["ocr_extract (Exakt einmal ausgeführt)"]
        U2 --> U3["place_information (Exakt einmal ausgeführt)"]
        U3 --> U4["move (Exakt einmal ausgeführt)"]
    end
```

### Stepping-Modus Vergleichsmatrix

| Semantische Dimension | Sequentieller Modus (`default_stepping: true`) | Mengenmodus (`default_stepping: false`) |
|:---|:---|:---|
| **Ablauf-Reihenfolge** | Strikte Abarbeitung von links nach rechts | Erste Vorkommnis-Reihenfolge zur reproduzierbaren Protokollierung |
| **Doppelte Aktions-IDs** | Werden mehrfach ausgeführt (bewusste Mehrstufenprüfung) | Werden automatisch auf eine Einzelausführung reduziert |
| **Typischer Einsatzzweck** | Zweistufige Validierung (Vorprüfung vor OCR, Nachprüfung vor Move) | Standard-Aktionsbündel ohne Mehrfachdurchläufe |
| **Abgefangene OCR-Fehler** | Datei wird als fehlerhaft markiert; nachfolgende konfigurierte Aktionen können weiterlaufen | Datei wird als fehlerhaft markiert; nachfolgende konfigurierte Aktionen können weiterlaufen |

---

<a id="sec-11"></a><a id="schnellstart"></a><a id="quickstart"></a>
## Schnellstart

```powershell
pip install -e .
fcsa init C:\pfad\zu\config-dir
# C:\pfad\zu\config-dir\config.json anpassen -> scan_paths auf echte Ordner setzen
fcsa run --config-dir C:\pfad\zu\config-dir --dry-run
fcsa run --config-dir C:\pfad\zu\config-dir
fcsa status --config-dir C:\pfad\zu\config-dir
```

### 4-stufiger Betriebszyklus

| Schritt | Befehl | Operation & Sicherheits-Invariante | Erwartetes Ergebnis |
|:---:|:---|:---|:---|
| **1** | `fcsa init <config-dir>` | Initialisiert Konfigurationen mit Standard-Sicherheitsgrenzen; legt isolierte `inbox/` an. | Keine Dateimodifikation außerhalb von `<config-dir>`. |
| **2** | `fcsa run --config-dir <config-dir> --dry-run` | Scannt Verzeichnis, gleicht Schablonen ab, simuliert Aktionen ohne Dateieingriff. | Schreibt kryptographische Konfirmation in `state_dir`. |
| **3** | `fcsa run --config-dir <config-dir>` | Prüft Sicherheitsgatter; führt Aktionskette aus; schreibt `processing-csa.json`. | Deterministische lokale Datei-Triage abgeschlossen. |
| **4** | `fcsa status --config-dir <config-dir>` | Zeigt aktuellen Einstellungsabdruck, Anzahl bekannter Dateien, Dry-Run-Bestätigung und Veraltet-Markierungen. | Zusammenfassung auf der Konsole; Aktions-IDs je Datei stehen in `processing-csa.json`. |

### Mit deinem LLM installieren

Ein KI-Codierassistent kann `fcsa` direkt anhand des maschinenlesbaren Manifests [`llms.txt`](llms.txt) (bzw. [`llm.txt`](llm.txt)) einrichten und testen:

```bash
pip install -e ".[dev]"
python -m fcsa.cli --help
```

---

<a id="sec-12"></a><a id="json-laufberichte"></a><a id="json-run-reports"></a>
## JSON-Laufberichte

Automationsaufrufer können ein stabiles JSON-Dokument über stdout anfordern:

```powershell
fcsa run --config-dir C:\pfad\zu\config-dir --dry-run --json
```

Der Vertrag ist als `fcsa.run-report.v1` versioniert und formell in
[`fcsa/run_report.schema.json`](fcsa/run_report.schema.json) beschrieben.
Das Wurzeldokument enthält den gewählten `mode`, unveränderte `dry_run`- und
`force_first_run`-Flags, einen `results`-Eintrag pro Scan-Pfad und eine
numerische `summary`. Jede verarbeitete Datei weist ihre Kategorie, geplante
Schritte (`plan`), geordnetes `call_log` und `applied_actions` aus.

`--json` verändert nur den Ausgabekanal. Textmodus, Exit-Codes, das verbindliche
Dry-Run-Gatter, der `--force-first-run`-Schalter, das fail-closed Löschgatter
und die Pfad-Positivliste behalten ihr gewohntes Verhalten. Konfigurationsfehler
melden Exit-Code 2, Verarbeitungsfehler Exit-Code 1 und erfolgreiche Berichte
Exit-Code 0.

---

<a id="sec-13"></a><a id="tests"></a><a id="tests--qualitaetssicherung"></a>
## Tests & Qualitätssicherung

```powershell
python -m pytest -q
python -m ruff check .
```

129 Tests decken ab: inkrementelles Scannen (neu/unverändert/verändert/
gesperrt), Kategorisierung (Endung/Dateiname/Inhalt-Schablonen, Checks,
Fallback), Stepping-Semantik (inkl. Doppelausführung einer doppelt
gelisteten Aktion), den Einstellungsabdruck (Drift-Erkennung,
Dry-Run-Sperre wird bei Einstellungsänderung neu scharf), Duplikatauflösung
(skip/overwrite/rename/quarantine), das Dry-Run-Sicherheitsgatter,
fail-closed Löschen (Papierkorb vs. das doppelt gesicherte harte Löschen)
sowie OCR-Extraktion + Informationsplatzierung (Sidecar-Datei/
Verarbeitungsgedächtnis/Dateinamens-Tag) und automatisierte
Repository-Metadaten-/Vertragsvalidierung.

---

<a id="sec-14"></a><a id="geschwister-oekosystem--partner-module"></a><a id="sibling-ecosystem--partner-modules"></a>
## Geschwister-Ökosystem & Partner-Module

`file-collect-sort-action` ist Teil des `open201miles`-Ökosystems unter dem Dach von `open-bricks`. Es arbeitet nahtlos mit verwandten Modulen und Werkzeugen zusammen:

| Komponente / Schicht | Modul / Werkzeug | Rolle im Ökosystem |
|---|---|---|
| **Kern & Verträge** | `201miles-core` | Kernverträge, Fähigkeitsdeskriptoren und grundlegende Protokolle |
| **Orchestrierung & Zustand** | `clutch`, `coma` | Multi-Agenten-Zustandssicherung, Ausführungs-Snapshots, Kontextkompaktierung |
| **Wissen & Beobachtung** | `gardener` | Inkrementelle Dateiindizierung, Gedächtniskonsolidierung, SQLite-Volltextsuche |
| **Automatisierung & Zeitpläne** | `scheduler` | Lokale Cron-, Intervall- und autoritätsgepufferte Hintergrundausführung |
| **Steuerung & Governance** | `controlcenter-mcp` | Fähigkeits-Routing, Stack-Inspektion und Tool-Vermittlung |
| **Dateisystem & Operationen** | `filecommander-mcp` | Sichere Dateioperationen, Prüfsummenbildung und Desktop-Triage |
| **Code-Intelligenz** | `codecommander-mcp` | Strukturelle Code-Manipulation, Import-Diagnostik und AST-Analyse |
| **Ereigniserfassung** | `clatcher-mcp` | Echtzeit-Erfassung von Desktop- und Shell-Ereignissen, Zwischenablage-Triage |
| **Workflow-Automatisierung** | `n8n-manager-mcp` | Workflow-Lebenszyklusverwaltung, Sicherheits-Governance und API-Integration |
| **Agenten-Bootstrap** | `safe-start-for-codex` | Deterministische Laufzeitinitialisierung, Berechtigungsgatter, Lock-Checks |
| **Desktop-Arbeitsbereiche** | `DevCenter`, `CodeBox` | Interaktive Entwickler-Oberflächen, Pipeline-Monitoring und Werkzeuge |
| **Dachorganisation** | `open-bricks` | Open-Source-Standardbibliotheken, Werkzeugsammlungen und Desktop-Apps |

---

<a id="sec-15"></a><a id="status"></a><a id="status--einsatzbereitschaft"></a>
## Status & Einsatzbereitschaft

Development, erster Baudurchgang (Durchgang 1). Kernpipeline, CLI und
Sicherheitsgatter sind implementiert und ausschließlich gegen synthetische
Temp-Verzeichnis-Fixtures getestet — **kein echter Nutzerordner wurde
gescannt oder scharfgeschaltet**. Die Aktivierung auf echten Ordnern ist ein
bewusster nächster Schritt für den Nutzer nach Prüfung der Konfigurationen und Dry-Run-Vorschau.

---

<a id="sec-16"></a><a id="drittanbieter-lizenzen--transparenz"></a><a id="third-party-licenses--transparency"></a>
## Drittanbieter-Lizenzen & Transparenz

`file-collect-sort-action` führt ein geprüftes Inventar aller Standardbibliothek-, optionalen Tooling- und Entwicklungskomponenten in [`THIRD_PARTY_LICENSES.md`](THIRD_PARTY_LICENSES.md) und [`THIRD_PARTY_LICENSES.txt`](THIRD_PARTY_LICENSES.txt). Verbindliche Urheberrechts- und Namensnennungshinweise sind in [`NOTICE`](NOTICE) hinterlegt; Beitrags- und Verhaltensrichtlinien stehen in [`CONTRIBUTING.md`](CONTRIBUTING.md) und [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).

---

<a id="sec-17"></a><a id="sicherheitsrichtlinie--schwachstellen-meldung"></a><a id="security-policy--vulnerability-reporting"></a>
## Sicherheitsrichtlinie & Schwachstellen-Meldung

`file-collect-sort-action` unterhält eine verbindliche zweisprachige Sicherheitsrichtlinie in [`SECURITY.md`](SECURITY.md). Sie definiert 48-Stunden-Reaktions-SLAs, private Sicherheitsmeldewege über GitHub Security Advisories und garantierte Zero-Network-Egress-Invarianten.

---

<a id="sec-18"></a><a id="gesetzlicher-hinweis--lizenz"></a><a id="statutory-notice--license"></a><a id="lizenz"></a><a id="license"></a>
## Gesetzlicher Hinweis (§ 521 BGB) & Lizenz

### Gesetzlicher Haftungsausschluss (§ 521 BGB Gefälligkeitsrecht)

Diese Software wird unentgeltlich und quelloffen im Sinne der Open-Source-Gemeinschaft bereitgestellt. Gemäß § 521 BGB (Gefälligkeitsrecht / Schenkungsrecht) haften der Autor und die Mitwirkenden bei unentgeltlicher Softwareüberlassung ausschließlich für Vorsatz und grobe Fahrlässigkeit. Eine Haftung für leichte Fahrlässigkeit, mittelbare Schäden, Folgeschäden, Datenverlust oder Betriebsunterbrechungen im Zusammenhang mit der Nutzung dieser Software ist im gesetzlich zulässigen Rahmen ausgeschlossen.

### Sicherheits-Reaktions-SLA

Gemäß unserer Verpflichtung zu vertrauenswürdiger Local-First-Automatisierung streben wir an, Sicherheitsmeldungen (GitHub-Meldeformular, bei deaktivierten privaten Meldungen das detailfreie Ausweich-Issue) innerhalb von **48 Stunden** zu bestätigen und innerhalb von **5 Werktagen** formell zu triagieren, jeweils als Bemühensziel (siehe [`SECURITY.md`](SECURITY.md)).

### Open-Source-Lizenz

Dieses Projekt ist unter den Bedingungen der [MIT-Lizenz](LICENSE) lizenziert. Vollständige Drittanbieter-Lizenztexte und Level-1-SBOM-Invarianten sind in [`THIRD_PARTY_LICENSES.md`](THIRD_PARTY_LICENSES.md) und [`THIRD_PARTY_LICENSES.txt`](THIRD_PARTY_LICENSES.txt) dokumentiert. Formelle Urheberrechts- und Zuteilungshinweise sind in [`NOTICE`](NOTICE) hinterlegt.
