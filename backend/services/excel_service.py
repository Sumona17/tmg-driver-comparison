import io
from datetime import date, datetime

import pandas as pd

from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


def read_uploaded_excel(file_bytes, file_name):
    engine = "xlrd" if file_name.lower().endswith(".xls") else "openpyxl"

    return pd.read_excel(
        io.BytesIO(file_bytes),
        engine=engine,
    )


def promote_embedded_header_row(df):
    header_markers = [
        "name",
        "driver license number",
        "issuing state",
    ]

    for idx, row in df.iterrows():
        row_values = {
            str(value).strip().lower()
            for value in row.tolist()
            if pd.notna(value)
        }

        if all(marker in row_values for marker in header_markers):
            new_columns = []

            for column_index, value in enumerate(row.tolist()):
                if pd.isna(value):
                    new_columns.append(f"Unnamed: {column_index}")
                else:
                    new_columns.append(str(value).strip())

            promoted_df = df.iloc[idx + 1 :].copy()
            promoted_df.columns = new_columns

            return promoted_df.reset_index(drop=True)

    return df


def clean_uploaded_dataframe(df):
    cleaned_df = promote_embedded_header_row(df)
    cleaned_df.columns = [
        str(column).strip()
        for column in cleaned_df.columns
    ]

    unnamed_columns = [
        column
        for column in cleaned_df.columns
        if column.lower().startswith("unnamed:")
    ]

    if unnamed_columns:
        cleaned_df = cleaned_df.drop(columns=unnamed_columns)

    cleaned_df = cleaned_df.dropna(how="all").reset_index(drop=True)

    return cleaned_df, unnamed_columns


def normalize_cell_for_json(value):
    if isinstance(value, pd.Timestamp):
        return value.strftime("%d/%m/%Y")

    if isinstance(value, (datetime, date)):
        return value.strftime("%d/%m/%Y")

    if hasattr(value, "item"):
        try:
            return normalize_cell_for_json(value.item())
        except (ValueError, TypeError):
            pass

    if pd.isna(value):
        return None

    return value


def sanitize_record_for_json(record):
    return {
        str(key).strip(): normalize_cell_for_json(value)
        for key, value in record.items()
    }


def dataframe_to_api_records(df):
    return [
        sanitize_record_for_json(record)
        for record in df.to_dict(orient="records")
    ]


def build_report_dataframe(result):
    rows = []
    columns = [
        "Driver#",
        "First Name",
        "Last Name",
        "License No.",
        "State",
        "Driver status",
    ]
    status_mapping = [
        ("matched_drivers", "Existing"),
        ("added_drivers", "Added"),
        ("deleted_drivers", "Deleted"),
    ]

    for result_key, status_label in status_mapping:
        for driver in result.get(result_key, []):
            rows.append(
                {
                    "First Name": driver.get("first_name", ""),
                    "Last Name": driver.get("last_name", ""),
                    "License No.": driver.get("license_no", ""),
                    "State": driver.get("state", ""),
                    "Driver status": status_label,
                }
            )

    sorted_rows = sorted(
        rows,
        key=lambda row: (
            str(row["First Name"]).strip().lower(),
            str(row["Last Name"]).strip().lower(),
            str(row["Driver status"]).strip().lower(),
            str(row["License No."]).strip().lower(),
        ),
    )

    numbered_rows = [
        {
            "Driver#": index,
            **row,
        }
        for index, row in enumerate(sorted_rows, start=1)
    ]

    return pd.DataFrame(numbered_rows, columns=columns)


def build_excel_report(report_df):
    output = io.BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        report_df.to_excel(
            writer,
            index=False,
            sheet_name="Driver Comparison",
        )

        worksheet = writer.sheets["Driver Comparison"]
        header_fill = PatternFill(
            fill_type="solid",
            start_color="00B050",
            end_color="00B050",
        )
        header_font = Font(bold=True, color="000000")
        thin_border = Border(
            left=Side(style="thin", color="000000"),
            right=Side(style="thin", color="000000"),
            top=Side(style="thin", color="000000"),
            bottom=Side(style="thin", color="000000"),
        )

        for cell in worksheet[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(
                horizontal="center",
                vertical="center",
            )
            cell.border = thin_border

        for row in worksheet.iter_rows(
            min_row=2,
            max_row=worksheet.max_row,
            min_col=1,
            max_col=worksheet.max_column,
        ):
            for cell in row:
                cell.alignment = Alignment(
                    horizontal="left",
                    vertical="center",
                )
                cell.border = thin_border

        for column_cells in worksheet.columns:
            max_length = max(
                len(str(cell.value or ""))
                for cell in column_cells
            )
            column_letter = get_column_letter(
                column_cells[0].column
            )
            worksheet.column_dimensions[column_letter].width = max(
                max_length + 2,
                12,
            )

    output.seek(0)

    return output.getvalue()
