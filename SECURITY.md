# Security Policy / Sicherheitsrichtlinie

> **Response times:** This is a small open-source project. All response times named in this repository are goals, not commitments.
>
> **Antwortzeiten:** Dies ist ein kleines Open-Source-Projekt. Alle in diesem Repository genannten Antwortzeiten sind Ziele, keine Zusagen.

**[English](#english)** | **[Deutsch](#deutsch)**

---

<a name="english"></a>
## English

### Security & Privacy Invariants

`file-collect-sort-action` (`fcsa`) is an automated, configuration-driven file scanning, categorization, and action engine. Because it handles local filesystem operations (moving, copying, deleting files, and extracting text), it adheres to strict architectural security invariants:

1. **Local-First & Zero-Egress Invariant**:
   - All file scanning, classification, fingerprint calculations, and action stepping execute exclusively on the local machine.
   - The core engine makes zero network requests, transmits no telemetry or diagnostics, and contacts no external cloud services.
2. **Fail-Closed Delete & Trash Protection**:
   - Destructive file deletion is fail-closed. By default, any `delete` action relocates target files to the module-managed `trash_dir`.
   - Permanent ("hard") deletion is executed if and only if **both** `action-rules.json` (`delete.hard_delete: true`) and `config.json` (`allow_hard_delete: true`) explicitly authorize it.
3. **Mandatory Dry-Run-First Safety Gate**:
   - Live execution (`fcsa run` without `--dry-run`) strictly refuses to run on any scan path until a successful dry-run preview has been recorded for that exact path.
   - Any modification to configuration or rule files updates the cryptographic settings fingerprint, which immediately re-arms the gate and requires a fresh dry run.
4. **Strict Path Allowlist & Sensitive Directory Guard**:
   - Operations are strictly restricted to explicitly configured `scan_paths`. Attempting to scan arbitrary or unlisted directories raises `PathNotAllowedError`.
   - Configurations containing sensitive segments (such as `.PRIVAT` or `CREDENTIALS`) or recursive state directory loops are defensively rejected at load time.
5. **Non-Elevation & Least Privilege**:
   - The engine operates entirely in user space without requiring root or administrator privileges.

### Supported Versions

| Version | Supported | Notes |
|---------|-----------|-------|
| `0.1.x` | :white_check_mark: | Active release stream |
| `< 0.1.0` | :x: | Pre-release / development builds |

### Reporting a Vulnerability

If you discover a security issue or unexpected privilege escalation in `file-collect-sort-action`:

1. **Do not open a public issue.**
2. Report the vulnerability privately via [GitHub Security Advisories](https://github.com/open201miles/file-collect-sort-action/security/advisories/new) (preferred).
3. **Fallback if that link shows no reporting form** (private reporting is not enabled for this repository): open a [detail-free security contact request](https://github.com/open201miles/file-collect-sort-action/issues/new?title=Security%20contact%20request) that contains only the words "Security contact request" - no vulnerability details, logs, paths or data. A maintainer will then arrange a private channel. There is currently no monitored security mailbox; please do not report by e-mail.
4. Once a private channel exists, please include detailed steps to reproduce, sample configuration files, and expected versus observed behavior.
5. Response targets (best-effort maintainer targets, not a contractual guarantee): we aim to acknowledge receipt within 48 hours and to provide an initial technical triage within 5 business days, coordinating remediation releases promptly.

---

<a name="deutsch"></a>
## Deutsch

### Sicherheits- & Datenschutz-Invarianten

`file-collect-sort-action` (`fcsa`) ist eine automatisierte, konfigurationsgesteuerte Engine zum Scannen, Kategorisieren und Ausführen von Dateiaktionen. Da lokale Dateisystem-Operationen (Verschieben, Kopieren, Löschen und Textextraktion) ausgeführt werden, gelten verbindliche Sicherheitsinvarianten:

1. **Local-First & Zero-Egress-Invariante**:
   - Sämtliche Scan-Vorgänge, Schablonenabgleiche, Einstellungsabdrücke und Aktionsschritte laufen ausschließlich lokal auf dem Host-System.
   - Es existieren keinerlei Netzwerkaufrufe, Telemetrie-Dienste, Analysedaten oder Cloud-Übertragungen.
2. **Fail-Closed Löschen & Papierkorb-Schutz**:
   - Das Löschen von Dateien ist fail-closed implementiert. Jede `delete`-Aktion verschiebt betroffene Dateien standardmäßig in den lokalen `trash_dir`.
   - Ein permanentes ("hartes") Löschen wird ausschließlich dann durchgeführt, wenn **sowohl** `action-rules.json` (`delete.hard_delete: true`) als auch `config.json` (`allow_hard_delete: true`) dem explizit zustimmen.
3. **Verbindliches Dry-Run-Sicherheitsgatter**:
   - Der Scharfbetrieb (`fcsa run` ohne `--dry-run`) verweigert die Ausführung für jeden Scan-Pfad, solange nicht zuvor ein erfolgreicher Dry-Run für exakt diesen Pfad protokolliert wurde.
   - Jede Anpassung an Konfigurations- oder Regeldateien verändert den Einstellungsabdruck (Fingerprint), wodurch die Sperre sofort reaktiviert wird und ein neuer Dry-Run erforderlich ist.
4. **Strikte Pfad-Positivliste & Schutz sensibler Bereiche**:
   - Operationen sind auf explizit freigegebene `scan_paths` beschränkt. Unautorisierte Pfade lösen sofort einen `PathNotAllowedError` aus.
   - Konfigurationen mit sensiblen Pfadsegmenten (wie `.PRIVAT` oder `CREDENTIALS`) oder zyklischen Statuspfaden werden beim Einlesen defensiv abgewiesen.
5. **Keine Rechteausweitung (User-Mode-Betrieb)**:
   - Die Software arbeitet vollständig im normalen Benutzerkontext ohne Administrator- oder Root-Rechte.

### Unterstützte Versionen

| Version | Unterstützt | Anmerkungen |
|---------|-------------|-------------|
| `0.1.x` | :white_check_mark: | Aktiver Versionszweig |
| `< 0.1.0` | :x: | Frühere Entwicklungsstände |

### Schwachstellen melden

Sollten Sie eine Sicherheitslücke oder fehlerhafte Pfadisolation in `file-collect-sort-action` feststellen:

1. **Bitte erstellen Sie kein öffentliches Issue.**
2. Melden Sie den Befund vertraulich über [GitHub Security Advisories](https://github.com/open201miles/file-collect-sort-action/security/advisories/new) (bevorzugt).
3. **Ausweichweg, falls der Link kein Meldeformular zeigt** (private Meldungen sind für dieses Repository nicht aktiviert): Eröffnen Sie eine [detailfreie Kontaktanfrage](https://github.com/open201miles/file-collect-sort-action/issues/new?title=Security%20contact%20request), die nur die Worte "Security contact request" enthält - keine Details zur Lücke, keine Logs, Pfade oder Daten. Ein Maintainer vereinbart dann einen privaten Kanal. Derzeit gibt es kein überwachtes Security-Postfach; bitte nicht per E-Mail melden.
4. Sobald ein privater Kanal besteht, fügen Sie bitte eine Beschreibung, Reproduktionsschritte und Beispielkonfigurationen bei.
5. Reaktionsziele (Bemühensziele der Maintainer, keine vertragliche Garantie): Wir streben an, den Eingang innerhalb von 48 Stunden zu bestätigen und innerhalb von 5 Werktagen eine technische Ersteinschätzung (Triage) vorzunehmen; koordinierte Updates folgen zeitnah.
