from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException
from .base_page import BasePage
from locators import DragLocators as D

class DragAndDropPage(BasePage):
    path = '/drag_and_drop'

    def labels(self):
        return self.visible(D.A).text, self.visible(D.B).text

    def swap(self):
        before = self.labels()
        expected = before[::-1]
        source, target = self.visible(D.A), self.visible(D.B)
        ActionChains(self.driver).drag_and_drop(source, target).perform()
        try:
            WebDriverWait(self.driver, 3).until(lambda _: self.labels() == expected)
            return 'ActionChains'
        except TimeoutException:
            # HTML5 cần DataTransfer; fallback phát sự kiện, không sửa DOM trực tiếp.
            self.driver.execute_script('''
                const [source,target] = arguments;
                const dataTransfer = new DataTransfer();
                for (const [node,type] of [[source,'dragstart'],[target,'dragenter'],
                    [target,'dragover'],[target,'drop'],[source,'dragend']]) {
                    node.dispatchEvent(new DragEvent(type, {bubbles:true,
                        cancelable:true,dataTransfer:dataTransfer}));
                }
            ''', self.visible(D.A), self.visible(D.B))
            self.wait.until(lambda _: self.labels() == expected)
            return 'HTML5 events fallback'
