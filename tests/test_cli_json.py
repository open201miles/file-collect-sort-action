from __future__ import annotations

import json
from pathlib import Path

from fcsa.cli import main
from tests.conftest import minimal_action_rules, minimal_categories


def _read_report(capsys):
    captured = capsys.readouterr()
    assert captured.err == ""
    return json.loads(captured.out)


def _write_workspace_config(workspace):
    categories = minimal_categories(workspace.target_dir, actions=["move"])
    workspace.write_configs(categories=categories, action_rules=minimal_action_rules())


def test_json_dry_run_contains_plan_and_does_not_apply_actions(workspace, capsys):
    source = workspace.write_file("a.txt", b"content")
    _write_workspace_config(workspace)

    rc = main(["run", "--config-dir", str(workspace.config_dir), "--dry-run", "--json"])

    assert rc == 0
    report = _read_report(capsys)
    assert report["schema"] == "fcsa.run-report.v1"
    assert report["command"] == "run"
    assert report["mode"] == "dry-run"
    assert report["dry_run"] is True
    assert report["status"] == "ok"
    assert report["exit_code"] == 0
    assert report["errors"] == []
    file_result = report["results"][0]["files"][0]
    assert file_result["rel_path"] == "a.txt"
    assert file_result["status"] == "dry_run_only"
    assert file_result["applied_actions"] == []
    assert file_result["plan"][0]["action"] == "move"
    assert file_result["plan"][0]["would_mutate_fs"] is True
    assert source.is_file()
    assert not (workspace.target_dir / "a.txt").exists()


def test_text_run_output_remains_human_readable_without_json_flag(workspace, capsys):
    workspace.write_file("a.txt", b"content")
    _write_workspace_config(workspace)

    rc = main(["run", "--config-dir", str(workspace.config_dir), "--dry-run"])

    assert rc == 0
    captured = capsys.readouterr()
    assert captured.err == ""
    assert "=== " in captured.out
    assert "[DRY-RUN]" in captured.out
    assert not captured.out.lstrip().startswith("{")


def test_json_live_run_preserves_confirmation_gate_and_reports_applied_action(workspace, capsys):
    workspace.write_file("a.txt", b"content")
    _write_workspace_config(workspace)

    assert main(["run", "--config-dir", str(workspace.config_dir), "--dry-run", "--json"]) == 0
    capsys.readouterr()

    rc = main(["run", "--config-dir", str(workspace.config_dir), "--json"])

    assert rc == 0
    report = _read_report(capsys)
    file_result = report["results"][0]["files"][0]
    assert report["mode"] == "live"
    assert report["dry_run"] is False
    assert file_result["status"] == "processed"
    assert file_result["applied_actions"] == ["move"]
    assert (workspace.target_dir / "a.txt").is_file()


def test_json_live_run_reports_safety_gate_error_without_mutation(workspace, capsys):
    source = workspace.write_file("a.txt", b"content")
    _write_workspace_config(workspace)

    rc = main(["run", "--config-dir", str(workspace.config_dir), "--json"])

    assert rc == 1
    report = _read_report(capsys)
    assert report["status"] == "error"
    assert report["exit_code"] == 1
    assert report["results"][0]["error"]["scope"] == "scan_path"
    assert report["results"][0]["error"]["type"] == "SafetyGateError"
    assert report["errors"][0]["scope"] == "scan_path"
    assert source.is_file()
    assert not (workspace.target_dir / "a.txt").exists()


def test_json_config_error_is_machine_readable_and_returns_exit_2(tmp_path: Path, capsys):
    config_dir = tmp_path / "missing-config"

    rc = main(["run", "--config-dir", str(config_dir), "--json"])

    assert rc == 2
    report = _read_report(capsys)
    assert report["status"] == "error"
    assert report["exit_code"] == 2
    assert report["results"] == []
    assert report["errors"][0]["scope"] == "config"
    assert report["errors"][0]["type"] == "ConfigError"


def test_run_report_schema_is_valid_json_and_declares_stable_contract():
    schema_path = Path(__file__).resolve().parents[1] / "fcsa" / "run_report.schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))

    assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert schema["$defs"]["fileResult"]["required"][-1] == "plan"
    assert "applied_actions" in schema["$defs"]["fileResult"]["required"]
    assert "summary" in schema["required"]
