import streamlit as st
import pandas as pd
import requests
import base64
from io import BytesIO
from pathlib import Path
from datetime import date, datetime
from openpyxl.styles import Alignment, Border, Font
from openpyxl.styles import PatternFill, Side
from openpyxl.utils import get_column_letter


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

        if all(
            marker in row_values
            for marker in header_markers
        ):
            new_columns = []

            for column_index, value in enumerate(
                row.tolist()
            ):
                if pd.isna(value):
                    new_columns.append(
                        f"Unnamed: {column_index}"
                    )
                else:
                    new_columns.append(str(value).strip())

            promoted_df = df.iloc[idx + 1:].copy()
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
        cleaned_df = cleaned_df.drop(
            columns=unnamed_columns
        )

    cleaned_df = cleaned_df.dropna(
        how="all"
    ).reset_index(drop=True)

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


def normalize_cell_for_display(value):
    normalized_value = normalize_cell_for_json(value)

    if normalized_value is None:
        return ""

    return str(normalized_value)


def sanitize_record_for_json(record):
    sanitized_record = {}

    for key, value in record.items():
        sanitized_record[str(key).strip()] = (
            normalize_cell_for_json(value)
        )

    return sanitized_record


def read_uploaded_excel(uploaded_file):
    file_name = (uploaded_file.name or "").lower()

    if file_name.endswith(".xls"):
        engine = "xlrd"
    else:
        engine = "openpyxl"

    uploaded_file.seek(0)

    return pd.read_excel(
        uploaded_file,
        engine=engine
    )


def dataframe_to_api_records(df):
    raw_records = df.to_dict(orient="records")

    return [
        sanitize_record_for_json(record)
        for record in raw_records
    ]


def dataframe_for_display(df):
    display_df = df.copy()

    for column in display_df.columns:
        display_df[column] = display_df[column].map(
            normalize_cell_for_display
        )

    return display_df


def build_report_dataframe(result):
    rows = []

    status_mapping = [
        ("matched_drivers", "Existing"),
        ("added_drivers", "Added"),
        ("deleted_drivers", "Deleted"),
    ]

    for result_key, status_label in status_mapping:
        for driver in result.get(result_key, []):
            rows.append({
                "Driver#": len(rows) + 1,
                "First Name": driver.get("first_name", ""),
                "Last Name": driver.get("last_name", ""),
                "License No.": driver.get("license_no", ""),
                "State": driver.get("state", ""),
                "Driver status": status_label,
            })

    return pd.DataFrame(rows)


def build_excel_report(report_df):
    output = BytesIO()

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:
        report_df.to_excel(
            writer,
            index=False,
            sheet_name="Driver Comparison"
        )

        worksheet = writer.sheets["Driver Comparison"]
        header_fill = PatternFill(
            fill_type="solid",
            start_color="00B050",
            end_color="00B050"
        )
        header_font = Font(
            bold=True,
            color="000000"
        )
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
                vertical="center"
            )
            cell.border = thin_border

        for row in worksheet.iter_rows(
            min_row=2,
            max_row=worksheet.max_row,
            min_col=1,
            max_col=worksheet.max_column
        ):
            for cell in row:
                cell.alignment = Alignment(
                    horizontal="left",
                    vertical="center"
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
            worksheet.column_dimensions[
                column_letter
            ].width = max(max_length + 2, 12)

    output.seek(0)

    return output.getvalue()


def find_logo_path():
    frontend_dir = Path(__file__).resolve().parent
    logo_candidates = [
        frontend_dir / "assets" / "TMGLogo.png",
       
    ]

    for candidate in logo_candidates:
        if candidate.exists():
            return candidate

    return None


def build_logo_data_uri(logo_path):
    suffix_to_mime = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
        ".svg": "image/svg+xml",
    }

    mime_type = suffix_to_mime.get(
        logo_path.suffix.lower()
    )

    if mime_type is None:
        return None

    encoded_bytes = base64.b64encode(
        logo_path.read_bytes()
    ).decode("utf-8")

    return f"data:{mime_type};base64,{encoded_bytes}"


