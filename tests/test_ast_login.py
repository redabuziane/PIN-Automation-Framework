import os

from dotenv import load_dotenv
from playwright.sync_api import sync_playwright, expect

# Load credentials from .env
load_dotenv()


def test_ast_login():

    # Get AST configuration
    ast_url = os.getenv("AST_URL")
    username = os.getenv("AST_USERNAME")
    password = os.getenv("AST_PASSWORD")

    # Verify configuration
    assert ast_url, "AST_URL is missing"
    assert username, "AST_USERNAME is missing"
    assert password, "AST_PASSWORD is missing"

    # Start Playwright
    with sync_playwright() as playwright:

        # Launch Chromium
        browser = playwright.chromium.launch(
            headless=False,
            slow_mo=500
        )

        # Configure AST authentication
        context = browser.new_context(
            http_credentials={
                "username": username,
                "password": password
            }
        )

        # Open browser page
        page = context.new_page()

        try:
            print("Opening AST...")

            page.goto(
                ast_url,
                wait_until="domcontentloaded",
                timeout=30000
            )

            print("Verifying AST login...")

            # Verify search page
            expect(
                page.get_by_text(
                    "Profile Search Tool",
                    exact=True
                )
            ).to_be_visible(timeout=15000)

            print("AST login successful!")

        finally:
            browser.close()