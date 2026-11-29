
import os
import time
import requests
import pytest

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from pages.catalog_page import CatalogPage

options = Options()
options.add_argument("--headless=new")

driver = webdriver.Chrome(options=options)

BASE_URL = os.getenv("BROWSER_URL", "http://127.0.0.1:5000")

@pytest.fixture(autouse=True)
def reset_api_data():
    response = requests.post(f"{BASE_URL}/test/reset")
    assert response.status_code == 200


@pytest.fixture
def driver():
    options = Options()
    options.set_capability(
    "goog:loggingPrefs",
    {"performance": "ALL"}
)

    if os.getenv("CI") == "true":
        options.add_argument("--headless=new")

    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    browser = webdriver.Chrome(options=options)
    yield browser
    browser.quit()


def create_test_book(isbn, copies=5):
    response = requests.post(
        f"{BASE_URL}/books",
        json={
            "title": "Selenium Test Book",
            "isbn": isbn,
            "author": "Test Author",
            "available_copies": copies
        }
    )
    assert response.status_code == 201


# TASK 3: Explicit waits experiment

def test_explicit_wait_reliable(driver):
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
        page.open(BASE_URL)

        page.wait.until(
            EC.visibility_of_element_located((By.ID, f"row-{isbn}"))
        )

        page.borrow_book(isbn)

        updated = WebDriverWait(driver, 5).until(
            lambda d: int(
                d.find_element(By.ID, f"copies-{isbn}").text
            ) == 4
        )

        results.append(updated)

    assert all(results)
    print("Explicit wait results:", results)


def test_fixed_sleep_experiment(driver):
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
        page.open(BASE_URL)

        page.wait.until(
            EC.visibility_of_element_located((By.ID, f"row-{isbn}"))
        )

        page.borrow_book(isbn)
        time.sleep(0.2)

        copies = page.get_available_copies_display(isbn)
        results.append("PASS" if copies == 4 else "FAIL")
        WebDriverWait(driver, 5).until(
           lambda d: int(d.find_element(By.ID, f"copies-{isbn}").text) == 4
        )

    print("Fixed sleep results:", results)
    assert "FAIL" in results


# TASK 4: Journey 1 - Add book

def test_add_book_journey(driver):
    page = CatalogPage(driver)
    page.open(BASE_URL)

    isbn = "9781111111111"

    page.add_book(
        "Journey One Book",
        isbn,
        "Test Author",
        3
    )

    row_text = page.book_row_text(isbn)

    assert "Journey One Book" in row_text
    assert isbn in row_text
    assert page.get_available_copies_display(isbn) == 3


# TASK 4: Journey 2 - Borrow book

def test_borrow_book_journey(driver):
    page = CatalogPage(driver)

    isbn = "9782222222222"
    create_test_book(isbn, copies=5)

    page.open(BASE_URL)
    page.borrow_book(isbn)

    WebDriverWait(driver, 5).until(
        lambda d: page.get_available_copies_display(isbn) == 4
    )

    assert page.get_available_copies_display(isbn) == 4


# TASK 4: Journey 3 - Empty title validation


def test_empty_title_validation(driver):
    page = CatalogPage(driver)
    page.open(BASE_URL)

    isbn = "9783333333333"

    # Read browser performance logs to check network requests.
    driver.get_log("performance")

    page.add_book("", isbn, "Test Author", 3)

    message = page.get_message()

    assert "Title is required" in message

    logs = driver.get_log("performance")

    book_post_requests = [
        entry for entry in logs
        if 'Network.requestWillBeSent' in entry["message"]
        and '"/books"' in entry["message"]
        and '"method":"POST"' in entry["message"]
    ]

    assert len(book_post_requests) == 0



# TASK 4: Journey 4 - Borrow last available copy

def test_borrow_last_available_copy(driver):
    page = CatalogPage(driver)

    isbn = "9784444444444"
    create_test_book(isbn, copies=1)

    page.open(BASE_URL)

    page.borrow_book(isbn)

    WebDriverWait(driver, 5).until(
        lambda d: page.get_available_copies_display(isbn) == 0
    )

    assert page.get_available_copies_display(isbn) == 0

    page.borrow_book(isbn)

    message = page.get_message()

    assert "No copies available" in message
    assert page.get_available_copies_display(isbn) == 0
