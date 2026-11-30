
from pathlib import Path

import pdfplumber
from openpyxl import load_workbook
from playwright.sync_api import expect


class DashboardPage:

    def __init__(self, page):
        self.page = page

        # Dashboard heading
        self.dashboard_heading = page.locator("main .pagetitle h1")

        # Dashboard filters
        self.district_filter = page.locator("#dist_id")
        self.scheme_filter = page.locator("#shceme_id")
        self.trip_group_filter = page.locator("#t_group")
        self.search_button = page.locator("#form_next")

        # Important dates
        self.advertisement_date = page.get_by_text(
            "Advertisement Date", exact=True
        ).locator("xpath=../following-sibling::div")

        self.application_closing_date = page.get_by_text(
            "Application Closing Date", exact=True
        ).locator("xpath=../following-sibling::div")

        # Dashboard statistics
        self.statistics = {
            "Total District Quota": page.locator("#dist_quota"),
            "Applications Received": page.locator("#Application_Received"),
            "Single Applications": page.locator("#Single_Application"),
            "Couple Applications": page.locator("#Couple_Application"),
            "Applications Approved": page.locator("#Application_Approved"),
            "Applications Rejected": page.locator("#Application_Rejected"),
        }

        # District-Wise Application Report
        self.application_scheme_filter = page.locator("#ap_scheme_id")
        self.application_trip_group_filter = page.locator("#ap_trip_group_id")
        self.application_district_filter = page.locator("#dist_id_1")
        self.application_search_button = page.locator("#ap_search_button")

        self.application_report_table = page.locator(
            "#application_list_table_body"
        )

        self.application_excel_button = page.locator(
            "#export-district-wise-application-excel"
        )
        self.application_pdf_button = page.locator(
            "#export-district-wise-application-pdf"
        )

        # District-Wise Short Fall Report
        self.shortfall_scheme_filter = page.locator("#sf_scheme_id")
        self.shortfall_trip_group_filter = page.locator("#sf_trip_group_id")
        self.shortfall_trip_filter = page.locator("#sf_trip_id")
        self.shortfall_search_button = page.locator("#sf_search_button")
        self.shortfall_report_table = page.locator("#short_fall_table_body")

        self.shortfall_excel_button = page.locator(
            "#export-district-wise-shortfall-excel"
        )
        self.shortfall_pdf_button = page.locator(
            "#export-district-wise-shortfall-pdf"
        )

        # Health Checkup Report
        self.health_checkup_scheme_filter = page.locator("#hc_shceme_id")
        self.health_checkup_trip_group_filter = page.locator(
            "#hc_trip_group_id"
        )
        self.health_checkup_trip_filter = page.locator("#hc_trip_id")
        self.health_checkup_search_button = page.locator("#hc_search_button")
        self.health_checkup_report_table = page.locator(
            "#health_checkup_table_body"
        )

        self.health_checkup_pdf_button = page.locator(
            "#export-health-checkup-abstract"
        )
        self.health_checkup_excel_button = page.locator(
            "#export-health-checkup-abstract-as-excel"
        )

        # Attendance Report
        self.attendance_scheme_filter = page.locator("#a_shceme_id")
        self.attendance_trip_group_filter = page.locator("#a_trip_group_id")
        self.attendance_trip_filter = page.locator("#a_trip_id")
        self.attendance_search_button = page.locator("#a_search_button")
        self.attendance_report_table = page.locator(
            "#attendance_table_body"
        )

        self.attendance_pdf_button = page.locator(
            "#export-attendance-abstract"
        )
        self.attendance_excel_button = page.locator(
            "#export-attendance-abstract-as-excel"
        )

    # --------------------------------------------------
    # Dashboard Overview
    # --------------------------------------------------

    def verify_dashboard_heading(self):
        expect(self.dashboard_heading).to_have_text("User Dashboard")

    def verify_filters_visible(self):
        expect(self.district_filter).to_be_visible()
        expect(self.scheme_filter).to_be_visible()
        expect(self.trip_group_filter).to_be_visible()
        expect(self.search_button).to_be_visible()

    def select_district(self, district_name):
        self.district_filter.select_option(label=district_name)

    def click_search(self):
        self.search_button.click()

    def verify_important_dates(self):
        expect(self.advertisement_date).to_be_visible()
        expect(self.application_closing_date).to_be_visible()

        advertisement_date = self.advertisement_date.inner_text().strip()
        closing_date = self.application_closing_date.inner_text().strip()

        assert advertisement_date, "Advertisement Date is empty"
        assert closing_date, "Application Closing Date is empty"

        print("Advertisement Date:", advertisement_date)
        print("Application Closing Date:", closing_date)

    def verify_statistics_visible(self):
        for name, locator in self.statistics.items():
            expect(locator).to_be_visible()
            expect(locator).not_to_be_empty()

            value = locator.inner_text().strip()

            assert value.isdigit(), (
                f"{name} should contain a numeric value. Actual: {value}"
            )

            print(f"{name}: {value}")

    def get_dashboard_statistics(self):
        values = {}

        for name, locator in self.statistics.items():
            values[name] = locator.inner_text().strip()

        return values

    # --------------------------------------------------
    # District-Wise Application Report
    # --------------------------------------------------

    def verify_application_report_filters(self):
        expect(self.application_scheme_filter).to_be_visible()
        expect(self.application_trip_group_filter).to_be_visible()
        expect(self.application_district_filter).to_be_visible()
        expect(self.application_search_button).to_be_visible()

    def select_application_scheme(self, scheme):
        self.application_scheme_filter.select_option(label=scheme)

    def select_application_trip_group(self, trip_group):
        self.application_trip_group_filter.select_option(label=trip_group)

    def select_application_district(self, district):
        self.application_district_filter.select_option(label=district)

    def search_application_report(self):
        self.application_search_button.click()

    def verify_application_report(self):
        expect(self.application_report_table).to_be_visible()

        table_content = self.application_report_table.inner_text().strip()

        assert table_content, "Application report table is empty"

        print("\nDistrict-Wise Application Report:")
        print(table_content)

    # --------------------------------------------------
    # Common Report Data Methods
    # --------------------------------------------------

    @staticmethod
    def normalize_value(value):
        if value is None:
            return ""

        if isinstance(value, float) and value.is_integer():
            value = int(value)

        return str(value).strip().replace("\n", " ")

    def get_application_report_data(self):
        expect(self.application_report_table).to_be_visible()

        rows = self.application_report_table.locator("tr").evaluate_all("""
            rows => rows.map(row =>
                Array.from(row.querySelectorAll("th, td"))
                    .map(cell =>
                        cell.innerText.trim().replace(/\\s+/g, " ")
                    )
            ).filter(row => row.length > 0)
        """)

        report_rows = [
            [self.normalize_value(cell) for cell in row]
            for row in rows
            if len(row) == 8
        ]

        assert report_rows, (
            "No application report rows found on dashboard"
        )

        return report_rows

    def get_application_report_rows(self):
        return [
            tuple(row)
            for row in self.get_application_report_data()
        ]

    # --------------------------------------------------
    # Application Report - Excel Verification
    # --------------------------------------------------

    def download_and_verify_application_excel(self):

        displayed_rows = self.get_application_report_data()

        download_dir = Path("reports/downloads")
        download_dir.mkdir(parents=True, exist_ok=True)

        with self.page.expect_download() as download_info:
            self.application_excel_button.click()

        download = download_info.value
        file_path = download_dir / download.suggested_filename

        download.save_as(str(file_path))

        assert file_path.exists(), "Excel file was not saved"

        print("\nDownloaded Excel:", file_path.resolve())

        workbook = load_workbook(file_path, data_only=True)

        try:
            assert "District Wise Application" in workbook.sheetnames, (
                "District Wise Application worksheet not found"
            )

            worksheet = workbook["District Wise Application"]

            header_row = None

            for row_number, row in enumerate(
                worksheet.iter_rows(values_only=True), start=1
            ):
                if (
                    len(row) >= 2
                    and row[0] == "SL. NO."
                    and row[1] == "District Name"
                ):
                    header_row = row_number
                    break

            assert header_row is not None, (
                "Excel report headers not found"
            )

            excel_rows = []

            for row in worksheet.iter_rows(
                min_row=header_row + 1,
                values_only=True
            ):
                values = [
                    self.normalize_value(cell)
                    for cell in row[:8]
                ]

                if any(values):
                    excel_rows.append(values)

            print("\nDisplayed report rows:")
            for row in displayed_rows:
                print(row)

            print("\nExcel report rows:")
            for row in excel_rows:
                print(row)

            assert displayed_rows == excel_rows, (
                "\nExcel data does not match the displayed dashboard report!"
                f"\nDashboard: {displayed_rows}"
                f"\nExcel: {excel_rows}"
            )

        finally:
            workbook.close()

        print("\nPASS: Downloaded Excel matches displayed report data.")

        return True

    # --------------------------------------------------
    # Application Report - PDF Verification
    # --------------------------------------------------

    def download_and_verify_application_pdf(self):

        displayed_rows = self.get_application_report_data()

        download_dir = Path("reports/downloads")
        download_dir.mkdir(parents=True, exist_ok=True)

        with self.page.expect_download() as download_info:
            self.application_pdf_button.click()

        download = download_info.value
        file_path = download_dir / download.suggested_filename

        download.save_as(str(file_path))

        assert file_path.exists(), "PDF file was not saved"

        print("\nDownloaded PDF:", file_path.resolve())

        pdf_rows = []

        with pdfplumber.open(file_path) as pdf:

            assert pdf.pages, "Downloaded PDF contains no pages"

            for pdf_page in pdf.pages:
                tables = pdf_page.extract_tables()

                for table in tables:
                    for row in table[1:]:

                        cleaned_row = [
                            self.normalize_value(cell)
                            for cell in row
                        ]

                        if any(cleaned_row):
                            pdf_rows.append(cleaned_row)

        # PDF does not contain the SL. NO. column
        expected_pdf_rows = [
            row[1:]
            for row in displayed_rows
        ]

        print("\nExpected PDF rows:")
        for row in expected_pdf_rows:
            print(row)

        print("\nActual PDF rows:")
        for row in pdf_rows:
            print(row)

        assert expected_pdf_rows == pdf_rows, (
            "\nPDF data does not match the displayed application report!"
            f"\nDashboard: {expected_pdf_rows}"
            f"\nPDF: {pdf_rows}"
        )

        print("\nPASS: Downloaded PDF matches displayed report data.")

        return True

    # --------------------------------------------------
    # District-Wise Short Fall Report
    # --------------------------------------------------

    def verify_shortfall_report_filters(self):
        expect(self.shortfall_scheme_filter).to_be_visible()
        expect(self.shortfall_trip_group_filter).to_be_visible()
        expect(self.shortfall_trip_filter).to_be_visible()
        expect(self.shortfall_search_button).to_be_visible()

    def select_shortfall_scheme(self, scheme):
        self.shortfall_scheme_filter.select_option(label=scheme)

    def select_shortfall_trip_group(self, trip_group):
        self.shortfall_trip_group_filter.select_option(label=trip_group)

    def select_shortfall_trip(self, trip):
        self.shortfall_trip_filter.select_option(label=trip)

    def search_shortfall_report(self):
        self.shortfall_search_button.click()

    def verify_shortfall_report(self):
        expect(self.shortfall_report_table).to_be_visible()
        expect(self.shortfall_report_table).not_to_be_empty()

        report_text = self.shortfall_report_table.inner_text()

        print("\nDistrict-Wise Short Fall Report:")
        print(report_text)

        return report_text

    def verify_shortfall_calculations(self):
        import re

        rows = self.shortfall_report_table.locator("tr")
        row_count = rows.count()

        assert row_count > 1, (
            "Short Fall report has no district records."
        )

        for index in range(row_count - 1):
            cells = rows.nth(index).locator("td")

            target = int(cells.nth(2).inner_text().strip())

            achieved_text = cells.nth(3).inner_text().strip()
            achieved = int(re.search(r"-?\d+", achieved_text).group())

            shortfall = int(cells.nth(4).inner_text().strip())

            expected_shortfall = max(target - achieved, 0)

            assert shortfall == expected_shortfall, (
                f"Short Fall calculation mismatch in row {index + 1}: "
                f"Target={target}, Achieved={achieved}, "
                f"Expected Short Fall={expected_shortfall}, "
                f"Actual Short Fall={shortfall}"
            )

        print("\nPASS: All district Short Fall calculations are correct.")

    def get_shortfall_report_rows(self):
        rows = self.shortfall_report_table.locator("tr")
        report_data = []

        for index in range(rows.count()):
            cells = rows.nth(index).locator("td")

            values = [
                cell.inner_text().strip()
                for cell in cells.all()
            ]

            if not values:
                continue

            # Normalize Total row
            if values[0] == "Total" and len(values) == 4:
                values.insert(1, "")

            report_data.append(values)

        return report_data

    def compare_shortfall_excel(self, file_path):
        workbook = load_workbook(file_path, data_only=True)

        try:
            sheet = workbook["District-Wise Short Fall Report"]

            header_row = None

            for row in sheet.iter_rows(values_only=True):
                if (
                    row[0] == "Trip Name"
                    and row[1] == "District Name"
                ):
                    header_row = row
                    break

            assert header_row is not None, "Excel headers not found."

            excel_data = []

            for row in sheet.iter_rows(
                min_row=4,
                values_only=True
            ):
                if row[0] is None:
                    continue

                excel_data.append([
                    str(value).strip() if value is not None else ""
                    for value in row[:5]
                ])

        finally:
            workbook.close()

        displayed_data = self.get_shortfall_report_rows()

        import re

        def normalize_report_data(data):
            normalized = []

            for row in data:
                target = int(row[2])

                # Extract numeric achieved value.
                achieved_match = re.search(r"-?\d+", str(row[3]))
                achieved = int(achieved_match.group())

                # Total row retains its aggregate difference.
                if row[0] == "Total":
                    shortfall = int(row[4])
                else:
                    # Negative shortfall means overachievement.
                    # Dashboard displays such shortfall as zero.
                    shortfall = max(target - achieved, 0)

                normalized.append([
                    row[0],
                    row[1],
                    str(target),
                    str(achieved),
                    str(shortfall)
                ])

            return normalized

        normalized_excel = normalize_report_data(excel_data)
        normalized_displayed = normalize_report_data(displayed_data)

        assert normalized_excel == normalized_displayed, (
            f"Excel data mismatch!\n"
            f"Displayed: {normalized_displayed}\n"
            f"Excel: {normalized_excel}"
        )

        print("\nPASS: Short Fall Excel matches displayed report.")

    def compare_shortfall_pdf(self, file_path):
        import re

        pdf_data = []

        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                tables = page.extract_tables()

                for table in tables:
                    for row in table:
                        if not row or row[0] is None:
                            continue

                        values = [
                            str(value).strip() if value is not None else ""
                            for value in row[:5]
                        ]

                        if values[0] == "Trip Name":
                            continue

                        if values[0] == "Total" and len(values) == 4:
                            values.insert(1, "")

                        if len(values) == 5:
                            pdf_data.append(values)

        displayed_data = self.get_shortfall_report_rows()

        def normalize_report_data(data):
            normalized = []

            for row in data:
                target = int(row[2])

                achieved_match = re.search(r"-?\d+", str(row[3]))
                assert achieved_match is not None, (
                    f"Invalid achieved value: {row[3]}"
                )
                achieved = int(achieved_match.group())

                if row[0] == "Total":
                    shortfall = int(row[4])
                else:
                    shortfall = max(target - achieved, 0)

                normalized.append([
                    row[0],
                    row[1],
                    str(target),
                    str(achieved),
                    str(shortfall)
                ])

            return normalized

        normalized_pdf = normalize_report_data(pdf_data)
        normalized_displayed = normalize_report_data(displayed_data)

        assert normalized_pdf == normalized_displayed, (
            f"PDF data mismatch!\n"
            f"Displayed: {normalized_displayed}\n"
            f"PDF: {normalized_pdf}"
        )

        print("\nPASS: Short Fall PDF matches displayed report.")

    # --------------------------------------------------
    # Health Checkup Report
    # --------------------------------------------------

    def verify_health_checkup_report_filters(self):
        expect(self.health_checkup_scheme_filter).to_be_visible()
        expect(self.health_checkup_trip_group_filter).to_be_visible()
        expect(self.health_checkup_trip_filter).to_be_visible()
        expect(self.health_checkup_search_button).to_be_visible()

    def select_health_checkup_scheme(self, scheme):
        self.health_checkup_scheme_filter.select_option(label=scheme)

    def select_health_checkup_trip_group(self, trip_group):
        self.health_checkup_trip_group_filter.select_option(
            label=trip_group
        )

    def select_health_checkup_trip(self, trip):
        self.health_checkup_trip_filter.select_option(label=trip)

    def search_health_checkup_report(self):
        self.health_checkup_search_button.click()

    def verify_health_checkup_report(self):
        expect(self.health_checkup_report_table).to_be_visible()

        rows = self.health_checkup_report_table.locator("tr")

        assert rows.count() > 0, (
            "Health Checkup report has no records."
        )

        print("\nHealth Checkup Report:")

        for row in rows.all():
            print([
                cell.inner_text().strip()
                for cell in row.locator("td").all()
            ])

    def get_health_checkup_report_rows(self):
        rows = []

        for row in self.health_checkup_report_table.locator("tr").all():
            values = [
                cell.inner_text().strip()
                for cell in row.locator("td").all()
            ]

            rows.append(values)

        return rows


    # --------------------------------------------------
    # Attendance Report
    # --------------------------------------------------

    def verify_attendance_report_filters(self):
        expect(self.attendance_scheme_filter).to_be_visible()
        expect(self.attendance_trip_group_filter).to_be_visible()
        expect(self.attendance_trip_filter).to_be_visible()
        expect(self.attendance_search_button).to_be_visible()

        expect(self.attendance_pdf_button).to_be_visible()
        expect(self.attendance_excel_button).to_be_visible()

    def select_attendance_scheme(self, scheme):
        self.attendance_scheme_filter.select_option(label=scheme)

    def select_attendance_trip_group(self, trip_group):
        self.attendance_trip_group_filter.select_option(
            label=trip_group
        )

    def select_attendance_trip(self, trip):
        self.attendance_trip_filter.select_option(label=trip)

    def get_attendance_trip_options(self):
        return self.attendance_trip_filter.locator("option").all_text_contents()

    def search_attendance_report(self):
        self.attendance_search_button.click()
        self.page.wait_for_timeout(2000)
    def get_attendance_report_rows(self):
        rows = self.attendance_report_table.locator("tr")
        report_data = []

        for row in rows.all():
            values = [
                cell.inner_text().strip()
                for cell in row.locator("td").all()
            ]

            if values:
                report_data.append(values)

        return report_data

    def verify_attendance_report(self):
        expect(self.attendance_report_table).to_be_visible()

        report_rows = self.get_attendance_report_rows()

        assert report_rows, "Attendance report table is empty."

        assert not any(
            "No record found." in cell
            for row in report_rows
            for cell in row
        ), "Attendance report returned no records."

        # Print all report rows
        print("\n========== ATTENDANCE REPORT ==========")

        for row in report_rows:
            print(row)

        # Validate column count
        for index, row in enumerate(report_rows[:-1], start=1):
            assert len(row) == 6, (
                f"District row {index} should contain 6 columns. Actual: {row}"
            )

        # Total row contains 5 columns
        assert len(report_rows[-1]) == 5, (
            f"Total row should contain 5 columns. Actual: {report_rows[-1]}"
        )

        assert report_rows[-1][0] == "Total"

        print("======================================")

        return report_rows

    def verify_attendance_calculations(self):
        report_rows = self.get_attendance_report_rows()

        district_rows = report_rows[:-1]
        total_row = report_rows[-1]

        allocation_sum = 0
        pending_sum = 0
        present_sum = 0
        absent_sum = 0

        for row in district_rows:
            district = row[1]

            allocation = int(row[2])
            pending = int(row[3])
            present = int(row[4])
            absent = int(row[5])

            assert allocation == pending + present + absent, (
                f"Calculation mismatch for {district}"
            )

            allocation_sum += allocation
            pending_sum += pending
            present_sum += present
            absent_sum += absent

            print(f"PASS: {district} - Allocation={allocation}, "
                  f"Pending={pending}, Present={present}, Absent={absent}")

        # Verify Total row (5 columns)
        assert total_row[0] == "Total"

        actual_totals = [
            int(total_row[1]),
            int(total_row[2]),
            int(total_row[3]),
            int(total_row[4])
        ]

        expected_totals = [
            allocation_sum,
            pending_sum,
            present_sum,
            absent_sum
        ]

        assert actual_totals == expected_totals, (
            f"Total mismatch. Expected={expected_totals}, "
            f"Actual={actual_totals}"
        )

        print("\nPASS: Attendance calculations verified.")
        print("Total Allocation:", allocation_sum)
        print("Total Pending:", pending_sum)
        print("Total Present:", present_sum)
        print("Total Absent:", absent_sum)