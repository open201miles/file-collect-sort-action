# Beitragsrichtlinie / Contributing Guide

## Deutsch

Vielen Dank für Ihr Interesse, zu `file-collect-sort-action` (`fcsa`) beizutragen!

### Wie Sie beitragen können

1. **Bug melden:** Erstellen Sie ein Issue mit dem Label `bug`
2. **Feature vorschlagen:** Erstellen Sie ein Issue mit dem Label `enhancement`
3. **Code oder Tests beitragen:** Erstellen Sie einen Pull Request

### Pull Requests

1. Forken Sie das Repository
2. Erstellen Sie einen Feature-Branch: `git checkout -b feature/mein-feature`
3. Führen Sie lokale Prüfungen aus:
   - `pip install -e .`
   - `python -m pytest -ra -v`
   - `python -m ruff check .`
   - `python -m compileall -q fcsa tests`
   - `python -m fcsa.cli --help`
4. Committen Sie Ihre Änderungen: `git commit -m "Beschreibung der Änderung"`
5. Pushen Sie den Branch: `git push origin feature/mein-feature`
6. Erstellen Sie einen Pull Request

### Sicherheits- und Local-First-Invarianten

- Alle Tests müssen ausschließlich gegen synthetische `tmp_path`-Fixtures laufen (keine echten Nutzerordner).
- Kein Netzwerk-Egress, keine versteckten Telemetrie-Aufrufe, keine hardcoded Benutzerpfade.
- Dry-Run-First-Gate (`INV-GATE-03`) und doppeltes Löschgatter (`INV-DEL-05`) dürfen nicht aufgeweicht werden.

### Code-Richtlinien

- Python >= 3.10, Ruff-Stilprüfung (`line-length = 120`)
- Encoding: UTF-8 für alle Dateien
- Sprache: Code, Docstrings und Tests auf Englisch (Dokumentation zweisprachig DE + EN)

---

## English

Thank you for your interest in contributing to `file-collect-sort-action` (`fcsa`)!

### How to Contribute

1. **Report bugs:** Create an issue with the `bug` label
2. **Suggest features:** Create an issue with the `enhancement` label
3. **Contribute code or tests:** Open a Pull Request

### Pull Requests

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Run the local verification gates:
   - `pip install -e .`
   - `python -m pytest -ra -v`
   - `python -m ruff check .`
   - `python -m compileall -q fcsa tests`
   - `python -m fcsa.cli --help`
4. Commit your changes: `git commit -m "Description of change"`
5. Push the branch: `git push origin feature/my-feature`
6. Open a Pull Request

### Safety & Local-First Invariants

- All tests must run exclusively against synthetic `tmp_path` fixtures (never real user folders).
- Zero network egress, zero hidden telemetry, and no hardcoded user or host paths.
- Never weaken the dry-run-first gate (`INV-GATE-03`) or the fail-closed double-gated delete (`INV-DEL-05`).

### Code Guidelines

- Python >= 3.10, checked with Ruff (`line-length = 120`)
- UTF-8 encoding for all files
- Code, docstrings, and tests in English (repository documentation bilingual EN + DE)
