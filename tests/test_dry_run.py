from __future__ import annotations

import pytest

from fcsa.errors import SafetyGateError
from fcsa.pipeline import run_scan_path
from tests.conftest import minimal_action_rules, minimal_categories


def test_dry_run_leaves_the_scanned_folder_byte_for_byte_untouched(workspace):
    """The strong claim: not just 'file wasn't moved', but the scanned
    folder's directory listing is identical before and after — no
    processing-csa.json, no sidecar, nothing new appears inside it."""
    workspace.write_file("a.txt", b"content")
    before = sorted(p.name for p in workspace.scan_dir.iterdir())

    categories = minimal_categories(workspace.target_dir, actions=["duplicate_check", "move", "place_information"])
    loaded = workspace.write_configs(categories=categories, action_rules=minimal_action_rules())

    result = run_scan_path(loaded, workspace.scan_dir, dry_run=True)

    after = sorted(p.name for p in workspace.scan_dir.iterdir())
    assert after == before  # nothing appeared in the scanned folder, e.g. no processing-csa.json
    assert not (workspace.target_dir / "a.txt").exists()
    assert result.files[0].status == "dry_run_only"
    assert result.files[0].applied == []  # nothing was actually applied


def test_dry_run_confirmation_is_recorded_outside_the_scanned_folder(workspace):
    workspace.write_file("a.txt")
    categories = minimal_categories(workspace.target_dir, actions=["move"])
    loaded = workspace.write_configs(categories=categories, action_rules=minimal_action_rules())

    run_scan_path(loaded, workspace.scan_dir, dry_run=True)

    from fcsa.confirmations import load as load_confirmations
    from fcsa.pipeline import compute_fingerprint

    confirmations = load_confirmations(loaded.config.state_dir)
    fingerprint = compute_fingerprint(loaded)
    assert confirmations.is_confirmed(workspace.scan_dir, fingerprint) is True
    # the confirmation file itself lives in state_dir, not in scan_dir
    assert (loaded.config.state_dir / "dry_run_confirmations.json").is_file()
    assert not (workspace.scan_dir / "dry_run_confirmations.json").exists()


def test_live_run_without_prior_dry_run_is_refused(workspace):
    workspace.write_file("a.txt")
    categories = minimal_categories(workspace.target_dir, actions=["move"])
    loaded = workspace.write_configs(categories=categories, action_rules=minimal_action_rules())

    with pytest.raises(SafetyGateError):
        run_scan_path(loaded, workspace.scan_dir, dry_run=False)

    # and nothing moved
    assert (workspace.scan_dir / "a.txt").is_file()
    assert not (workspace.target_dir / "a.txt").exists()


def test_force_first_run_bypasses_the_gate(workspace):
    workspace.write_file("a.txt")
    categories = minimal_categories(workspace.target_dir, actions=["move"])
    loaded = workspace.write_configs(categories=categories, action_rules=minimal_action_rules())

    run_scan_path(loaded, workspace.scan_dir, dry_run=False, force_first_run=True)
    assert (workspace.target_dir / "a.txt").is_file()


def test_settings_change_after_dry_run_refuses_the_live_run_again(workspace):
    workspace.write_file("a.txt")
    categories = minimal_categories(workspace.target_dir, actions=["move"])
    loaded = workspace.write_configs(categories=categories, action_rules=minimal_action_rules())

    run_scan_path(loaded, workspace.scan_dir, dry_run=True)
    run_scan_path(loaded, workspace.scan_dir, dry_run=False)  # confirmed -> succeeds
    assert (workspace.target_dir / "a.txt").is_file()

    # put a second file in, then change action-rules.json before touching it
    workspace.write_file("b.txt")
    loaded_changed = workspace.write_configs(
        categories=categories,
        action_rules=minimal_action_rules(docs={"duplicate_check": {"mode": "skip"}}),
    )

    with pytest.raises(SafetyGateError):
        run_scan_path(loaded_changed, workspace.scan_dir, dry_run=False)
    assert (workspace.scan_dir / "b.txt").is_file()  # still refused, still untouched

    run_scan_path(loaded_changed, workspace.scan_dir, dry_run=True)
    run_scan_path(loaded_changed, workspace.scan_dir, dry_run=False)
    assert (workspace.target_dir / "b.txt").is_file()


def test_dry_run_then_live_run_succeeds(workspace):
    workspace.write_file("a.txt")
    categories = minimal_categories(workspace.target_dir, actions=["move"])
    loaded = workspace.write_configs(categories=categories, action_rules=minimal_action_rules())

    run_scan_path(loaded, workspace.scan_dir, dry_run=True)
    assert (workspace.scan_dir / "a.txt").is_file()  # dry run did not move it

    run_scan_path(loaded, workspace.scan_dir, dry_run=False)
    assert not (workspace.scan_dir / "a.txt").exists()
    assert (workspace.target_dir / "a.txt").is_file()


def test_delete_defaults_to_trash_not_hard_delete(workspace):
    workspace.write_file("a.txt")
    categories = minimal_categories(workspace.target_dir, actions=["delete"])
    loaded = workspace.write_configs(categories=categories, action_rules=minimal_action_rules())

    run_scan_path(loaded, workspace.scan_dir, dry_run=False, force_first_run=True)

    assert not (workspace.scan_dir / "a.txt").exists()
    trash_dir = loaded.config.trash_dir
    trashed_files = list(trash_dir.rglob("a__*.txt"))
    assert len(trashed_files) == 1
    assert trashed_files[0].is_file()


def test_hard_delete_requires_both_gates_else_falls_back_to_trash(workspace):
    workspace.write_file("a.txt")
    categories = minimal_categories(workspace.target_dir, actions=["delete"])
    # category rule asks for hard_delete, but config.json does NOT set
    # allow_hard_delete -> must fail closed into the trash, never actually delete
    loaded = workspace.write_configs(
        categories=categories,
        action_rules=minimal_action_rules(docs={"delete": {"hard_delete": True}}),
        config_overrides={"allow_hard_delete": False},
    )

    run_scan_path(loaded, workspace.scan_dir, dry_run=False, force_first_run=True)

    assert not (workspace.scan_dir / "a.txt").exists()
    trash_dir = loaded.config.trash_dir
    assert len(list(trash_dir.rglob("a__*.txt"))) == 1


def test_hard_delete_actually_deletes_when_both_gates_agree(workspace):
    workspace.write_file("a.txt")
    categories = minimal_categories(workspace.target_dir, actions=["delete"])
    loaded = workspace.write_configs(
        categories=categories,
        action_rules=minimal_action_rules(docs={"delete": {"hard_delete": True}}),
        config_overrides={"allow_hard_delete": True},
    )

    run_scan_path(loaded, workspace.scan_dir, dry_run=False, force_first_run=True)

    assert not (workspace.scan_dir / "a.txt").exists()
    trash_dir = loaded.config.trash_dir
    assert list(trash_dir.rglob("a__*.txt")) == []  # not in trash: really gone


def test_dry_run_delete_leaves_file_untouched(workspace):
    workspace.write_file("a.txt")
    categories = minimal_categories(workspace.target_dir, actions=["delete"])
    loaded = workspace.write_configs(
        categories=categories,
        action_rules=minimal_action_rules(docs={"delete": {"hard_delete": True}}),
        config_overrides={"allow_hard_delete": True},
    )

    run_scan_path(loaded, workspace.scan_dir, dry_run=True)
    assert (workspace.scan_dir / "a.txt").is_file()
