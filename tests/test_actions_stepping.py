"""Stepping semantics: with default_stepping=true, an action id listed twice
in default_actions is dispatched twice, left to right. With
default_stepping=false, order does not matter and duplicates collapse."""

from __future__ import annotations

from fcsa.actions import ActionContext, execute, get_action_sequence
from fcsa.config import load_all
from tests.conftest import minimal_action_rules, minimal_categories


def _run(workspace, *, actions: list[str], stepping: bool):
    workspace.write_file("a.txt", b"hello world")
    categories = minimal_categories(workspace.target_dir, actions=actions, stepping=stepping)
    loaded = workspace.write_configs(categories=categories, action_rules=minimal_action_rules())

    category = loaded.categories.get("docs")
    rule = loaded.action_rules.for_category("docs")
    sequence = get_action_sequence(category)

    ctx = ActionContext(
        scan_root=workspace.scan_dir,
        original_path=workspace.scan_dir / "a.txt",
        category=category,
        rule=rule,
        config=loaded.config,
        dry_run=False,
    )
    execute(ctx, sequence)
    return sequence, ctx


def test_stepping_true_runs_duplicated_action_twice_left_to_right(workspace):
    sequence, ctx = _run(workspace, actions=["duplicate_check", "duplicate_check", "move"], stepping=True)

    assert sequence == ["duplicate_check", "duplicate_check", "move"]
    assert ctx.call_log == ["duplicate_check", "duplicate_check", "move"]
    # the file really moved exactly once, even though duplicate_check ran twice
    assert (workspace.target_dir / "a.txt").is_file()


def test_stepping_false_dedupes_and_runs_each_action_once(workspace):
    sequence, ctx = _run(workspace, actions=["duplicate_check", "duplicate_check", "move"], stepping=False)

    assert sequence == ["duplicate_check", "move"]
    assert ctx.call_log == ["duplicate_check", "move"]
    assert (workspace.target_dir / "a.txt").is_file()


def test_stepping_false_preserves_first_occurrence_order(workspace):
    sequence, _ctx = _run(workspace, actions=["move", "duplicate_check", "move"], stepping=False)
    assert sequence == ["move", "duplicate_check"]


def test_stepping_true_with_three_repeats_dispatches_three_times(workspace):
    sequence, ctx = _run(workspace, actions=["duplicate_check", "duplicate_check", "duplicate_check"], stepping=True)
    assert sequence.count("duplicate_check") == 3
    assert ctx.call_log.count("duplicate_check") == 3
    # no move listed -> file never left the scan dir
    assert (workspace.scan_dir / "a.txt").is_file()


def test_load_all_roundtrip_smoke(workspace):
    workspace.write_file("a.txt")
    categories = minimal_categories(workspace.target_dir, actions=["move"], stepping=True)
    loaded = workspace.write_configs(categories=categories, action_rules=minimal_action_rules())
    assert isinstance(loaded, type(load_all(workspace.config_dir)))
