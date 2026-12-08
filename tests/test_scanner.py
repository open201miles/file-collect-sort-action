from __future__ import annotations

import os
from pathlib import Path

import pytest

from fcsa.errors import PathNotAllowedError
from fcsa.scanner import scan_path
from tests.conftest import minimal_action_rules, minimal_categories


def _loaded(workspace):
    categories = minimal_categories(workspace.target_dir, actions=["move"])
    return workspace.write_configs(categories=categories, action_rules=minimal_action_rules())


def test_first_scan_finds_new_file(workspace):
    workspace.write_file("a.txt")
    loaded = _loaded(workspace)
    fp = "fp-a"
    outcome = scan_path(workspace.scan_dir, loaded.config, fp)

    assert len(outcome.scanned) == 1
    assert outcome.scanned[0].is_new_or_changed is True
    assert outcome.scanned[0].needs_reassessment is True


def test_second_scan_without_changes_finds_nothing_new(workspace):
    workspace.write_file("a.txt")
    loaded = _loaded(workspace)
    fp = "fp-a"

    outcome1 = scan_path(workspace.scan_dir, loaded.config, fp)
    # simulate that the file got processed and recorded
    scanned = outcome1.scanned[0]
    from fcsa.memory import FileRecord

    outcome1.memory.record(
        scanned.rel_path,
        FileRecord(size=scanned.size, mtime=scanned.mtime, category="docs", status="processed"),
    )
    outcome1.memory.save()

    outcome2 = scan_path(workspace.scan_dir, loaded.config, fp)
    assert len(outcome2.scanned) == 1
    assert outcome2.scanned[0].is_new_or_changed is False
    assert outcome2.scanned[0].needs_reassessment is False


def test_touching_file_triggers_rescan(workspace):
    path = workspace.write_file("a.txt")
    loaded = _loaded(workspace)
    fp = "fp-a"

    outcome1 = scan_path(workspace.scan_dir, loaded.config, fp)
    scanned = outcome1.scanned[0]
    from fcsa.memory import FileRecord

    outcome1.memory.record(
        scanned.rel_path,
        FileRecord(size=scanned.size, mtime=scanned.mtime, category="docs", status="processed"),
    )
    outcome1.memory.save()

    # change content -> size changes
    path.write_bytes(b"changed content, different size")
    outcome2 = scan_path(workspace.scan_dir, loaded.config, fp)
    assert outcome2.scanned[0].is_new_or_changed is True


def test_exclude_formats_are_skipped(workspace):
    workspace.write_file("keep.txt")
    workspace.write_file("ignore.tmp")
    loaded = _loaded(workspace)
    outcome = scan_path(workspace.scan_dir, loaded.config, "fp-a")
    names = {s.rel_path for s in outcome.scanned}
    assert names == {"keep.txt"}


def test_include_formats_restricts_to_listed_extensions(workspace):
    workspace.write_file("a.txt")
    workspace.write_file("b.md")
    loaded = workspace.write_configs(
        categories=minimal_categories(workspace.target_dir, actions=["move"]),
        action_rules=minimal_action_rules(),
        config_overrides={"include_formats": [".txt"]},
    )
    outcome = scan_path(workspace.scan_dir, loaded.config, "fp-a")
    names = {s.rel_path for s in outcome.scanned}
    assert names == {"a.txt"}


def test_locked_file_is_skipped_gracefully(workspace, monkeypatch):
    workspace.write_file("a.txt")
    workspace.write_file("locked.txt")
    loaded = _loaded(workspace)

    real_stat = Path.stat

    def flaky_stat(self, *args, **kwargs):
        if self.name == "locked.txt":
            raise OSError("simulated cldflt lock")
        return real_stat(self, *args, **kwargs)

    monkeypatch.setattr(Path, "stat", flaky_stat)

    outcome = scan_path(workspace.scan_dir, loaded.config, "fp-a")
    assert "locked.txt" in outcome.skipped_locked
    assert {s.rel_path for s in outcome.scanned} == {"a.txt"}


def test_scan_path_must_be_configured(workspace):
    loaded = _loaded(workspace)
    other_dir = workspace.tmp_path / "not-configured"
    other_dir.mkdir()
    with pytest.raises(PathNotAllowedError):
        scan_path(other_dir, loaded.config, "fp-a")


def test_scan_of_not_yet_existing_path_is_not_an_error(workspace):
    loaded = _loaded(workspace)
    # scan_dir exists in this fixture, but delete it to simulate an inbox
    # that has not received its first file yet
    os.rmdir(workspace.scan_dir)
    outcome = scan_path(workspace.scan_dir, loaded.config, "fp-a")
    assert outcome.scanned == []
