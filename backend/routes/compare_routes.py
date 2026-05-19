import base64

from fastapi import APIRouter, File, HTTPException, UploadFile

try:
    from backend.models.request_models import CompareRequest
    from backend.services.guidewire_service import (
        fetch_previous_drivers,
        fetch_mock_previous_drivers,
    )
    from backend.services.comparison_service import (
        compare_driver_lists,
    )
    from backend.services.excel_service import (
        build_excel_report,
        build_report_dataframe,
        clean_uploaded_dataframe,
        dataframe_to_api_records,
        read_uploaded_excel,
    )
except ImportError:
    from models.request_models import CompareRequest
    from services.guidewire_service import (
        fetch_previous_drivers,
        fetch_mock_previous_drivers,
    )
    from services.comparison_service import compare_driver_lists
    from services.excel_service import (
        build_excel_report,
        build_report_dataframe,
        clean_uploaded_dataframe,
        dataframe_to_api_records,
        read_uploaded_excel,
    )

router = APIRouter()
ALLOWED_EXCEL_SUFFIXES = (".xlsx", ".xls")

@router.post("/compare-drivers")
def compare_drivers(request: CompareRequest):
    previous_drivers = fetch_previous_drivers()

    result = compare_driver_lists(
        previous_drivers,
        request.renewal_drivers
    )

    return result


@router.get("/mock-previous-drivers")
def get_mock_previous_drivers():
    return fetch_mock_previous_drivers()


@router.post("/compare-drivers-file")
async def compare_drivers_file(
    file: UploadFile = File(...)
):
    file_name = file.filename or ""

    if not file_name.lower().endswith(ALLOWED_EXCEL_SUFFIXES):
        raise HTTPException(
            status_code=400,
            detail=(
                "Upload an Excel file with a .xlsx or .xls extension."
            ),
        )

    file_bytes = await file.read()

    if not file_bytes:
        raise HTTPException(
            status_code=400,
            detail="The uploaded Excel file is empty.",
        )

    try:
        df = read_uploaded_excel(file_bytes, file_name)
        df, dropped_columns = clean_uploaded_dataframe(df)
    except ImportError as exc:
        raise HTTPException(
            status_code=500,
            detail=(
                "Missing Excel dependency. Ensure both `openpyxl` "
                "and `xlrd` are installed on the backend."
            ),
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=(
                "Unable to read the uploaded Excel file: "
                f"{exc}"
            ),
        ) from exc

    if df.empty:
        raise HTTPException(
            status_code=400,
            detail=(
                "The uploaded Excel file does not contain any "
                "usable driver rows after cleanup."
            ),
        )

    renewal_drivers = dataframe_to_api_records(df)
    previous_drivers = fetch_previous_drivers()
    comparison_result = compare_driver_lists(
        previous_drivers,
        renewal_drivers,
    )
    report_df = build_report_dataframe(comparison_result)
    excel_bytes = build_excel_report(report_df)

    return {
        "source_file_name": file_name,
        "counts": {
            "renewal_rows": len(df),
            "matched": len(comparison_result["matched_drivers"]),
            "added": len(comparison_result["added_drivers"]),
            "deleted": len(comparison_result["deleted_drivers"]),
        },
        "dropped_columns": dropped_columns,
        "report_rows": report_df.to_dict(orient="records"),
        "excel_file_name": "driver_comparison_report.xlsx",
        "excel_base64": base64.b64encode(excel_bytes).decode("utf-8"),
    }
