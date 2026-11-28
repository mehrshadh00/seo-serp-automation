from pathlib import Path
import pandas as pd
from seo_serp_automation.excel_io import build_result_row, export_workbook, load_keywords

def test_load_keywords_reads_persian_and_deduplicates(tmp_path: Path):
    source = tmp_path / "keywords.xlsx"
    pd.DataFrame({"کلیدواژه": ["هوش مصنوعی", "  هوش مصنوعی  ", "یادگیری ماشین", None]}).to_excel(source, index=False)
    assert load_keywords(source) == ["هوش مصنوعی", "یادگیری ماشین"]

def test_build_result_row_maps_serper_fields_and_empty_slots():
    row = build_result_row("هوش مصنوعی", [{"title": "عنوان", "link": "https://example.com", "snippet": "توضیح کوتاه", "date": "2 days ago"}])
    assert row["Keyword"] == "هوش مصنوعی"
    assert row["Website 1 Title"] == "عنوان"
    assert row["Website 1 URL"] == "https://example.com"
    assert row["Website 1 Snippet"] == "توضیح کوتاه"
    assert row["Website 1 Date"] == "2 days ago"
    assert row["Website 2 Title"] == ""

def test_export_workbook_creates_expected_sheets_and_preserves_persian(tmp_path: Path):
    destination = tmp_path / "result.xlsx"
    export_workbook([build_result_row("هوش مصنوعی", [])], [{"Keyword": "خطا", "Error": "network"}], destination)
    workbook = pd.ExcelFile(destination)
    assert workbook.sheet_names == ["SEO Research", "Search Errors"]
    result = pd.read_excel(destination, sheet_name="SEO Research", dtype=str)
    assert result.loc[0, "Keyword"] == "هوش مصنوعی"
