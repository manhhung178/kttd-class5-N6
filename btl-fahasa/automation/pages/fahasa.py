import time
from urllib.parse import quote

from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import Select

import config
from locators import pay_method
from pages.base import BasePage, money


class SearchPage(BasePage):
    def search_via_box(self, keyword):
        self.open(config.URLS["home"])
        box = self.type("search_input", keyword)
        box.send_keys(Keys.ENTER)
        self.wait_ready()

    def search_via_url(self, keyword):
        self.open(config.URLS["search"].format(q=quote(keyword)))

    def titles(self):
        return [e.text.strip() for e in self.find_all("product_name") if e.text.strip()]

    def prices(self):
        return [money(e.text) for e in self.find_all("product_price") if money(e.text) > 0]

    def sort_by(self, visible_text_contains):
        sel = Select(self.find("sort_select"))
        for o in sel.options:
            if visible_text_contains.lower() in o.text.lower():
                sel.select_by_visible_text(o.text)
                self.wait_ready()
                time.sleep(2)
                return o.text
        raise AssertionError(f"Không có tùy chọn sắp xếp chứa '{visible_text_contains}'")

    def open_first_product(self):
        link = self.find_all("product_link")[0]
        href = link.get_attribute("href")
        self.open(href)
        return href


class ProductPage(BasePage):
    def open_book(self, title=config.BOOK_TITLE):
        sp = SearchPage(self.d)
        sp.search_via_url(title)
        return sp.open_first_product()

    def add_to_cart(self):
        self.click("pdp_add_cart")
        time.sleep(2)


class LoginPage(BasePage):
    def open_login(self):
        self.open(config.URLS["login"])
        if not self.exists("login_user", 3):
            self.click("login_tab")

    def login(self, user, password):
        self.open_login()
        self.type("login_user", user)
        self.type("login_pass", password)
        self.click("login_btn")
        time.sleep(3)

    def is_logged_in(self):
        self.open(config.URLS["account"])
        return "login" not in self.d.current_url and not self.exists("login_pass", 2)

    def logout(self):
        self.open(config.URLS["account"])
        self.click("logout")
        time.sleep(2)


class CartPage(BasePage):
    def open_cart(self):
        self.open(config.URLS["cart"])

    def items(self):
        return self.find_all("cart_item", timeout=5)

    def qty(self):
        return int(self.find("cart_qty").get_attribute("value") or 0)

    def set_qty(self, value):
        el = self.find("cart_qty")
        el.send_keys(Keys.CONTROL, "a")
        el.send_keys(str(value), Keys.TAB)
        time.sleep(3)

    def total(self):
        return money(self.find("cart_total").text)

    def clear_cart(self):
        self.open_cart()
        for _ in range(20):
            if not self.items():
                return
            self.click("cart_remove")
            time.sleep(1)
            # Fahasa có thể hỏi xác nhận xóa
            for t in ("Đồng ý", "Xóa", "OK"):
                try:
                    self.click([("xpath", f"//button[normalize-space(.)='{t}']")], timeout=2)
                    break
                except AssertionError:
                    pass
            time.sleep(2)


class CheckoutPage(BasePage):
    def open_checkout(self):
        self.open(config.URLS["checkout"])
        time.sleep(3)

    def grand_total(self):
        return money(self.find("grand_total").text)

    def choose_payment(self, label):
        self.click(pay_method(label))
        time.sleep(2)

    def confirm(self):
        self.click("pay_confirm")
