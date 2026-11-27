from decimal import Decimal, InvalidOperation

from openpyxl import load_workbook


REPORT_HEADERS = (
    "SL. NO.",
    "District Name",
    "District Quota",
    "Applications Received",
    "Single Applications",
    "Couple Applications",
    "Approved Applications",
    "Rejected Applications",
)


def _normalize_value(value):
    if value is None:
        return ""

    text = " ".join(str(value).replace("\xa0", " ").split())
    if not text:
        return ""

    try:
        number = Decimal(text.replace(",", ""))
    except InvalidOperation:
        return text

    if number == number.to_integral_value():
        return str(int(number))
    return format(number.normalize(), "f")


def _normalize_row(row):
    normalized = tuple(_normalize_value(value) for value in row)

    if len(normalized) == len(REPORT_HEADERS) - 1 and normalized[0].casefold() == "total":
        normalized = ("", *normalized)

    return normalized


def _read_excel_report_rows(excel_path):
    workbook = load_workbook(excel_path, read_only=True, data_only=True)
    try:
        for worksheet in workbook.worksheets:
            rows = list(worksheet.iter_rows(values_only=True))
            for header_index, row in enumerate(rows):
                normalized_header = tuple(
                    _normalize_value(value) for value in row[:len(REPORT_HEADERS)]
                )
                if normalized_header != REPORT_HEADERS:
                    continue

                report_rows = []
                for values in rows[header_index + 1:]:
                    normalized_row = _normalize_row(values[:len(REPORT_HEADERS)])
                    if any(normalized_row):
                        report_rows.append(normalized_row)
                return report_rows
    finally:
        workbook.close()

    raise AssertionError(
        f"Could not find the district-wise application headers in {excel_path}"
    )


def assert_application_report_matches_excel(displayed_rows, excel_path):
    normalized_displayed_rows = [
        _normalize_row(row)
        for row in displayed_rows
        if any(_normalize_value(value) for value in row)
    ]
    excel_rows = _read_excel_report_rows(excel_path)

    for row in normalized_displayed_rows + excel_rows:
        assert len(row) == len(REPORT_HEADERS), (
            f"Expected {len(REPORT_HEADERS)} report columns, got {len(row)}: {row}"
        )

    displayed_records = [
        row for row in normalized_displayed_rows if row[1].casefold() != "total"
    ]
    excel_records = [row for row in excel_rows if row[1].casefold() != "total"]
    assert displayed_records == excel_records, (
        "Displayed report rows do not match the Excel export. "
        f"Displayed: {displayed_records}; Excel: {excel_records}"
    )

    displayed_totals = [
        row for row in normalized_displayed_rows if row[1].casefold() == "total"
    ]
    excel_totals = [row for row in excel_rows if row[1].casefold() == "total"]
    if displayed_totals:
        assert displayed_totals == excel_totals, (
            "Displayed report total does not match the Excel export. "
            f"Displayed: {displayed_totals}; Excel: {excel_totals}"
        )