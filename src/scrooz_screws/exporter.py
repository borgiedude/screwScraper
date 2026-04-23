from __future__ import annotations

from pathlib import Path

import pandas as pd
from openpyxl.styles import Font

from .config import COLUMN_ORDER


def rows_to_dataframe(rows: list[dict]) -> pd.DataFrame:
    frame = pd.DataFrame(rows)
    for column in COLUMN_ORDER:
        if column not in frame.columns:
            frame[column] = ""
    frame = frame[COLUMN_ORDER]
    frame = frame.sort_values(
        by=["source_category", "source_subcategory", "length_mm", "pack_qty", "product_title_raw"],
        na_position="last",
    )
    return frame


def write_exports(rows: list[dict], csv_path: Path, xlsx_path: Path) -> pd.DataFrame:
    frame = rows_to_dataframe(rows)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(csv_path, index=False)
    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        frame.to_excel(writer, index=False, sheet_name="Scrooz Screws")
        worksheet = writer.book["Scrooz Screws"]
        worksheet.freeze_panes = "A2"
        worksheet.auto_filter.ref = worksheet.dimensions
        for cell in worksheet[1]:
            cell.font = Font(bold=True)
        for column_cells in worksheet.columns:
            header = str(column_cells[0].value or "")
            sample_lengths = [len(header)]
            sample_lengths.extend(
                len(str(cell.value or "")) for cell in column_cells[1 : min(201, len(column_cells))]
            )
            width = max(sample_lengths)
            worksheet.column_dimensions[column_cells[0].column_letter].width = min(max(width + 2, 12), 40)
        if "price_aud" in frame.columns:
            price_index = frame.columns.get_loc("price_aud") + 1
            for cell in worksheet.iter_cols(min_col=price_index, max_col=price_index, min_row=2):
                for price_cell in cell:
                    price_cell.number_format = '$#,##0.00'
    return frame
