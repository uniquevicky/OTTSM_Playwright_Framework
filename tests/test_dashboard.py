from playwright.sync_api import expect

from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage
from config.settings import ADMIN_USERNAME, ADMIN_PASSWORD


def test_dashboard_overview(page):

    # Step 1: Login
    login = LoginPage(page)
    login.open()

    login.enter_username(ADMIN_USERNAME)
    login.enter_password(ADMIN_PASSWORD)

    captcha = input("\nEnter CAPTCHA displayed in browser: ")
    login.enter_captcha(captcha)

    login.click_login()
    page.wait_for_url("**/dashboard", timeout=20000)

    # Step 2: Dashboard page
    dashboard = DashboardPage(page)

    dashboard.verify_dashboard_heading()
    dashboard.verify_filters_visible()

    # Step 3: Verify Important Dates
    dashboard.verify_important_dates()

    # Step 4: Filter Dashboard by District
    dashboard.select_district("Angul")

    with page.expect_response(
        lambda response: "/admin/dashboard_summary" in response.url
    ):
        dashboard.click_search()

    # Step 5: Verify all six statistics
    dashboard.verify_statistics_visible()

    print("\nDashboard overview test completed successfully.")
def test_dashboard_statistics_change_by_district(page):

    # Login
    login = LoginPage(page)
    login.open()
    login.enter_username(ADMIN_USERNAME)
    login.enter_password(ADMIN_PASSWORD)

    captcha = input("\nEnter CAPTCHA displayed in browser: ")
    login.enter_captcha(captcha)
    login.click_login()

    page.wait_for_url("**/dashboard", timeout=20000)

    dashboard = DashboardPage(page)

    # Get available districts
    district_options = dashboard.district_filter.locator("option").all()

    districts = [
        option.get_attribute("value")
        for option in district_options
        if option.get_attribute("value")
    ]

    assert len(districts) >= 2, "At least two districts are required"

    # Select first district
    first_district = districts[0]
    dashboard.district_filter.select_option(value=first_district)

    with page.expect_response(
        lambda response: "/admin/dashboard_summary" in response.url
        and response.request.method == "GET"
    ):
        dashboard.click_search()

    first_counts = dashboard.get_dashboard_statistics()

    print("\nFirst district:", first_district)
    print("First district statistics:", first_counts)

    # Select second district
    second_district = districts[1]
    dashboard.district_filter.select_option(value=second_district)

    with page.expect_response(
        lambda response: "/admin/dashboard_summary" in response.url
        and response.request.method == "GET"
    ):
        dashboard.click_search()

    second_counts = dashboard.get_dashboard_statistics()

    print("\nSecond district:", second_district)
    print("Second district statistics:", second_counts)

    # Compare statistics
    print("\nDistrict-wise statistics comparison:")

    for name in first_counts:
        print(
            f"{name}: "
            f"{first_counts[name]} -> {second_counts[name]}"
        )

    assert first_counts != second_counts, (
        "Dashboard statistics did not change after changing the district"
    )

def test_district_wise_application_report(page):

    # Step 1: Login
    login = LoginPage(page)
    login.open()
    login.enter_username(ADMIN_USERNAME)
    login.enter_password(ADMIN_PASSWORD)

    captcha = input("\nEnter CAPTCHA displayed in browser: ")
    login.enter_captcha(captcha)
    login.click_login()

    page.wait_for_url("**/dashboard", timeout=20000)

    # Step 2: Initialize Dashboard
    dashboard = DashboardPage(page)

    # Step 3: Verify report filters
    dashboard.verify_application_report_filters()

    # Step 4: Select filters
    dashboard.select_application_scheme("BNTYY 2026-27")
    dashboard.select_application_trip_group("2026-27")
    dashboard.select_application_district("Angul")

    # Step 5: Search report
    with page.expect_response(
        lambda response:
        "/admin/dailyDistrictwiseReport" in response.url
        and response.request.method == "POST"
    ):
        dashboard.search_application_report()

    # Step 6: Verify report
    dashboard.verify_application_report()
    dashboard.get_application_report_rows()

    print("\nDistrict-Wise Application test completed.")
    dashboard.download_and_verify_application_excel()
    print("Displayed application report matches the downloaded Excel file.")
    dashboard.download_and_verify_application_pdf()
    print("Displayed application report matches the downloaded PDF file.")
