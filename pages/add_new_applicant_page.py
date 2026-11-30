
from playwright.sync_api import expect


class AddNewApplicantPage:

    def __init__(self, page):
        self.page = page

        # Page heading
        self.page_heading = page.locator("main .pagetitle h1")

        # Scheme dropdown
        self.scheme_dropdown = page.locator("#scheme_id")

        # Trip Group dropdown
        self.trip_group_container = page.locator("#group_select")
        self.trip_group_dropdown = page.locator("#trip_group_id")

        # Application Type dropdown
        self.application_type_container = page.locator("#applicantion_select")
        self.application_type_dropdown = page.locator("#selector_tab")

        # Applicant form
        self.applicant_form = page.locator(".apl_form_data")

    def verify_page_heading(self):
        expect(self.page_heading).to_have_text("New Applicant Form")

    def verify_scheme_options(self):
        options = self.scheme_dropdown.locator("option")
        option_count = options.count() - 1

        print(f"\nTotal available schemes: {option_count}")

        scheme_names = options.all_text_contents()[1:]
        print("Available schemes:", scheme_names)

        assert option_count >= 1, "No schemes available"

        expect(self.scheme_dropdown).to_contain_text("BNTYY 2026-27")

    def select_scheme(self, scheme_name):
        self.scheme_dropdown.select_option(label=scheme_name)

    def verify_trip_group_and_application_type(self):
        expect(self.trip_group_container).to_be_visible()
        expect(self.trip_group_dropdown).to_be_visible()

        expect(self.application_type_container).to_be_visible()
        expect(self.application_type_dropdown).to_be_visible()

    def verify_trip_group_options(self):
        options = self.trip_group_dropdown.locator("option")
        trip_groups = options.all_text_contents()[1:]

        print("\nAvailable Trip Groups:", trip_groups)

        assert len(trip_groups) > 0, "No trip groups available"

    def verify_application_type_options(self):
        options = self.application_type_dropdown.locator("option")
        application_types = options.all_text_contents()[1:]

        print("\nAvailable Application Types:", application_types)

        assert "Individual" in application_types
        assert "Couple" in application_types
