from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support import expected_conditions as EC
from .base_page import BasePage
from locators import AlertLocators as A, ContextLocators as C

class JavaScriptAlertsPage(BasePage):
    path = '/javascript_alerts'

    def handle(self, kind, accept=True, value=None):
        self.click({'alert': A.ALERT, 'confirm': A.CONFIRM, 'prompt': A.PROMPT}[kind])
        self.wait.until(EC.alert_is_present())
        dialog = self.driver.switch_to.alert
        message = dialog.text
        if value is not None:
            dialog.send_keys(value)
        dialog.accept() if accept else dialog.dismiss()
        return message, self.get_text(A.RESULT)

class ContextMenuPage(BasePage):
    path = '/context_menu'

    def right_click(self):
        ActionChains(self.driver).context_click(self.visible(C.HOT_SPOT)).perform()
        self.wait.until(EC.alert_is_present())
        dialog = self.driver.switch_to.alert
        message = dialog.text
        dialog.accept()
        return message
