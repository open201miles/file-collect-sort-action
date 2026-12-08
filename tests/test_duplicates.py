from __future__ import annotations

from fcsa.duplicates import (
    compute_file_hash,
    find_duplicate_in_target,
    resolve_duplicate,
    resolve_target_path,
)


def test_identical_content_hashes_equal(tmp_path):
    a = tmp_path / "a.txt"
    b = tmp_path / "b.txt"
    a.write_bytes(b"same content")
    b.write_bytes(b"same content")
    assert compute_file_hash(a) == compute_file_hash(b)


def test_different_content_hashes_differ(tmp_path):
    a = tmp_path / "a.txt"
    b = tmp_path / "b.txt"
    a.write_bytes(b"content one")
    b.write_bytes(b"content two")
    assert compute_file_hash(a) != compute_file_hash(b)


def test_find_duplicate_in_target_matches_by_content_not_name(tmp_path):
    target = tmp_path / "target"
    target.mkdir()
    existing = target / "existing_name.txt"
    existing.write_bytes(b"payload")

    src = tmp_path / "differently_named.txt"
    src.write_bytes(b"payload")

    found = find_duplicate_in_target(target, compute_file_hash(src))
    assert found == existing


def test_find_duplicate_returns_none_when_no_match(tmp_path):
    target = tmp_path / "target"
    target.mkdir()
    (target / "other.txt").write_bytes(b"different payload")

    src = tmp_path / "src.txt"
    src.write_bytes(b"payload")
    assert find_duplicate_in_target(target, compute_file_hash(src)) is None


def test_resolve_duplicate_skip(tmp_path):
    target = tmp_path / "target"
    target.mkdir()
    existing = target / "e.txt"
    existing.write_bytes(b"x")
    src = tmp_path / "s.txt"
    src.write_bytes(b"x")

    resolution = resolve_duplicate(src, target, existing, "skip")
    assert resolution.action_taken == "skip"
    assert resolution.final_target is None


def test_resolve_duplicate_rename_avoids_collision(tmp_path):
    target = tmp_path / "target"
    target.mkdir()
    (target / "s.txt").write_bytes(b"existing unrelated file")
    existing = target / "e.txt"
    existing.write_bytes(b"x")
    src = tmp_path / "s.txt"
    src.write_bytes(b"x")

    resolution = resolve_duplicate(src, target, existing, "rename")
    assert resolution.action_taken == "renamed"
    assert resolution.final_target.name == "s__dup1.txt"


def test_resolve_duplicate_overwrite_targets_existing_path(tmp_path):
    target = tmp_path / "target"
    target.mkdir()
    existing = target / "e.txt"
    existing.write_bytes(b"x")
    src = tmp_path / "s.txt"
    src.write_bytes(b"x")

    resolution = resolve_duplicate(src, target, existing, "overwrite")
    assert resolution.final_target == existing


def test_resolve_duplicate_quarantine_uses_separate_dir(tmp_path):
    target = tmp_path / "target"
    target.mkdir()
    existing = target / "e.txt"
    existing.write_bytes(b"x")
    src = tmp_path / "s.txt"
    src.write_bytes(b"x")

    resolution = resolve_duplicate(src, target, existing, "quarantine")
    assert resolution.action_taken == "quarantined"
    assert "_duplicates_quarantine" in str(resolution.final_target)


def test_resolve_target_path_increments_on_repeated_collisions(tmp_path):
    target = tmp_path / "target"
    target.mkdir()
    (target / "f.txt").write_bytes(b"1")
    (target / "f__dup1.txt").write_bytes(b"2")
    name = resolve_target_path(target, "f.txt", "rename")
    assert name == "f__dup2.txt"
