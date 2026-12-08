from __future__ import annotations

import sys

from fcsa.pipeline import run_scan_path
from tests.conftest import minimal_action_rules, minimal_categories

# A tiny "OCR backend" that just echoes a fixed string via a real subprocess,
# standing in for fc_ocr / dokument-ingest / tesseract without depending on
# any of them in the test suite.
_ECHO_BACKEND = {
    "type": "command",
    "command": [sys.executable, "-c", "print('EXTRACTED: invoice total 42.00')"],
}


def test_ocr_extract_and_sidecar_placement(workspace):
    workspace.write_file("a.txt", b"scan me")
    # place_information runs AFTER move on purpose: it operates on whatever
    # ctx.current_path currently is, so the sidecar ends up next to the file
    # at its *final* location, not the original scan-path location.
    categories = minimal_categories(
        workspace.target_dir, actions=["ocr_extract", "move", "place_information"]
    )
    loaded = workspace.write_configs(
        categories=categories,
        action_rules=minimal_action_rules(
            docs={
                "ocr_extract": {"backend": _ECHO_BACKEND},
                "information_placement_order": ["sidecar_file"],
            }
        ),
    )

    run_scan_path(loaded, workspace.scan_dir, dry_run=False, force_first_run=True)

    moved = workspace.target_dir / "a.txt"
    sidecar = workspace.target_dir / "a.txt.fcsa.txt"
    assert moved.is_file()
    assert sidecar.is_file()
    assert "EXTRACTED: invoice total 42.00" in sidecar.read_text(encoding="utf-8")


def test_placement_before_move_lands_next_to_original_location(workspace):
    """Stepping order matters for place_information too: run it before move
    and the sidecar sits where the file was, not where it ends up."""
    workspace.write_file("a.txt", b"scan me")
    categories = minimal_categories(
        workspace.target_dir, actions=["ocr_extract", "place_information", "move"]
    )
    loaded = workspace.write_configs(
        categories=categories,
        action_rules=minimal_action_rules(
            docs={
                "ocr_extract": {"backend": _ECHO_BACKEND},
                "information_placement_order": ["sidecar_file"],
            }
        ),
    )

    run_scan_path(loaded, workspace.scan_dir, dry_run=False, force_first_run=True)

    assert (workspace.target_dir / "a.txt").is_file()
    assert (workspace.scan_dir / "a.txt.fcsa.txt").is_file()
    assert not (workspace.target_dir / "a.txt.fcsa.txt").exists()


def test_ocr_none_backend_extracts_nothing_and_places_nothing(workspace):
    workspace.write_file("a.txt")
    categories = minimal_categories(workspace.target_dir, actions=["ocr_extract", "place_information", "move"])
    loaded = workspace.write_configs(categories=categories, action_rules=minimal_action_rules())

    run_scan_path(loaded, workspace.scan_dir, dry_run=False, force_first_run=True)

    assert not (workspace.target_dir / "a.txt.fcsa.txt").exists()


def test_processing_memory_placement_carries_ocr_text_into_file_record(workspace):
    workspace.write_file("a.txt")
    categories = minimal_categories(workspace.target_dir, actions=["ocr_extract", "place_information"])
    loaded = workspace.write_configs(
        categories=categories,
        action_rules=minimal_action_rules(
            docs={
                "ocr_extract": {"backend": _ECHO_BACKEND},
                "information_placement_order": ["processing_memory"],
            }
        ),
    )

    result = run_scan_path(loaded, workspace.scan_dir, dry_run=False, force_first_run=True)
    assert result.files[0].applied == ["ocr_extract", "place_information"]

    from fcsa.memory import load_memory
    from fcsa.pipeline import compute_fingerprint

    mem = load_memory(workspace.scan_dir, compute_fingerprint(loaded))
    record = mem.files["a.txt"]
    assert "EXTRACTED: invoice total 42.00" in (record.note or "")


def test_dry_run_never_invokes_ocr_backend(workspace, tmp_path):
    marker = tmp_path / "marker.txt"
    workspace.write_file("a.txt")
    categories = minimal_categories(workspace.target_dir, actions=["ocr_extract"])
    backend = {
        "type": "command",
        "command": [sys.executable, "-c", f"open(r'{marker}', 'w').write('called')"],
    }
    loaded = workspace.write_configs(
        categories=categories,
        action_rules=minimal_action_rules(docs={"ocr_extract": {"backend": backend}}),
    )

    run_scan_path(loaded, workspace.scan_dir, dry_run=True)
    assert not marker.exists()
