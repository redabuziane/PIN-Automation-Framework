import os

from dotenv import load_dotenv
from playwright.sync_api import sync_playwright, expect

load_dotenv()


def test_ast_account_search():

    ast_url = os.getenv("AST_URL")
    username = os.getenv("AST_USERNAME")
    password = os.getenv("AST_PASSWORD")
    account_number = os.getenv("AST_ACCOUNT_NUMBER")

    assert ast_url, "AST_URL is missing"
    assert username, "AST_USERNAME is missing"
    assert password, "AST_PASSWORD is missing"
    assert account_number, "AST_ACCOUNT_NUMBER is missing"

    with sync_playwright() as playwright:

        browser = playwright.chromium.launch(
            headless=False,
            slow_mo=500
        )

        context = browser.new_context(
            http_credentials={
                "username": username,
                "password": password
            }
        )

        page = context.new_page()

        try:
            # Step 1: Open AST
            print("Opening AST...")
            page.goto(ast_url)

            # Step 2: Verify AST page
            expect(
                page.get_by_text(
                    "Profile Search Tool",
                    exact=True
                )
            ).to_be_visible(timeout=15000)

            print("AST authentication successful!")

            # Step 3: Enter account number
            print("Entering test account number...")

            account_field = page.get_by_label(
                "Account number or phone number"
            )

            account_field.fill(account_number)

            # Step 4: Click Search
            print("Searching for account...")

            page.get_by_role(
                "button",
                name="Search",
                exact=True
            ).click()

            # Step 5: Verify search results
            print("Checking search results...")

            expect(
                page.get_by_text(
                    "Search results",
                    exact=False
                )
            ).to_be_visible(timeout=15000)

            print("Search results displayed successfully!")

            # Step 6: Select the account
            print("Selecting the account...")

            account_link = page.locator(
                "div.sectionContent"
            ).get_by_role(
                "link"
            ).filter(
                visible=True
            ).first

            expect(account_link).to_be_visible(timeout=15000)

            account_link.click()

            # Step 7: Verify client information
            print("Opening client information...")

            expect(
                page.get_by_text(
                    "Client information",
                    exact=True
                )
            ).to_be_visible(timeout=15000)

            print("Client information opened successfully!")

                         # Step 8: Locate Login as Customer button
            print("Looking for Bell login button...")

            bell_button = page.get_by_text(
                "Login as Customer (Web)",
                exact=True
            ).filter(visible=True).first

            expect(bell_button).to_be_visible(
                timeout=15000
            )

            print("Bell login button found!")

            # Step 9: Click and capture new Bell tab
            print("Opening Bell website...")

            with context.expect_page(timeout=30000) as new_page_info:
                bell_button.click()

            # Step 10: Wait for Bell website
            bell_page = new_page_info.value

            print("Waiting for Bell website...")

            # Wait until the new tab leaves about:blank
            bell_page.wait_for_url(
                lambda url: url != "about:blank",
                timeout=30000
            )

            # Wait for the page to load
            bell_page.wait_for_load_state(
                "domcontentloaded",
                timeout=30000
            )

            print("Bell website loaded!")
            print("Bell URL:", bell_page.url)
            # Step 11: Handle cookie banner
            print("Checking cookie banner...")

            cookie_close = bell_page.get_by_role(
                "button",
                name="Close",
                exact=True
            )

            if cookie_close.count() == 1 and cookie_close.is_visible():
                cookie_close.click()
                print("Cookie banner closed!")
            else:
                print("Cookie close button not found.")
            # Step 12: Dismiss tailored marketing popup
            print("Checking tailored marketing popup...")

            maybe_later_button = bell_page.locator("#btnNo")

            if maybe_later_button.is_visible():
                maybe_later_button.click()

                print("Marketing popup dismissed!")
            else:
                print("Marketing popup not displayed.")
            # Step 13: Open My profile
            print("Opening My profile...")

            my_profile = bell_page.locator(
                "#mybell_gc_SEC_MY_SERVICES_PROFILE"
            )

            expect(my_profile).to_be_visible(
                timeout=15000
            )

            my_profile.click()

            print("My profile menu opened!")
            # Step 14: Select MyBell
            print("Selecting MyBell...")

            mybell_option = bell_page.locator(
                "#mybell_gc_SEC_MY_PROFILE"
            )

            expect(mybell_option).to_be_visible(
                timeout=15000
            )

            mybell_option.click()

            print("MyBell profile selected!")
            # Step 15: Verify Profile information
            print("Checking Profile information page...")

            profile_heading = bell_page.get_by_role(
                "heading",
                name="Profile information",
                exact=True
            )

            expect(profile_heading).to_be_visible(
                timeout=30000
            )

            print("Profile information page opened!")
            # Step 16: Open PIN management
            print("Looking for PIN Edit button...")

            pin_edit_button = bell_page.locator(
                "#myProfile_editDigitalPin"
            )

            expect(pin_edit_button).to_be_visible(
                timeout=15000
            )

            print("PIN Edit button found!")

            pin_edit_button.click()

            print("PIN Edit button clicked!")

            # Verify PIN management page
            pin_heading = bell_page.get_by_text(
                "Manage Personal Identification Number (PIN)",
                exact=True
            )

            expect(pin_heading).to_be_visible(
                timeout=15000
            )

            print("PIN management page opened successfully!")
            # Step 17: Reveal existing PIN
            print("Checking existing PIN...")
            # Locate the Current PIN input
            current_pin_input = bell_page.locator("#currentPin")
            expect(current_pin_input).to_be_visible(
                timeout=15000
            )

            # Reveal the PIN using the button's accessible name
            show_button = bell_page.get_by_role(
                "button",
                name="Show Current PIN",
                exact=True
            )

            expect(show_button).to_be_visible(
                timeout=15000
            )

            show_button.click()

            print("Current PIN SHOW button clicked!")

            # Verify that the PIN is revealed
            expect(current_pin_input).to_have_attribute(
                "type",
                "text",
                timeout=15000
            )

            # Read and validate the existing PIN
            existing_pin = current_pin_input.input_value()

            assert (
                len(existing_pin) == 4
                and existing_pin.isdigit()
            ), "Current PIN is not a valid four-digit value"

            print("Current PIN retrieved successfully!")
            print("PIN length:", len(existing_pin))
            print("PIN:", existing_pin)



        finally:
            browser.close()
            print("Browser closed successfully!")