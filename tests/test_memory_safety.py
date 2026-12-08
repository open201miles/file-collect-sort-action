from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from fcsa.memory import ProcessingMemory, load_memory


def test_live_run_does_not_follow_preplanted_temp_hardlink(workspace):
    from fcsa.pipeline import run_scan_path
    from tests.conftest import minimal_action_rules, minimal_categories

    victim = workspace.tmp_path / "outside.txt"
    victim.write_bytes(b"keep outside unchanged")
    planted = workspace.scan_dir / "processing-csa.json.tmp"
    os.link(victim, planted)
    workspace.write_file("a.txt")
    loaded = workspace.write_configs(
        categories=minimal_categories(workspace.target_dir, actions=["copy"]),
        action_rules=minimal_action_rules(),
    )
    run_scan_path(loaded, workspace.scan_dir, dry_run=True)
    run_scan_path(loaded, workspace.scan_dir, dry_run=False)

    assert victim.read_bytes() == b"keep outside unchanged"
    assert planted.read_bytes() == b"keep outside unchanged"
    assert (workspace.target_dir / "a.txt").read_bytes() == b"demo"
    saved = load_memory(workspace.scan_dir, "different-fingerprint")
    assert saved.files["a.txt"].status == "processed"
    assert not list(workspace.scan_dir.glob(".processing-csa.*.json.tmp"))


def test_save_replaces_final_hardlink_without_overwriting_target(tmp_path):
    victim = tmp_path / "outside.txt"
    victim.write_bytes(b"keep outside unchanged")
    inbox = tmp_path / "inbox"
    inbox.mkdir()
    os.link(victim, inbox / "processing-csa.json")

    memory = ProcessingMemory(inbox, settings_fingerprint="fingerprint")
    memory.save()

    assert victim.read_bytes() == b"keep outside unchanged"
    assert load_memory(inbox, "fingerprint").settings_fingerprint == "fingerprint"


def test_failed_serialization_keeps_previous_memory_and_removes_temp(tmp_path, monkeypatch):
    memory = ProcessingMemory(tmp_path, settings_fingerprint="fingerprint")
    memory.save()
    previous = memory.memory_path.read_bytes()

    def fail_dump(*args, **kwargs):
        raise TypeError("synthetic serialization failure")

    monkeypatch.setattr(json, "dump", fail_dump)
    with pytest.raises(TypeError, match="synthetic serialization"):
        memory.save()

    assert memory.memory_path.read_bytes() == previous
    assert not list(tmp_path.glob(".processing-csa.*.json.tmp"))


def test_failed_replace_keeps_previous_memory_and_removes_temp(tmp_path, monkeypatch):
    memory = ProcessingMemory(tmp_path, settings_fingerprint="fingerprint")
    memory.save()
    previous = memory.memory_path.read_bytes()
    real_replace = Path.replace

    def fail_replace(self, target):
        if self.name.startswith(".processing-csa."):
            raise PermissionError("synthetic locked destination")
        return real_replace(self, target)

    monkeypatch.setattr(Path, "replace", fail_replace)
    with pytest.raises(PermissionError, match="synthetic locked destination"):
        memory.save()

    assert memory.memory_path.read_bytes() == previous
    assert not list(tmp_path.glob(".processing-csa.*.json.tmp"))
