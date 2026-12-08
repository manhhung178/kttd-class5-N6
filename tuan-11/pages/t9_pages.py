from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from .base_page import BasePage
from locators import EntryAdLocators as A, DisappearingLocators as D

class EntryAdPage(BasePage):
    path = '/entry_ad'

    def wait_ad(self):
        return self.visible(A.MODAL)

    def title(self):
        self.wait_ad()
        return self.get_text(A.TITLE)

    def close_ad(self):
        self.click(A.CLOSE)
        self.invisible(A.MODAL)

    def reopen_ad(self):
        self.click(A.RESTART)
        try:
            WebDriverWait(self.driver, 5).until(EC.visibility_of_element_located(A.MODAL))
        except TimeoutException:
            self.refresh()
            self.wait_ad()

class DisappearingElementsPage(BasePage):
    path = '/disappearing_elements'

    def snapshot(self):
        self.wait.until(lambda _: len(self.find_elements(D.ITEMS)) >= 4)
        names = [element.text for element in self.find_elements(D.ITEMS)]
        return names, len(self.find_elements(D.GALLERY))

    def required_links_visible(self):
        return all(self.is_visible(locator) for locator in D.REQUIRED)
