
from pages.login_page import LoginPage
from config.settings import ADMIN_USERNAME, ADMIN_PASSWORD


def test_valid_admin_login(page):

    login = LoginPage(page)

    # Open Admin Login page
    login.open()

    # Enter credentials
    login.enter_username(ADMIN_USERNAME)
    login.enter_password(ADMIN_PASSWORD)

    # Enter CAPTCHA manually
    captcha = input("\nEnter CAPTCHA displayed in browser: ")
    login.enter_captcha(captcha)

    # Submit login
    login.click_login()

    # Verify successful dashboard redirect
    page.wait_for_url("**/dashboard", timeout=20000)

    assert "/dashboard" in page.url

    print("\nAdmin login successful.")
    print("Dashboard URL:", page.url)


def test_invalid_username(page):

    from playwright.sync_api import expect

    login = LoginPage(page)
    login.open()

    login.enter_username("InvalidUser_123")
    login.enter_password(ADMIN_PASSWORD)

    captcha = input("\nEnter CAPTCHA displayed in browser: ")
    login.enter_captcha(captcha)

    login.click_login()

    # Verify the actual error dialog
    error_dialog = page.get_by_role("dialog", name="Error")

    expect(error_dialog).to_contain_text(
        "Admin user is not registered",
        timeout=15000
    )

    assert "/dashboard" not in page.url

    print("Invalid username validation working.")

    # Close error dialog
    error_dialog.get_by_role("button", name="OK").click()

def test_invalid_password(page):

    from playwright.sync_api import expect

    login = LoginPage(page)
    login.open()

    login.enter_username(ADMIN_USERNAME)
    login.enter_password("WrongPassword@123")

    captcha = input("\nEnter CAPTCHA displayed in browser: ")
    login.enter_captcha(captcha)

    login.click_login()

    # Verify error dialog appears
    error_dialog = page.get_by_role("dialog", name="Error")

    expect(error_dialog).to_be_visible(timeout=15000)

    # Capture actual application response
    error_message = error_dialog.inner_text()
    print("\nApplication error response:", error_message)

    assert "/dashboard" not in page.url

    error_dialog.get_by_role("button", name="OK").click()

    print("Invalid password validation working.")



def test_blank_login_fields(page):

    from playwright.sync_api import expect

    login = LoginPage(page)
    login.open()

    login.click_login()

    # Verify SweetAlert validation popup
    alert = page.locator(".swal2-popup")
    expect(alert).to_be_visible(timeout=10000)

    print("Blank field validation message:")
    print(alert.inner_text())

    # Verify the user remains on login page
    assert page.url.endswith("/admin_login")

    print("Blank login validation working.")




