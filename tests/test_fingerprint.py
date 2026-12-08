from __future__ import annotations

from fcsa.fingerprint import compute_settings_fingerprint
from fcsa.memory import FileRecord, load_memory
from fcsa.pipeline import compute_fingerprint, run_scan_path
from tests.conftest import minimal_action_rules, minimal_categories


def test_fingerprint_changes_when_action_rules_change():
    config = {"scan_paths": ["/x"]}
    categories = {"categories": [], "fallback_category": "unsorted"}

    fp_a = compute_settings_fingerprint(config, categories, minimal_action_rules())
    fp_b = compute_settings_fingerprint(
        config, categories, minimal_action_rules(docs={"delete": {"hard_delete": True}})
    )
    assert fp_a != fp_b


def test_fingerprint_stable_for_identical_config():
    config = {"scan_paths": ["/x"], "exclude_formats": [".tmp", ".part"]}
    categories = {"categories": [], "fallback_category": "unsorted"}
    rules = minimal_action_rules()

    fp1 = compute_settings_fingerprint(config, categories, rules)
    fp2 = compute_settings_fingerprint(dict(config), dict(categories), dict(rules))
    assert fp1 == fp2


def test_memory_is_stale_when_stored_fingerprint_differs(workspace):
    workspace.scan_dir.mkdir(exist_ok=True)
    mem = load_memory(workspace.scan_dir, "fp-current")
    mem.settings_fingerprint = "fp-old"
    mem.record("a.txt", FileRecord(size=1, mtime=1.0, category="docs"))
    mem.save()

    reloaded = load_memory(workspace.scan_dir, "fp-current")
    assert reloaded.stale is True


def test_memory_not_stale_when_fingerprint_matches(workspace):
    mem = load_memory(workspace.scan_dir, "fp-same")
    mem.settings_fingerprint = "fp-same"
    mem.save()

    reloaded = load_memory(workspace.scan_dir, "fp-same")
    assert reloaded.stale is False


def test_settings_change_re_arms_the_dry_run_confirmation(workspace):
    """A confirmation is only valid for the exact fingerprint it was recorded
    under — moved out of ProcessingMemory into ConfirmationStore, but the
    safety property must still hold: a settings change re-arms the gate."""
    from fcsa.confirmations import ConfirmationStore

    store = ConfirmationStore(state_dir=workspace.state_dir)
    store.confirm(workspace.scan_dir, "fp-old")
    store.save()

    reloaded = ConfirmationStore(state_dir=workspace.state_dir, data=dict(store.data))
    assert reloaded.is_confirmed(workspace.scan_dir, "fp-old") is True
    assert reloaded.is_confirmed(workspace.scan_dir, "fp-new") is False


def test_run_scan_path_reports_stale_and_reassesses_unchanged_file(workspace):
    workspace.write_file("a.txt")
    # a harmless, non-destructive action so the file stays put across runs
    categories = minimal_categories(workspace.target_dir, actions=["duplicate_check"], stepping=True)
    loaded = workspace.write_configs(categories=categories, action_rules=minimal_action_rules())

    result1 = run_scan_path(loaded, workspace.scan_dir, dry_run=False, force_first_run=True)
    assert result1.was_stale is False
    assert len(result1.files) == 1

    # rerun without any change: nothing to reassess
    result2 = run_scan_path(loaded, workspace.scan_dir, dry_run=False, force_first_run=True)
    assert result2.was_stale is False
    assert len(result2.files) == 0
    assert result2.unchanged_count == 1

    # change action-rules.json only -> fingerprint drifts even though the
    # file on disk is byte-for-byte unchanged
    loaded_changed = workspace.write_configs(
        categories=categories,
        action_rules=minimal_action_rules(docs={"duplicate_check": {"mode": "skip"}}),
    )
    assert compute_fingerprint(loaded_changed) != compute_fingerprint(loaded)

    result3 = run_scan_path(loaded_changed, workspace.scan_dir, dry_run=False, force_first_run=True)
    assert result3.was_stale is True
    assert len(result3.files) == 1
    assert result3.files[0].rel_path == "a.txt"
