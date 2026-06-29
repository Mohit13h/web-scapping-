import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import (
    PatternFill,
    Font,
    Alignment,
    Border,
    Side
)
from openpyxl.utils import get_column_letter
from pathlib import Path
from typing import Union, Optional, List, Dict, Any


def save_to_excel(
    data: Union[pd.DataFrame, List, Dict, Any],
    filename: str = "scraped_data.xlsx",
    sheet_name: str = "Sheet1",
    auto_width: bool = True,
    max_col_width: int = 60,
    row_height: int = 20,
    freeze_panes: str = "A2",
    add_filters: bool = True,
    header_fill_color: str = "1F4E78",
    header_font_color: str = "FFFFFF",
    alternate_row_color: Optional[str] = "F2F2F2",
    strip_strings: bool = True
) -> None:

    # -----------------------------
    # 1. Convert to DataFrame
    # -----------------------------
    if isinstance(data, pd.DataFrame):
        df = data.copy()
    elif isinstance(data, (list, dict)):
        df = pd.DataFrame(data)
    else:
        try:
            df = pd.DataFrame([data])
        except Exception as e:
            raise ValueError(f"Cannot convert data to DataFrame: {e}")

    # -----------------------------
    # 2. Handle Empty Data
    # -----------------------------
    if df.empty:
        print("⚠️ Data is empty")
        df = pd.DataFrame({"Info": ["No data available"]})

    # -----------------------------
    # 3. Clean Data
    # -----------------------------
    df = df.drop_duplicates()

    if strip_strings:
        string_cols = df.select_dtypes(include=["object"]).columns
        for col in string_cols:
            df[col] = df[col].apply(
                lambda x: str(x).strip() if pd.notnull(x) else ""
            )

    df = df.fillna("")

    # -----------------------------
    # 4. Save Excel
    # -----------------------------
    filename = Path(filename).with_suffix(".xlsx")

    with pd.ExcelWriter(filename, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name=sheet_name, index=False)

    # -----------------------------
    # 5. Load Workbook
    # -----------------------------
    wb = load_workbook(filename)
    ws = wb[sheet_name]

    # -----------------------------
    # 6. Styles
    # -----------------------------
    header_fill = PatternFill(
        start_color=header_fill_color,
        end_color=header_fill_color,
        fill_type="solid"
    )
    header_font = Font(bold=True, color=header_font_color, size=11)
    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin")
    )

    # -----------------------------
    # 7. Header Formatting
    # -----------------------------
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(
            horizontal="center",
            vertical="center",
            wrap_text=True
        )
        cell.border = thin_border

    # -----------------------------
    # 8. Alternate Row Color (Skip header)
    # -----------------------------
    if alternate_row_color:
        alt_fill = PatternFill(
            start_color=alternate_row_color,
            end_color=alternate_row_color,
            fill_type="solid"
        )
        for row_index, row in enumerate(ws.iter_rows(min_row=2), start=2):
            if row_index % 2 == 0:  # Even rows
                for cell in row:
                    cell.fill = alt_fill

    # -----------------------------
    # 9. Cell Formatting (SKIP HEADER ROW)
    # -----------------------------
    for row in ws.iter_rows(min_row=2):  # ← FIXED: start from row 2
        ws.row_dimensions[row[0].row].height = row_height
        for cell in row:
            cell.alignment = Alignment(
                horizontal="left",
                vertical="top",
                wrap_text=True
            )
            cell.border = thin_border

    # -----------------------------
    # 10. Auto Column Width
    # -----------------------------
    if auto_width:
        for column in ws.columns:
            max_length = 0
            column_letter = get_column_letter(column[0].column)
            for cell in column:
                if cell.value:
                    try:
                        value = str(cell.value)
                        length = len(value.encode("utf-8"))  # Better unicode
                        if length > max_length:
                            max_length = length
                    except:
                        pass
            adjusted_width = min(max_length + 2, max_col_width)  # ← cleaner formula
            ws.column_dimensions[column_letter].width = adjusted_width

    # -----------------------------
    # 11. Freeze Panes
    # -----------------------------
    if freeze_panes:
        ws.freeze_panes = freeze_panes

    # -----------------------------
    # 12. Auto Filter
    # -----------------------------
    if add_filters and len(df) > 0:
        ws.auto_filter.ref = ws.dimensions

    # -----------------------------
    # 13. Save Final File
    # -----------------------------
    wb.save(filename)

    print(f"✅ Excel saved: {filename}")
    print(f"📊 Rows: {len(df)} | Columns: {len(df.columns)}") 