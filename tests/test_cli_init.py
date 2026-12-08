from __future__ import annotations

from fcsa.cli import EXAMPLES_DIR, main
from fcsa.config import load_all


def test_examples_dir_resolves_inside_the_installed_package():
    """EXAMPLES_DIR must resolve relative to fcsa/, not to the repo root —
    only files inside the fcsa package are guaranteed to exist after a normal
    (non-editable) install, since only fcsa/ is shipped as package data."""
    assert EXAMPLES_DIR.name == "_examples"
    assert EXAMPLES_DIR.parent.name == "fcsa"
    for filename in ("config.example.json", "categories-definitions.example.json", "action-rules.example.json"):
        assert (EXAMPLES_DIR / filename).is_file()


def test_init_then_load_all_succeeds(tmp_path):
    """The hole this closes: fcsa init writes files that fcsa itself can then
    load without error, and scan_paths lands exactly on <config-dir>/inbox as
    documented — proven through the CLI entry point, not just the internals."""
    config_dir = tmp_path / "cfg"
    rc = main(["init", str(config_dir)])
    assert rc == 0

    loaded = load_all(config_dir)
    assert loaded.config.scan_paths == (config_dir.resolve() / "inbox",)
    assert (config_dir / "inbox").is_dir()


def test_init_is_idempotent_without_force(tmp_path, capsys):
    config_dir = tmp_path / "cfg"
    main(["init", str(config_dir)])
    (config_dir / "config.json").write_text("CUSTOMIZED", encoding="utf-8")

    main(["init", str(config_dir)])  # no --force -> must not clobber the edit
    assert (config_dir / "config.json").read_text(encoding="utf-8") == "CUSTOMIZED"


def test_init_force_overwrites(tmp_path):
    config_dir = tmp_path / "cfg"
    main(["init", str(config_dir)])
    (config_dir / "config.json").write_text("CUSTOMIZED", encoding="utf-8")

    main(["init", str(config_dir), "--force"])
    assert "CUSTOMIZED" not in (config_dir / "config.json").read_text(encoding="utf-8")
