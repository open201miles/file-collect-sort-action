"""Command-line entry point.

    fcsa init <config-dir>            # scaffold safe example config files
    fcsa run --config-dir <dir> --dry-run
    fcsa run --config-dir <dir>                     # refuses without a prior dry-run
    fcsa run --config-dir <dir> --force-first-run   # explicit override
    fcsa status --config-dir <dir>

``init`` never touches a real user folder: it writes example configs whose
scan_paths point at a fresh ``inbox/`` subfolder of the config dir itself, so
the user always has to point fcsa at real folders on purpose.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from fcsa.config import load_all
from fcsa.confirmations import load as load_confirmations
from fcsa.errors import FcsaError
from fcsa.fingerprint import compute_settings_fingerprint
from fcsa.memory import load_memory
from fcsa.pipeline import run_scan_path

EXAMPLES_DIR = Path(__file__).resolve().parent / "_examples"
RUN_REPORT_SCHEMA = "fcsa.run-report.v1"


def _error_payload(exc: FcsaError) -> dict[str, str]:
    return {"type": type(exc).__name__, "message": str(exc)}


def _file_result_payload(file_result) -> dict:
    return {
        "rel_path": file_result.rel_path,
        "category_id": file_result.category_id,
        "matched_category": file_result.matched_category,
        "status": file_result.status,
        "had_error": file_result.had_error,
        "applied_actions": list(file_result.applied),
        "call_log": list(file_result.call_log),
        "plan": [
            {
                "action": step["action"],
                "detail": step["detail"],
                "would_mutate_fs": step["would_mutate_fs"],
            }
            for step in file_result.plan
        ],
    }


def _path_result_payload(result) -> dict:
    return {
        "scan_path": str(result.scan_path),
        "mode": "dry-run" if result.dry_run else "live",
        "dry_run": result.dry_run,
        "was_stale": result.was_stale,
        "unchanged_count": result.unchanged_count,
        "skipped_locked": list(result.skipped_locked),
        "files": [_file_result_payload(file_result) for file_result in result.files],
        "error": None,
    }


def _empty_run_report(config_dir: Path, args: argparse.Namespace) -> dict:
    return {
        "schema": RUN_REPORT_SCHEMA,
        "command": "run",
        "config_dir": str(config_dir.resolve()),
        "mode": "dry-run" if args.dry_run else "live",
        "dry_run": args.dry_run,
        "force_first_run": args.force_first_run,
        "status": "ok",
        "exit_code": 0,
        "results": [],
        "errors": [],
        "summary": {
            "scan_paths": 0,
            "files_reassessed": 0,
            "files_unchanged": 0,
            "files_skipped_locked": 0,
            "files_with_errors": 0,
        },
    }


def _finish_run_report(report: dict) -> None:
    results = report["results"]
    report["summary"] = {
        "scan_paths": len(results),
        "files_reassessed": sum(len(item["files"]) for item in results),
        "files_unchanged": sum(item["unchanged_count"] for item in results),
        "files_skipped_locked": sum(len(item["skipped_locked"]) for item in results),
        "files_with_errors": sum(
            sum(1 for file_result in item["files"] if file_result["had_error"])
            for item in results
        ),
    }


def _emit_json_report(report: dict) -> None:
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))


def _cmd_init(args: argparse.Namespace) -> int:
    target = Path(args.config_dir).resolve()
    target.mkdir(parents=True, exist_ok=True)
    placeholder = str(target).replace("\\", "/")

    sources = {
        "config.json": "config.example.json",
        "categories-definitions.json": "categories-definitions.example.json",
        "action-rules.json": "action-rules.example.json",
    }
    for filename, example_name in sources.items():
        src = EXAMPLES_DIR / example_name
        dest = target / filename
        if dest.exists() and not args.force:
            print(f"uebersprungen (existiert bereits): {dest}")
            continue
        text = src.read_text(encoding="utf-8").replace("<CONFIG_DIR>", placeholder)
        dest.write_text(text, encoding="utf-8")
        print(f"geschrieben: {dest}")

    demo_inbox = target / "inbox"
    demo_inbox.mkdir(exist_ok=True)
    print(
        f"\nBeispielkonfiguration steht in {target}. scan_paths zeigt vorerst nur auf "
        f"{demo_inbox} (Demo-Inbox innerhalb des Config-Ordners). Fuer echten Betrieb "
        "config.json bewusst auf die gewuenschten Ordner umstellen, dann erst 'fcsa run --dry-run'."
    )
    return 0


def _cmd_run(args: argparse.Namespace) -> int:
    config_dir = Path(args.config_dir)
    report = _empty_run_report(config_dir, args) if args.json else None
    try:
        loaded = load_all(config_dir)
    except FcsaError as exc:
        if report is not None:
            report["status"] = "error"
            report["exit_code"] = 2
            report["errors"].append({"scope": "config", **_error_payload(exc)})
            _finish_run_report(report)
            _emit_json_report(report)
            return 2
        print(f"Konfigurationsfehler: {exc}", file=sys.stderr)
        return 2

    overall_had_error = False
    for scan_dir in loaded.config.scan_paths:
        try:
            result = run_scan_path(
                loaded,
                scan_dir,
                dry_run=args.dry_run,
                force_first_run=args.force_first_run,
            )
        except FcsaError as exc:
            if report is not None:
                error = {"scope": "scan_path", **_error_payload(exc)}
                report["results"].append(
                    {
                        "scan_path": str(scan_dir),
                        "mode": "dry-run" if args.dry_run else "live",
                        "dry_run": args.dry_run,
                        "was_stale": False,
                        "unchanged_count": 0,
                        "skipped_locked": [],
                        "files": [],
                        "error": error,
                    }
                )
                report["errors"].append({"path": str(scan_dir), **error})
                overall_had_error = True
                continue
            print(f"{scan_dir}: {exc}", file=sys.stderr)
            overall_had_error = True
            continue

        if report is not None:
            report["results"].append(_path_result_payload(result))
            report["errors"].extend(
                {
                    "scope": "file",
                    "path": str(scan_dir / file_result.rel_path),
                    "type": "FileRunError",
                    "message": "Datei konnte nicht vollständig verarbeitet werden",
                }
                for file_result in result.files
                if file_result.had_error
            )

        mode = "DRY-RUN" if args.dry_run else "LIVE"
        if not args.json:
            print(f"\n=== {scan_dir} [{mode}] ===")
            if result.was_stale:
                print("  Einstellungsabdruck hat sich geaendert -> alle bekannten Dateien neu beurteilt.")
            if result.skipped_locked:
                print(f"  {len(result.skipped_locked)} Datei(en) uebersprungen (gesperrt/nicht lesbar).")
            print(f"  {result.unchanged_count} unveraendert, {len(result.files)} bearbeitet.")
            for file_result in result.files:
                flag = " [FEHLER]" if file_result.had_error else ""
                print(f"  - {file_result.rel_path} -> {file_result.category_id}{flag}")
                for step in file_result.plan:
                    print(f"      {step['action']}: {step['detail']}")
        if any(file_result.had_error for file_result in result.files):
            overall_had_error = True

    exit_code = 1 if overall_had_error else 0
    if report is not None:
        report["status"] = "error" if overall_had_error else "ok"
        report["exit_code"] = exit_code
        _finish_run_report(report)
        _emit_json_report(report)
    return exit_code


def _cmd_status(args: argparse.Namespace) -> int:
    config_dir = Path(args.config_dir)
    try:
        loaded = load_all(config_dir)
    except FcsaError as exc:
        print(f"Konfigurationsfehler: {exc}", file=sys.stderr)
        return 2

    fingerprint = compute_settings_fingerprint(
        loaded.raw_config, loaded.raw_categories, loaded.raw_action_rules
    )
    print(f"Einstellungsabdruck (aktuell): {fingerprint}")
    confirmations = load_confirmations(loaded.config.state_dir)
    for scan_dir in loaded.config.scan_paths:
        memory = load_memory(scan_dir, fingerprint)
        print(f"\n{scan_dir}")
        print(f"  bekannte Dateien: {len(memory.files)}")
        print(f"  dry_run_confirmed: {confirmations.is_confirmed(scan_dir, fingerprint)}")
        print(f"  veraltet (Einstellungsabdruck stimmt nicht mehr): {memory.stale}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="fcsa", description="file-collect-sort-action")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Beispielkonfiguration in einem Ordner anlegen")
    p_init.add_argument("config_dir")
    p_init.add_argument("--force", action="store_true", help="vorhandene Dateien ueberschreiben")
    p_init.set_defaults(func=_cmd_init)

    p_run = sub.add_parser("run", help="Scan + Kategorisierung + Aktionen ausfuehren")
    p_run.add_argument("--config-dir", required=True)
    p_run.add_argument("--dry-run", action="store_true", help="nichts auf der Platte veraendern, nur Plan zeigen")
    p_run.add_argument(
        "--force-first-run",
        action="store_true",
        help="Sicherheitsgatter umgehen: Live-Lauf ohne vorherigen bestaetigten Dry-Run erzwingen",
    )
    p_run.add_argument(
        "--json",
        action="store_true",
        help="Laufbericht als versioniertes JSON statt als Text ausgeben",
    )
    p_run.set_defaults(func=_cmd_run)

    p_status = sub.add_parser("status", help="Einstellungsabdruck + Speicherstand pro Scan-Pfad anzeigen")
    p_status.add_argument("--config-dir", required=True)
    p_status.set_defaults(func=_cmd_status)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
