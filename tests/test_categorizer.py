from __future__ import annotations

from fcsa.categorizer import categorize
from fcsa.config import CategoriesDefinitions, CategoryDef, Detection


def _categories(*defs: CategoryDef, fallback: str = "unsorted") -> CategoriesDefinitions:
    return CategoriesDefinitions(categories=tuple(defs), fallback_category_id=fallback)


def _cat(id_: str, **detection_kwargs) -> CategoryDef:
    return CategoryDef(
        id=id_,
        display_name=id_,
        detection=Detection(**detection_kwargs),
        checks=(),
        gates=(),
        default_target=None,
        default_actions=(),
        default_stepping=True,
    )


def test_extension_match(tmp_path):
    f = tmp_path / "report.pdf"
    f.write_bytes(b"x" * 10)
    categories = _categories(_cat("pdfs", extensions=(".pdf",)))
    result = categorize(f, f.stat().st_size, categories)
    assert result.category_id == "pdfs"
    assert result.matched_category is True


def test_filename_pattern_match(tmp_path):
    f = tmp_path / "Rechnung_2026_08.pdf"
    f.write_bytes(b"x" * 10)
    categories = _categories(_cat("invoices", filename_patterns=(r"(?i)rechnung",)))
    result = categorize(f, f.stat().st_size, categories)
    assert result.category_id == "invoices"


def test_fallback_when_nothing_matches(tmp_path):
    f = tmp_path / "mystery.xyz"
    f.write_bytes(b"x")
    categories = _categories(_cat("pdfs", extensions=(".pdf",)), fallback="unsorted")
    result = categorize(f, f.stat().st_size, categories)
    assert result.category_id == "unsorted"
    assert result.matched_category is False


def test_check_failure_falls_through_to_fallback(tmp_path):
    f = tmp_path / "tiny.pdf"
    f.write_bytes(b"")  # 0 bytes
    pdfs = CategoryDef(
        id="pdfs",
        display_name="pdfs",
        detection=Detection(extensions=(".pdf",)),
        checks=({"type": "min_size_bytes", "value": 1024},),
        gates=(),
        default_target=None,
        default_actions=(),
        default_stepping=True,
    )
    categories = _categories(pdfs, fallback="unsorted")
    result = categorize(f, f.stat().st_size, categories)
    assert result.category_id == "unsorted"


def test_content_pattern_match(tmp_path):
    f = tmp_path / "note.txt"
    f.write_text("Rechnungsnummer: 12345", encoding="utf-8")
    categories = _categories(_cat("invoices", content_patterns=(r"(?i)rechnungsnummer",)))
    result = categorize(f, f.stat().st_size, categories)
    assert result.category_id == "invoices"


def test_unknown_check_type_fails_closed(tmp_path):
    f = tmp_path / "a.pdf"
    f.write_bytes(b"x" * 10)
    pdfs = CategoryDef(
        id="pdfs",
        display_name="pdfs",
        detection=Detection(extensions=(".pdf",)),
        checks=({"type": "does_not_exist", "value": 1},),
        gates=(),
        default_target=None,
        default_actions=(),
        default_stepping=True,
    )
    categories = _categories(pdfs, fallback="unsorted")
    result = categorize(f, f.stat().st_size, categories)
    assert result.category_id == "unsorted"
