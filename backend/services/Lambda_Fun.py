import base64
import io
import json
import os
import re

import boto3
import pandas as pd

from copy import deepcopy
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import unquote_plus

from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

try:
    # AWS Lambda layers mounted with a `python/` folder are importable directly.
    from mock_guidewire_data import (
        MOCK_GUIDEWIRE_POLICY_RESPONSE,
    )
except ImportError:
    try:
        from backend.services.mock_guidewire_data import (
            MOCK_GUIDEWIRE_POLICY_RESPONSE,
        )
    except ImportError:
        from services.mock_guidewire_data import (
            MOCK_GUIDEWIRE_POLICY_RESPONSE,
        )

s3 = boto3.client("s3")

RESULT_PREFIX = os.getenv("RESULT_PREFIX", "comparison-results/")
INPUT_PREFIX = os.getenv("INPUT_PREFIX", "comparison-input-folder")
RESULT_BUCKET = os.getenv("RESULT_BUCKET", "")
UPLOAD_BUCKET = os.getenv("UPLOAD_BUCKET", RESULT_BUCKET)
CORS_ALLOW_ORIGIN = os.getenv("CORS_ALLOW_ORIGIN", "*")
ALLOWED_EXCEL_SUFFIXES = (".xlsx", ".xls")

FIELD_ALIASES = {
    "full_name": [
        "full_name",
        "full name",
        "name",
        "driver_name",
        "driver name",
        "employee_name",
        "employee name",
    ],
    "first_name": [
        "first_name",
        "first name",
        "firstname",
        "firstName",
        "FirstName",
        "driver_first_name",
    ],
    "last_name": [
        "last_name",
        "last name",
        "lastname",
        "lastName",
        "LastName",
        "driver_last_name",
    ],
    "license_no": [
        "license_no",
        "license number",
        "driver license number",
        "license_no.",
        "license #",
        "license",
        "license_number",
        "licenseNumber",
        "LicenseNumber",
        "driver_license_no",
    ],
    "state": [
        "state",
        "issuing state",
        "license_state",
        "driver_state",
        "LicenseState",
    ],
}


def build_api_headers():
    return {
        "Content-Type": "application/json",
        "Access-Control-Allow-Origin": CORS_ALLOW_ORIGIN,
        "Access-Control-Allow-Methods": "OPTIONS,POST",
        "Access-Control-Allow-Headers": "Content-Type",
    }


def api_response(status_code, payload):
    return {
        "statusCode": status_code,
        "headers": build_api_headers(),
        "body": json.dumps(payload),
    }


def is_api_gateway_event(event):
    if not isinstance(event, dict):
        return False

    if "httpMethod" in event or "routeKey" in event:
        return True

    request_context = event.get("requestContext", {})

    return isinstance(request_context, dict) and (
        "http" in request_context or "stage" in request_context
    )


def get_request_method(event):
    if "httpMethod" in event:
        return str(event["httpMethod"]).upper()

    request_context = event.get("requestContext", {})
    http_context = request_context.get("http", {})
    method = http_context.get("method", "")

    return str(method).upper()


def parse_api_request_body(event):
    body = event.get("body")

    if not body:
        raise ValueError("Request body is empty.")

    if event.get("isBase64Encoded"):
        decoded_body = base64.b64decode(body)
        return decoded_body.decode("utf-8")

    if isinstance(body, str):
        return body

    return json.dumps(body)


def extract_uploaded_file_from_api_event(event):
    raw_body = parse_api_request_body(event)

    try:
        payload = json.loads(raw_body)
    except json.JSONDecodeError as exc:
        raise ValueError(
            "Request body must be valid JSON."
        ) from exc

    file_name = payload.get("file_name") or payload.get("fileName")
    file_content_base64 = (
        payload.get("file_content_base64")
        or payload.get("fileContentBase64")
    )

    if not file_name or not file_content_base64:
        raise ValueError(
            "Request must include `file_name` and `file_content_base64`."
        )

    if not file_name.lower().endswith(ALLOWED_EXCEL_SUFFIXES):
        raise ValueError(
            "Upload an Excel file with a .xlsx or .xls extension."
        )

    try:
        file_bytes = base64.b64decode(file_content_base64)
    except (ValueError, TypeError) as exc:
        raise ValueError(
            "Uploaded file content is not valid base64."
        ) from exc

    if not file_bytes:
        raise ValueError("Uploaded file is empty.")

    return file_name, file_bytes


def handle_api_gateway_request(event):
    method = get_request_method(event)

    if method == "OPTIONS":
        return api_response(200, {"message": "ok"})

    if method != "POST":
        return api_response(
            405,
            {"message": "Method not allowed."},
        )

    try:
        file_name, file_bytes = extract_uploaded_file_from_api_event(
            event
        )
        result = process_uploaded_file(
            file_bytes=file_bytes,
            source_name=file_name,
        )
    except ValueError as exc:
        return api_response(400, {"message": str(exc)})
    except Exception as exc:
        return api_response(
            500,
            {
                "message": "Unable to process the uploaded Excel file.",
                "error": str(exc),
            },
        )

    return api_response(200, result)


