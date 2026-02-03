from __future__ import annotations

from pathlib import Path
from openpyxl import load_workbook


DATA_FILE = Path("data/test_data.xlsx")


def read_cases(sheet_name: str | None = None) -> list[dict]:
    if not DATA_FILE.exists():
        raise RuntimeError(f"Excel file not found: {DATA_FILE}")

    wb = load_workbook(DATA_FILE)
    ws = wb[sheet_name] if sheet_name else wb.active

    headers = []
    for cell in ws[1]:
        headers.append(str(cell.value).strip() if cell.value is not None else "")

    cases = []
    for r in range(2, ws.max_row + 1):
        row = {}
        empty_row = True
        for c, h in enumerate(headers, start=1):
            val = ws.cell(row=r, column=c).value
            row[h] = val
            if val is not None and str(val).strip() != "":
                empty_row = False

        if empty_row:
            continue

        row["_row_idx"] = r
        cases.append(row)

    return cases


def write_result(row_idx: int, status: str, actual_message: str, sheet_name: str | None = None):
    wb = load_workbook(DATA_FILE)
    ws = wb[sheet_name] if sheet_name else wb.active

    # Find columns by header
    header_map = {}
    for col in range(1, ws.max_column + 1):
        h = ws.cell(row=1, column=col).value
        if h is None:
            continue
        header_map[str(h).strip()] = col

    if "status" not in header_map or "actual_message" not in header_map:
        raise RuntimeError("Excel must contain 'status' and 'actual_message' columns.")

    ws.cell(row=row_idx, column=header_map["status"]).value = status
    ws.cell(row=row_idx, column=header_map["actual_message"]).value = actual_message

    wb.save(DATA_FILE)
