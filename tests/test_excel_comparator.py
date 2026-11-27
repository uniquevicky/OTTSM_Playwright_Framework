from openpyxl import Workbook
import pytest

from utils.excel_comparator import assert_application_report_matches_excel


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
ANGUL_ROW = ("1", "Angul", "218", "469", "399", "70", "460", "8")
TOTAL_ROW = ("", "Total", "218", "469", "399", "70", "460", "8")


def create_application_report_excel(file_path):
    workbook = Workbook()
    workbook.active.title = "Worksheet"
    worksheet = workbook.create_sheet("District Wise Application")
    worksheet.append(["District Wise Application"])
    worksheet.append([])
    worksheet.append(REPORT_HEADERS)
    worksheet.append(ANGUL_ROW)
    worksheet.append(TOTAL_ROW)
    workbook.save(file_path)


def test_application_report_rows_match_excel_without_visible_total(tmp_path):
    excel_path = tmp_path / "application_report.xlsx"
    create_application_report_excel(excel_path)

    assert_application_report_matches_excel([ANGUL_ROW], excel_path)


def test_application_report_rows_match_excel_with_visible_total(tmp_path):
    excel_path = tmp_path / "application_report.xlsx"
    create_application_report_excel(excel_path)
    visible_total = ("Total", "218", "469", "399", "70", "460", "8")

    assert_application_report_matches_excel([ANGUL_ROW, visible_total], excel_path)


def test_application_report_comparison_fails_for_different_values(tmp_path):
    excel_path = tmp_path / "application_report.xlsx"
    create_application_report_excel(excel_path)
    incorrect_row = ("1", "Angul", "218", "470", "399", "70", "460", "8")

    with pytest.raises(AssertionError, match="Displayed report rows do not match"):
        assert_application_report_matches_excel([incorrect_row], excel_path)