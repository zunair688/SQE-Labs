
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class CatalogPage:

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    def open(self, url):
        self.driver.get(url)

    def add_book(self, title, isbn, author, copies):

        self.wait.until(
            EC.visibility_of_element_located((By.ID, "title-input"))
        ).send_keys(title)

        self.driver.find_element(By.ID, "isbn-input").send_keys(isbn)

        self.driver.find_element(By.ID, "author-input").send_keys(author)

        self.driver.find_element(By.ID, "copies-input").send_keys(str(copies))

        self.driver.find_element(By.ID, "add-btn").click()

    def book_row_text(self, isbn):

        row = self.wait.until(
            EC.visibility_of_element_located(
                (By.ID, f"row-{isbn}")
            )
        )

        return row.text

    def get_available_copies_display(self, isbn):

        copies = self.wait.until(
            EC.visibility_of_element_located(
                (By.ID, f"copies-{isbn}")
            )
        )

        return int(copies.text)

    def borrow_book(self, isbn):

        button = self.wait.until(
            EC.element_to_be_clickable(
                (By.ID, f"borrow-btn-{isbn}")
            )
        )

        button.click()

    def get_message(self):

        return self.wait.until(
            EC.visibility_of_element_located(
                (By.ID, "message")
            )
        ).text
