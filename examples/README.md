# Example configs

The canonical example config files ship *inside* the installed package at
`fcsa/_examples/` (`config.example.json`, `categories-definitions.example.json`,
`action-rules.example.json`), declared as package data in `pyproject.toml` so
`fcsa init <config-dir>` finds them after a normal `pip install` — not just
in an editable checkout. This top-level `examples/` folder intentionally
holds no second copy of those files (nothing to drift out of sync) — it only
documents what they contain and how to get them:

```powershell
pip install -e .
fcsa init <config-dir>
```

`init` copies the three files into `<config-dir>` with the `<CONFIG_DIR>`
placeholder substituted for the real target directory. They are deliberately
generic and safe:

- `scan_paths` only ever points at `<config-dir>/inbox` — never a real user
  folder.
- Every category's `default_target` lives inside `<config-dir>/sorted/...`.
- `delete.hard_delete` is never `true` anywhere.
- `ocr_backend` is `{"type": "none"}`.

They demonstrate the three category shapes worth knowing:

- `invoices` — filename/extension/content detection, a `min_size_bytes`
  check, a `requires_extension_in` gate, and the full `ocr_extract` →
  `move` → `place_information` sequence with `information_placement_order`
  writing to both a sidecar file and the processing memory.
- `images` — extension-only detection, `duplicate_check` in `skip` mode
  (leaves a byte-identical duplicate exactly where it is).
- `unsorted` — the fallback category, given its own `default_target` so
  unrecognized files land somewhere deliberate instead of silently staying
  wherever they were scanned.

To change the shipped defaults, edit `fcsa/_examples/*.json` in the source
tree — never the copies `fcsa init` writes into a config directory (those
are meant to be edited freely by the person using fcsa).