def test_district_wise_shortfall_report(page):
    login = LoginPage(page)
    dashboard = DashboardPage(page)

    login.open()
    login.enter_username(ADMIN_USERNAME)
    login.enter_password(ADMIN_PASSWORD)

    captcha = input("\nEnter CAPTCHA displayed in browser: ")
    login.enter_captcha(captcha)

    login.click_login()
    page.wait_for_url("**/dashboard")

    # Select report filters
    dashboard.select_shortfall_scheme("BNTYY 2026-27")
    dashboard.select_shortfall_trip_group("2026-27")

    # Wait for Trip dropdown options
    page.wait_for_function(
        """() => document.querySelectorAll('#sf_trip_id option').length > 1""",
        timeout=15000
    )

    dashboard.select_shortfall_trip("Ayodhya- Varanasi Trip-1")

    # Search report
    with page.expect_response(
        lambda response: response.request.method == "POST"
        and response.status == 200
    ) as response_info:
        dashboard.search_shortfall_report()

    response = response_info.value
    print("\nShort Fall API:", response.url)

    # Verify report
    report = dashboard.verify_shortfall_report()

    assert "No record found." not in report, (
        "Short Fall report returned no records."
    )
    dashboard.verify_shortfall_calculations()
    from pathlib import Path

    download_dir = Path("reports/downloads")
    download_dir.mkdir(parents=True, exist_ok=True)

    # Download Excel and capture server response
    with page.expect_response(
            lambda response: "export-district-wise-shortfall-excel" in response.url
                             or "shortfall" in response.url.lower()
    ) as response_info:
        dashboard.shortfall_excel_button.click()

    excel_response = response_info.value

    print("\nShort Fall Excel Export Status:", excel_response.status)

    assert excel_response.status == 200, (
        f"Excel export failed. Server returned HTTP {excel_response.status}"
    )

    # Download PDF
    with page.expect_download() as download_info:
        dashboard.shortfall_pdf_button.click()

    pdf_download = download_info.value
    pdf_path = download_dir / pdf_download.suggested_filename
    pdf_download.save_as(pdf_path)

    print(f"\nDownloaded PDF: {pdf_path}")

    dashboard.compare_shortfall_pdf(pdf_path)
def test_health_checkup_report(page):
    login_page = LoginPage(page)
    dashboard = DashboardPage(page)

    login_page.open()
    login_page.enter_username(ADMIN_USERNAME)
    login_page.enter_password(ADMIN_PASSWORD)

    captcha = input("\nEnter CAPTCHA displayed in browser: ")
    login_page.enter_captcha(captcha)
    login_page.click_login()

    expect(dashboard.dashboard_heading).to_be_visible()

    dashboard.verify_health_checkup_report_filters()

    dashboard.select_health_checkup_scheme("BNTYY 2026-27")
    dashboard.select_health_checkup_trip_group("2026-27")
    dashboard.select_health_checkup_trip("Ayodhya- Varanasi Trip-1")

    with page.expect_response(
        lambda response: "/admin/" in response.url
        and response.request.method == "POST"
        and response.status == 200
    ):
        dashboard.search_health_checkup_report()

    dashboard.verify_health_checkup_report()
    from pathlib import Path

    download_dir = Path("reports/downloads")
    download_dir.mkdir(parents=True, exist_ok=True)

    # Download Excel
    with page.expect_download() as download_info:
        dashboard.health_checkup_excel_button.click()

    excel_download = download_info.value
    excel_path = download_dir / excel_download.suggested_filename
    excel_download.save_as(excel_path)

    print(f"Excel downloaded: {excel_path}")

    # Download PDF
    with page.expect_download() as download_info:
        dashboard.health_checkup_pdf_button.click()

    pdf_download = download_info.value
    pdf_path = download_dir / pdf_download.suggested_filename
    pdf_download.save_as(pdf_path)

    print(f"PDF downloaded: {pdf_path}")