def lambda_handler(event, context):
    if is_api_gateway_event(event):
        return handle_api_gateway_request(event)

    items = extract_s3_items(event)
    results = []

    for bucket, key in items:
        results.append(process_s3_file(bucket, key))

    return {
        "statusCode": 200,
        "processed": len(results),
        "results": results,
    }


def extract_s3_items(event):
    if "Records" in event:
        items = []

        for record in event["Records"]:
            if "s3" not in record:
                continue

            bucket = record["s3"]["bucket"]["name"]
            key = unquote_plus(record["s3"]["object"]["key"])
            items.append((bucket, key))

        return items

    return [(event["bucket"], event["key"])]


def build_source_object_key(source_name):
    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%SZ"
    )
    source_path = Path(source_name)
    input_prefix = INPUT_PREFIX.strip("/")
    source_file_name = (
        f"{source_path.stem}_{timestamp}"
        f"{source_path.suffix}"
    )

    if input_prefix:
        return f"{input_prefix}/{source_file_name}"

    return source_file_name


def get_excel_content_type(file_name):
    if file_name.lower().endswith(".xls"):
        return "application/vnd.ms-excel"

    return (
        "application/"
        "vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )


def store_source_file(file_bytes, source_name):
    target_bucket = UPLOAD_BUCKET or RESULT_BUCKET

    if not target_bucket:
        return None, None

    source_key = build_source_object_key(source_name)

    s3.put_object(
        Bucket=target_bucket,
        Key=source_key,
        Body=file_bytes,
        ContentType=get_excel_content_type(source_name),
    )

    return target_bucket, source_key


def build_storage_payload(
    source_bucket,
    source_key,
    counts,
    dropped_columns,
    report_rows,
):
    return {
        "source_bucket": source_bucket,
        "source_key": source_key,
        "counts": counts,
        "dropped_columns": dropped_columns,
        "report_rows": report_rows,
    }


def store_result_files(
    target_bucket,
    source_name,
    excel_bytes,
    storage_payload,
):
    if not target_bucket:
        return None, None

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%SZ"
    )
    result_prefix = RESULT_PREFIX.rstrip("/")
    base_name = Path(source_name).stem
    excel_key = (
        f"{result_prefix}/"
        f"{base_name}_{timestamp}_comparison_report.xlsx"
    )
    json_key = (
        f"{result_prefix}/"
        f"{base_name}_{timestamp}_comparison_report.json"
    )

    s3.put_object(
        Bucket=target_bucket,
        Key=excel_key,
        Body=excel_bytes,
        ContentType=get_excel_content_type(source_name),
    )

    s3.put_object(
        Bucket=target_bucket,
        Key=json_key,
        Body=json.dumps(
            storage_payload,
            indent=2,
        ).encode("utf-8"),
        ContentType="application/json",
    )

    return excel_key, json_key


def process_uploaded_file(
    file_bytes,
    source_name,
    source_bucket=None,
    source_key=None,
    persist_source_file=True,
    result_bucket=None,
):
    if persist_source_file and not source_key:
        source_bucket, source_key = store_source_file(
            file_bytes,
            source_name,
        )

    df = read_uploaded_excel(file_bytes, source_name)
    df, dropped_columns = clean_uploaded_dataframe(df)

    if df.empty:
        raise ValueError(
            "Uploaded Excel does not contain usable driver rows."
        )

    renewal_drivers = dataframe_to_api_records(df)
    previous_drivers = fetch_previous_drivers()

    comparison_result = compare_driver_lists(
        previous_drivers,
        renewal_drivers,
    )

    report_df = build_report_dataframe(comparison_result)
    report_rows = report_df.to_dict(orient="records")
    excel_bytes = build_excel_report(report_df)
    counts = {
        "renewal_rows": len(df),
        "matched": len(comparison_result["matched_drivers"]),
        "added": len(comparison_result["added_drivers"]),
        "deleted": len(comparison_result["deleted_drivers"]),
    }
    target_bucket = result_bucket or RESULT_BUCKET or source_bucket
    storage_payload = build_storage_payload(
        source_bucket,
        source_key,
        counts,
        dropped_columns,
        report_rows,
    )
    excel_key, json_key = store_result_files(
        target_bucket,
        source_name,
        excel_bytes,
        storage_payload,
    )

    return {
        "source_file_name": Path(source_name).name,
        "source_bucket": source_bucket,
        "source_key": source_key,
        "result_bucket": target_bucket,
        "excel_key": excel_key,
        "json_key": json_key,
        "counts": counts,
        "dropped_columns": dropped_columns,
        "report_rows": report_rows,
        "excel_file_name": (
            f"{Path(source_name).stem}_comparison_report.xlsx"
        ),
        "excel_base64": base64.b64encode(excel_bytes).decode(
            "utf-8"
        ),
    }