def render_header():
    logo_path = find_logo_path()
    logo_html = ""

    if logo_path is not None:
        logo_data_uri = build_logo_data_uri(logo_path)

        if logo_data_uri is not None:
            logo_html = (
                f'<img src="{logo_data_uri}" '
                'style="max-height:72px; width:auto;" '
                'alt="Company Logo" />'
            )

    st.markdown(
        f"""
        <div style="
            display:flex;
            align-items:center;
            gap:18px;
            margin-bottom:0.5rem;
        ">
            {logo_html}
            <div>
                <h1 style="
                    margin:0;
                    font-size:2.2rem;
                    line-height:1.2;
                ">Driver Renewal Comparison</h1>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def get_uploaded_file_signature(uploaded_file):
    return (
        f"{uploaded_file.name}:"
        f"{getattr(uploaded_file, 'size', 0)}"
    )


def clear_report_state():
    for key in [
        "report_signature",
        "report_records",
        "report_excel_bytes",
    ]:
        st.session_state.pop(key, None)


st.set_page_config(
    page_title="Driver Renewal Comparison",
    layout="wide"
)

render_header()


st.caption(
    "The backend compares the uploaded renewal-driver Excel "
    "against one combined mock Guidewire previous-driver list."
)

uploaded_file = st.file_uploader(
    "Upload Renewal Driver Excel",
    type=["xlsx", "xls"]
)

if uploaded_file is None:
    clear_report_state()

if uploaded_file is not None:
    current_signature = get_uploaded_file_signature(
        uploaded_file
    )

    if st.session_state.get(
        "report_signature"
    ) not in (None, current_signature):
        clear_report_state()

    try:
        df = read_uploaded_excel(uploaded_file)
        df, dropped_columns = clean_uploaded_dataframe(df)
    except ImportError:
        st.error(
            "Missing Excel dependency for this file type. "
            "Install frontend requirements again so both "
            "`openpyxl` and `xlrd` are available."
        )
        st.stop()
    except Exception as exc:
        st.error(f"Unable to read the uploaded Excel file: {exc}")
        st.stop()

    if df.empty:
        st.error(
            "The uploaded Excel file does not contain any "
            "usable driver rows after cleanup."
        )
        st.stop()

    if dropped_columns:
        st.info(
            "Ignored Excel helper columns: "
            + ", ".join(dropped_columns)
        )

    st.caption(
        f"Uploaded {len(df)} renewal driver rows."
    )

    if st.button("Compare Drivers"):

        renewal_drivers = dataframe_to_api_records(df)

        payload = {
            "renewal_drivers": renewal_drivers
        }

        try:
            response = requests.post(
                "http://localhost:8000/compare-drivers",
                json=payload,
                timeout=30
            )
        except requests.RequestException as exc:
            st.error(
                "Unable to reach the backend comparison API. "
                f"Details: {exc}"
            )
            clear_report_state()
            st.stop()

        if response.status_code == 200:

            result = response.json()
            report_df = build_report_dataframe(result)
            excel_bytes = build_excel_report(report_df)
            st.session_state["report_signature"] = (
                current_signature
            )
            st.session_state["report_records"] = (
                report_df.to_dict(orient="records")
            )
            st.session_state["report_excel_bytes"] = (
                excel_bytes
            )

        else:
            clear_report_state()
            st.error(response.text)

    if (
        st.session_state.get("report_signature")
        == current_signature
        and st.session_state.get("report_records")
        is not None
    ):
        report_df = pd.DataFrame(
            st.session_state["report_records"]
        )

        st.success("Comparison Completed")
        st.subheader("Driver Comparison Report")
        st.dataframe(
            dataframe_for_display(report_df),
            use_container_width=True,
            hide_index=True
        )
        st.download_button(
            "Download Excel",
            data=st.session_state[
                "report_excel_bytes"
            ],
            file_name="driver_comparison_report.xlsx",
            mime=(
                "application/vnd.openxmlformats-"
                "officedocument.spreadsheetml.sheet"
            )
        )
