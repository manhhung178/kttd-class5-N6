"""Lớp cha: tập trung thao tác Selenium và chờ tường minh."""
from pathlib import Path
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

class BasePage:
    path = ''

    def __init__(self, driver, base_url, timeout=15):
        self.driver = driver
        self.base_url = base_url.rstrip('/')
        self.wait = WebDriverWait(driver, timeout)

    def open(self):
        self.driver.get(self.base_url + self.path)
        return self

    def find_element(self, locator):
        return self.wait.until(EC.presence_of_element_located(locator))

    def find_elements(self, locator):
        return self.driver.find_elements(*locator)

    def visible(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def invisible(self, locator):
        return self.wait.until(EC.invisibility_of_element_located(locator))

    def click(self, locator):
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def input_text(self, locator, value):
        element = self.visible(locator)
        element.clear()
        element.send_keys(value)

    def get_text(self, locator):
        return self.visible(locator).text

    def is_visible(self, locator):
        try:
            return self.visible(locator).is_displayed()
        except TimeoutException:
            return False

    def refresh(self):
        self.driver.refresh()

    @property
    def current_url(self):
        return self.driver.current_url

    def screenshot(self, path, locator=None):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        success = (self.visible(locator).screenshot(str(path)) if locator
                   else self.driver.save_screenshot(str(path)))
        if not success:
            raise OSError(f'Không lưu được ảnh: {path}')
        return path
