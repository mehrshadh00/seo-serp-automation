"""Excel input/output helpers with Persian-friendly formatting."""
from pathlib import Path
from typing import Any
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

def load_keywords(path: str | Path) -> list[str]:
    """Read non-empty, unique keywords from the first Excel column."""
    file_path = Path(path)
    if not file_path.is_file():
        raise FileNotFoundError(f"Input Excel file does not exist: {file_path}")
    frame = pd.read_excel(file_path, sheet_name=0, usecols=[0], dtype=str)
    if frame.empty:
        return []
    values = frame.iloc[:, 0].dropna().astype(str).str.strip()
    keywords: list[str] = []
    seen: set[str] = set()
    for value in values:
        if not value:
            continue
        normalized = " ".join(value.split()).casefold()
        if normalized not in seen:
            seen.add(normalized)
            keywords.append(" ".join(value.split()))
    return keywords

def build_result_row(keyword: str, organic: list[dict[str, Any]], limit: int = 5) -> dict[str, str]:
    """Flatten the first N organic results into the requested Excel layout."""
    row: dict[str, str] = {"Keyword": keyword}
    for index in range(limit):
        result = organic[index] if index < len(organic) else {}
        number = index + 1
        row[f"Website {number} Title"] = str(result.get("title") or "")
        row[f"Website {number} URL"] = str(result.get("link") or result.get("url") or "")
        row[f"Website {number} Snippet"] = str(result.get("snippet") or "")
        row[f"Website {number} Date"] = str(result.get("date") or result.get("datePublished") or "")
    return row

def export_workbook(rows: list[dict[str, str]], errors: list[dict[str, str]], output_path: str | Path) -> Path:
    """Write research results and errors to a formatted XLSX workbook."""
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    columns = ["Keyword"]
    for number in range(1, 6):
        columns.extend([f"Website {number} Title", f"Website {number} URL", f"Website {number} Snippet", f"Website {number} Date"])
    with pd.ExcelWriter(destination, engine="openpyxl") as writer:
        pd.DataFrame(rows, columns=columns).to_excel(writer, sheet_name="SEO Research", index=False)
        if errors:
            pd.DataFrame(errors, columns=["Keyword", "Error"]).to_excel(writer, sheet_name="Search Errors", index=False)
    workbook = load_workbook(destination)
    worksheet = workbook["SEO Research"]
    worksheet.sheet_view.rightToLeft = True
    worksheet.freeze_panes = "B2"
    worksheet.auto_filter.ref = worksheet.dimensions
    worksheet.row_dimensions[1].height = 34
    header_fill = PatternFill("solid", fgColor="17365D")
    for cell in worksheet[1]:
        cell.fill = header_fill
        cell.font = Font(bold=True, color="FFFFFF")
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    for row in worksheet.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(horizontal="right", vertical="top", wrap_text=True)
            header = str(worksheet.cell(1, cell.column).value or "")
            if header.endswith(" URL") and cell.value:
                cell.hyperlink = str(cell.value)
                cell.style = "Hyperlink"
    for column_index in range(1, worksheet.max_column + 1):
        header = str(worksheet.cell(1, column_index).value or "")
        if header == "Keyword": width = 30
        elif header.endswith("Title"): width = 42
        elif header.endswith("URL"): width = 48
        elif header.endswith("Snippet"): width = 58
        else: width = 22
        worksheet.column_dimensions[get_column_letter(column_index)].width = width
    if "Search Errors" in workbook.sheetnames:
        error_sheet = workbook["Search Errors"]
        error_sheet.sheet_view.rightToLeft = True
        error_sheet.freeze_panes = "A2"
        for cell in error_sheet[1]:
            cell.fill = header_fill
            cell.font = Font(bold=True, color="FFFFFF")
            cell.alignment = Alignment(horizontal="center", wrap_text=True)
        error_sheet.column_dimensions["A"].width = 32
        error_sheet.column_dimensions["B"].width = 90
    workbook.save(destination)
    return destination
