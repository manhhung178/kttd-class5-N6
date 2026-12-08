from .base_page import BasePage
from locators import ScrollLocators as S, FloatingLocators as F

class InfiniteScrollPage(BasePage):
    path = '/infinite_scroll'

    def count(self):
        return len(self.find_elements(S.PARAGRAPHS))

    def scroll_and_load(self):
        before = self.count()
        # Cuộn lặp khi nội dung mới làm thay đổi chiều cao trang.
        def loaded(driver):
            if self.count() > before:
                return True
            driver.execute_script('window.scrollTo(0, document.body.scrollHeight)')
            return False
        self.wait.until(loaded)
        return before, self.count()

class FloatingMenuPage(BasePage):
    path = '/floating_menu'

    def scroll_down(self):
        self.driver.execute_script('window.scrollTo(0, document.body.scrollHeight)')
        self.wait.until(lambda d: d.execute_script('return window.scrollY') > 0)

    def menu_in_viewport(self):
        menu = self.visible(F.MENU)
        return menu.is_displayed() and self.driver.execute_script('''
            const r=arguments[0].getBoundingClientRect();
            return r.top >= -1 && r.bottom <= window.innerHeight + 1;
        ''', menu)

    def wait_menu_in_viewport(self):
        return self.wait.until(lambda _: self.menu_in_viewport())

    def click_news(self):
        self.click(F.NEWS)
        self.wait.until(lambda _: self.current_url.endswith('#news'))