def process_s3_file(bucket, key):
    obj = s3.get_object(Bucket=bucket, Key=key)
    file_bytes = obj["Body"].read()

    result = process_uploaded_file(
        file_bytes=file_bytes,
        source_name=key,
        source_bucket=bucket,
        source_key=key,
        persist_source_file=False,
        result_bucket=RESULT_BUCKET or bucket,
    )

    return {
        **result,
        "matched": result["counts"]["matched"],
        "added": result["counts"]["added"],
        "deleted": result["counts"]["deleted"],
    }


def read_uploaded_excel(file_bytes, key):
    engine = "xlrd" if key.lower().endswith(".xls") else "openpyxl"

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


def fetch_previous_drivers():
    return extract_previous_drivers(
        MOCK_GUIDEWIRE_POLICY_RESPONSE
    )


def extract_previous_drivers(policy_response):
    business_auto_line = policy_response.get(
        "BusinessAutoLine",
        {},
    )

    return deepcopy(business_auto_line.get("Drivers", []))


def normalize_text(value):
    if value is None:
        return ""

    return str(value).strip().lower()


def display_text(value):
    if value is None:
        return ""

    return str(value).strip()


def normalize_key(value):
    return re.sub(r"[^a-z0-9]", "", normalize_text(value))


def clean_license(license_no):
    return re.sub(
        r"[^a-zA-Z0-9]",
        "",
        normalize_text(license_no),
    )


def get_driver_field(driver, field_name):
    normalized_driver = {
        normalize_key(key): value
        for key, value in driver.items()
    }

    for alias in FIELD_ALIASES[field_name]:
        alias_key = normalize_key(alias)

        if alias_key in normalized_driver:
            return normalized_driver[alias_key]

    return None


def split_full_name(full_name):
    normalized_name = normalize_text(full_name)

    if not normalized_name:
        return "", ""

    name_parts = normalized_name.split()

    if len(name_parts) == 1:
        return name_parts[0], ""

    return name_parts[0], " ".join(name_parts[1:])


def split_display_name(full_name):
    display_name = display_text(full_name)

    if not display_name:
        return "", ""

    name_parts = display_name.split()

    if len(name_parts) == 1:
        return name_parts[0], ""

    return name_parts[0], " ".join(name_parts[1:])


def normalize_driver(driver):
    full_name = get_driver_field(driver, "full_name")
    parsed_first_name, parsed_last_name = split_full_name(
        full_name
    )

    first_name = normalize_text(
        get_driver_field(driver, "first_name")
    ) or parsed_first_name

    last_name = normalize_text(
        get_driver_field(driver, "last_name")
    ) or parsed_last_name

    return {
        "first_name": first_name,
        "last_name": last_name,
        "license_no": clean_license(
            get_driver_field(driver, "license_no")
        ),
        "state": normalize_text(
            get_driver_field(driver, "state")
        ),
    }


def format_driver_for_display(driver):
    full_name = get_driver_field(driver, "full_name")
    parsed_first_name, parsed_last_name = split_display_name(
        full_name
    )

    first_name = display_text(
        get_driver_field(driver, "first_name")
    ) or parsed_first_name

    last_name = display_text(
        get_driver_field(driver, "last_name")
    ) or parsed_last_name

    return {
        "first_name": first_name,
        "last_name": last_name,
        "license_no": display_text(
            get_driver_field(driver, "license_no")
        ),
        "state": display_text(
            get_driver_field(driver, "state")
        ),
    }


def calculate_match_score(driver1, driver2):
    if not driver1["license_no"] or not driver2["license_no"]:
        return 0

    if driver1["state"] != driver2["state"]:
        return 0

    if driver1["license_no"] == driver2["license_no"]:
        return 100

    return 0


def compare_driver_lists(previous_drivers, renewal_drivers):
    normalized_previous_drivers = [
        normalize_driver(driver)
        for driver in previous_drivers
    ]

    normalized_renewal_drivers = [
        normalize_driver(driver)
        for driver in renewal_drivers
    ]

    display_previous_drivers = [
        format_driver_for_display(driver)
        for driver in previous_drivers
    ]

    display_renewal_drivers = [
        format_driver_for_display(driver)
        for driver in renewal_drivers
    ]

    matched_previous = set()
    added_drivers = []
    matched_drivers = []

    for renewal_index, renewal in enumerate(
        normalized_renewal_drivers
    ):
        best_score = 0
        best_match_index = None

        for idx, previous in enumerate(
            normalized_previous_drivers
        ):
            if idx in matched_previous:
                continue

            score = calculate_match_score(renewal, previous)

            if score > best_score:
                best_score = score
                best_match_index = idx

        if best_score == 100:
            matched_previous.add(best_match_index)
            matched_drivers.append(
                {
                    **display_renewal_drivers[renewal_index],
                    "matching_score": best_score,
                }
            )
        else:
            added_drivers.append(
                display_renewal_drivers[renewal_index]
            )

    deleted_drivers = []

    for idx, previous in enumerate(normalized_previous_drivers):
        if idx not in matched_previous:
            deleted_drivers.append(display_previous_drivers[idx])

    return {
        "added_drivers": added_drivers,
        "deleted_drivers": deleted_drivers,
        "matched_drivers": matched_drivers,
    }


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
