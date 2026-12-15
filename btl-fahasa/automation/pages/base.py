import re
import time

from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

import config
from locators import L


def money(text):
    """'1.234.567 đ' -> 1234567"""
    digits = re.sub(r"[^\d]", "", text or "")
    return int(digits) if digits else 0


class BasePage:
    def __init__(self, driver):
        self.d = driver

    # ---------- tìm phần tử với nhiều locator dự phòng
    def _locs(self, key_or_list):
        return L[key_or_list] if isinstance(key_or_list, str) else key_or_list

    def find(self, key, timeout=None, visible=True):
        timeout = timeout or config.TIMEOUT
        cond = EC.visibility_of_element_located if visible else EC.presence_of_element_located
        end = time.time() + timeout
        locs = self._locs(key)
        while time.time() < end:
            for loc in locs:
                try:
                    return WebDriverWait(self.d, 0.7).until(cond(loc))
                except (TimeoutException, WebDriverException):
                    continue
        raise AssertionError(f"Không tìm thấy phần tử '{key}' (cập nhật locators.py)")

    def find_all(self, key, timeout=None):
        timeout = timeout or config.TIMEOUT
        end = time.time() + timeout
        while time.time() < end:
            for loc in self._locs(key):
                els = [e for e in self.d.find_elements(*loc) if e.is_displayed()]
                if els:
                    return els
            time.sleep(0.5)
        return []

    def exists(self, key, timeout=3):
        try:
            self.find(key, timeout)
            return True
        except AssertionError:
            return False

    def click(self, key, timeout=None):
        el = self.find(key, timeout)
        self.d.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
        try:
            el.click()
        except WebDriverException:
            self.d.execute_script("arguments[0].click();", el)
        return el

    def type(self, key, text, clear=True):
        el = self.find(key)
        if clear:
            el.clear()
        el.send_keys(text)
        return el

    # ---------- tiện ích
    def open(self, url):
        self.d.get(url)
        self.wait_ready()
        if config.PAUSE_FOR_CAPTCHA and self.looks_blocked():
            input(">>> Trang đang hiện captcha/Cloudflare. Tự xử lý trên trình duyệt rồi bấm Enter...")

    def wait_ready(self, timeout=None):
        WebDriverWait(self.d, timeout or config.TIMEOUT).until(
            lambda d: d.execute_script("return document.readyState") == "complete")

    def body_text(self):
        return self.d.find_element("tag name", "body").text

    def wait_text(self, *texts, timeout=None):
        """Chờ tới khi trang chứa một trong các chuỗi; trả về chuỗi tìm thấy hoặc None."""
        end = time.time() + (timeout or config.TIMEOUT)
        while time.time() < end:
            body = self.body_text().lower()
            for t in texts:
                if t.lower() in body:
                    return t
            time.sleep(0.5)
        return None

    def looks_blocked(self):
        t = self.d.title.lower()
        return "just a moment" in t or "attention required" in t or "captcha" in self.d.page_source[:5000].lower()

    def alert_present(self):
        try:
            self.d.switch_to.alert
            return True
        except WebDriverException:
            return False
