from .base_page import BasePage
from .element import BasePageElement
from locators import LoginLocators as L

class LoginPage(BasePage):
    path = '/login'
    username = BasePageElement(L.USERNAME)
    password = BasePageElement(L.PASSWORD)

    def login(self, username, password):
        self.username = username
        self.password = password
        self.click(L.SUBMIT)

    def message(self):
        return self.get_text(L.FLASH)

class SecurePage(BasePage):
    path = '/secure'

    def is_logged_in(self):
        return self.is_visible(L.LOGOUT) and self.current_url.rstrip('/').endswith('/secure')

    def logout(self):
        self.click(L.LOGOUT)