def test_attendance_report(page):
    login_page = LoginPage(page)
    dashboard = DashboardPage(page)

    # Login
    login_page.open()
    login_page.enter_username(ADMIN_USERNAME)
    login_page.enter_password(ADMIN_PASSWORD)

    captcha = input("\nEnter CAPTCHA displayed in browser: ")
    login_page.enter_captcha(captcha)
    login_page.click_login()

    expect(dashboard.dashboard_heading).to_be_visible()

    # Attendance report
    dashboard.select_attendance_scheme("BNTYY 2026-27")
    dashboard.select_attendance_trip_group("2026-27")
    dashboard.select_attendance_trip("Ayodhya- Varanasi Trip-3")

    dashboard.search_attendance_report()

    # Print and verify report
    report_rows = dashboard.verify_attendance_report()

    # Verify calculations
    dashboard.verify_attendance_calculations()

    print("\nPASS: Attendance report verified successfully.")

def test_attendance_report_excel_download(page):
    login_page = LoginPage(page)
    dashboard = DashboardPage(page)

    # Login
    login_page.open()
    login_page.enter_username(ADMIN_USERNAME)
    login_page.enter_password(ADMIN_PASSWORD)

    captcha = input("\nEnter CAPTCHA displayed in browser: ")
    login_page.enter_captcha(captcha)
    login_page.click_login()

    expect(dashboard.dashboard_heading).to_be_visible()

    # Select Attendance report filters
    dashboard.select_attendance_scheme("BNTYY 2026-27")
    dashboard.select_attendance_trip_group("2026-27")
    dashboard.select_attendance_trip("Ayodhya- Varanasi Trip-3")

    # Search report
    dashboard.search_attendance_report()

    # Verify report is displayed
    dashboard.verify_attendance_report()



    # Verify Excel export response
    with page.expect_response(
        lambda response: response.url.endswith(
            "/export-attendance-abstract-as-excel"
        )
        and response.request.method == "POST"
    ) as response_info:
        dashboard.attendance_excel_button.click()

    excel_response = response_info.value

    print("\nAttendance Excel Export Status:", excel_response.status)

    assert excel_response.status == 200, (
        f"Attendance Excel export failed. "
        f"HTTP Status: {excel_response.status}"
    )

def test_attendance_report_pdf_download(page):
    login_page = LoginPage(page)
    dashboard = DashboardPage(page)

    # Login
    login_page.open()
    login_page.enter_username(ADMIN_USERNAME)
    login_page.enter_password(ADMIN_PASSWORD)

    captcha = input("\nEnter CAPTCHA displayed in browser: ")
    login_page.enter_captcha(captcha)
    login_page.click_login()

    expect(dashboard.dashboard_heading).to_be_visible()

    # Select Attendance report filters
    dashboard.select_attendance_scheme("BNTYY 2026-27")
    dashboard.select_attendance_trip_group("2026-27")
    dashboard.select_attendance_trip("Ayodhya- Varanasi Trip-3")

    # Search report
    dashboard.search_attendance_report()
    dashboard.verify_attendance_report()

    # Verify PDF export response
    with page.expect_response(
        lambda response: response.url.endswith(
            "/export-attendance-abstract-as-pdf"
        )
        and response.request.method == "POST"
    ) as response_info:
        dashboard.attendance_pdf_button.click()

    pdf_response = response_info.value

    print("\nAttendance PDF Export Status:", pdf_response.status)

    assert pdf_response.status == 200, (
        f"Attendance PDF export failed. "
        f"HTTP Status: {pdf_response.status}"
    )

    print("\nPASS: Attendance PDF export response verified.")

