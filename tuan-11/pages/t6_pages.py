from selenium.common.exceptions import NoSuchElementException
from .base_page import BasePage
from locators import AddRemoveLocators as A, ChallengingLocators as C

class AddRemoveElementsPage(BasePage):
    path = '/add_remove_elements/'

    def count(self):
        return len(self.find_elements(A.DELETE))

    def add(self):
        before = self.count()
        self.click(A.ADD)
        self.wait.until(lambda _: self.count() == before + 1)

    def remove_one(self):
        before = self.count()
        self.click(A.DELETE)
        self.wait.until(lambda _: self.count() == before - 1)

class ChallengingDomPage(BasePage):
    path = '/challenging_dom'

    def snapshot(self):
        self.visible(C.TABLE)
        return {'buttons': len(self.find_elements(C.BUTTONS)),
                'rows': len(self.find_elements(C.ROWS)),
                'first_cell': self.get_text(C.FIRST_CELL),
                'edit': self.visible(C.EDIT).is_displayed(),
                'delete': self.visible(C.DELETE).is_displayed(),
                'canvas': self.visible(C.CANVAS).is_displayed()}

    def missing_element_handled(self):
        try:
            self.driver.find_element(*C.MISSING)
        except NoSuchElementException:
            return True
        return False
