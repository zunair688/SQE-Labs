import os
import time
import requests
import pytest

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By

from pages.catalog_page import CatalogPage


BASE_URL = "http://127.0.0.1:5000"
BROWSER_URL = os.getenv(
    "BROWSER_URL",
    "http://127.0.0.1:5000"
)

@pytest.fixture
def driver():
    options = Options()

    if os.getenv("CI") == "true":
        options.add_argument("--headless=new")

    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    browser = webdriver.Chrome(options=options)

    yield browser

    browser.quit()

def create_test_book(isbn):
    response = requests.post(
        f"{BASE_URL}/books",
        json={
            "title": "Selenium Test Book",
            "isbn": isbn,
            "author": "Test Author",
            "available_copies": 5
        }
    )
    assert response.status_code == 201


def test_explicit_wait_reliable(driver):
    """Run borrowing five times and wait for the updated copies."""

    page = CatalogPage(driver)

    test_isbns = [
        "9780306406157",
        "9780134685991",
        "9780201633610",
        "9780596007126",
        "9781491950296"
    ]

    results = []

    for isbn in test_isbns:
        create_test_book(isbn)

        page.open(BROWSER_URL)

        page.wait.until(
            EC.visibility_of_element_located(
                (By.ID, f"row-{isbn}")
            )
        )

        page.borrow_book(isbn)

        updated_copies = WebDriverWait(driver, 5).until(
            lambda d: (
                int(d.find_element(
                    "id", f"copies-{isbn}"
                ).text) == 4
            )
        )

        results.append(updated_copies)

    assert all(results)
    print("Explicit wait results:", results)


def test_fixed_sleep_experiment(driver):
    """Demonstrate why a 0.2 second sleep is insufficient."""

    page = CatalogPage(driver)

    test_isbns = [
        "9783161484100",
        "9780441172719",
        "9780061120084",
        "9780743273565",
        "9780451524935"
    ]

    results = []

    for isbn in test_isbns:
        create_test_book(isbn)

        page.open(BROWSER_URL)

        page.wait.until(
            EC.visibility_of_element_located(
                (By.ID, f"row-{isbn}")
            )
        )

        page.borrow_book(isbn)

        time.sleep(0.2)

        copies = page.get_available_copies_display(isbn)

        results.append("PASS" if copies == 4 else "FAIL")

    print("Fixed sleep results:", results)

    assert "FAIL" in results
