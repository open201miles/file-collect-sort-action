from __future__ import annotations

import json

import pytest

from fcsa.config import load_all
from fcsa.errors import ConfigError
from tests.conftest import minimal_action_rules, minimal_categories


def test_scan_path_under_private_segment_is_rejected(workspace):
    categories = minimal_categories(workspace.target_dir, actions=["move"])
    forbidden = str(workspace.tmp_path / ".PRIVAT" / "inbox")
    with pytest.raises(ConfigError):
        workspace.write_configs(
            categories=categories,
            action_rules=minimal_action_rules(),
            config_overrides={"scan_paths": [forbidden]},
        )


def test_scan_path_under_credentials_segment_is_rejected(workspace):
    categories = minimal_categories(workspace.target_dir, actions=["move"])
    forbidden = str(workspace.tmp_path / "CREDENTIALS" / "inbox")
    with pytest.raises(ConfigError):
        workspace.write_configs(
            categories=categories,
            action_rules=minimal_action_rules(),
            config_overrides={"scan_paths": [forbidden]},
        )


def test_unknown_action_id_in_default_actions_is_rejected(workspace):
    categories = minimal_categories(workspace.target_dir, actions=["teleport"])
    with pytest.raises(ConfigError):
        workspace.write_configs(categories=categories, action_rules=minimal_action_rules())


def test_missing_config_file_is_reported_clearly(workspace):
    with pytest.raises(ConfigError):
        load_all(workspace.config_dir)  # no files written yet


def test_invalid_json_is_reported_clearly(workspace):
    (workspace.config_dir / "config.json").write_text("{not valid json", encoding="utf-8")
    (workspace.config_dir / "categories-definitions.json").write_text(
        json.dumps(minimal_categories(workspace.target_dir, actions=["move"])), encoding="utf-8"
    )
    (workspace.config_dir / "action-rules.json").write_text(
        json.dumps(minimal_action_rules()), encoding="utf-8"
    )
    with pytest.raises(ConfigError):
        load_all(workspace.config_dir)


def test_invalid_duplication_mode_is_rejected(workspace):
    categories = minimal_categories(workspace.target_dir, actions=["move"])
    with pytest.raises(ConfigError):
        workspace.write_configs(
            categories=categories,
            action_rules=minimal_action_rules(),
            config_overrides={"duplication_detection_rules": {"on_duplicate": "burn_it_down"}},
        )


def test_state_dir_inside_a_scan_path_is_rejected(workspace):
    """A state_dir nested inside a scan_path is a self-feeding loop waiting to
    happen: a live run writes processing-csa.json there, the next scan
    discovers that file as "new" input, and it gets categorized/moved/deleted
    like any other file. Must be caught at config-load time, not at runtime.
    """
    categories = minimal_categories(workspace.target_dir, actions=["move"])
    nested_state = str(workspace.scan_dir / "_state")
    with pytest.raises(ConfigError, match="state_dir"):
        workspace.write_configs(
            categories=categories,
            action_rules=minimal_action_rules(),
            config_overrides={"state_dir": nested_state, "trash_dir": nested_state + "/_trash"},
        )


def test_trash_dir_inside_a_scan_path_is_rejected(workspace):
    """Same hazard as state_dir, but for trash_dir specifically: a trashed
    file that lands back inside the scanned tree would be rediscovered and
    re-processed on the next scan.
    """
    categories = minimal_categories(workspace.target_dir, actions=["move"])
    with pytest.raises(ConfigError, match="trash_dir"):
        workspace.write_configs(
            categories=categories,
            action_rules=minimal_action_rules(),
            config_overrides={"trash_dir": str(workspace.scan_dir / "_trash")},
        )


def test_state_dir_equal_to_a_scan_path_is_rejected(workspace):
    """The degenerate case of containment: state_dir *is* the scan_path."""
    categories = minimal_categories(workspace.target_dir, actions=["move"])
    with pytest.raises(ConfigError, match="state_dir"):
        workspace.write_configs(
            categories=categories,
            action_rules=minimal_action_rules(),
            config_overrides={"state_dir": str(workspace.scan_dir)},
        )


def test_state_dir_as_sibling_of_a_scan_path_is_still_allowed(workspace):
    """Containment must not be over-eager: a state_dir that merely shares a
    parent directory with a scan_path (but is not nested inside it) is the
    normal, safe layout used by every other test in this suite.
    """
    categories = minimal_categories(workspace.target_dir, actions=["move"])
    loaded = workspace.write_configs(categories=categories, action_rules=minimal_action_rules())
    assert loaded.config.state_dir == workspace.state_dir
