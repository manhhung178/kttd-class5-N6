"""
Bài tập Selenium: Kéo-thả HTML5 (Drag and Drop)
Trang thực hành: https://the-internet.herokuapp.com/drag_and_drop

Kỹ thuật sử dụng:
  ActionChains, drag_and_drop, perform, execute_script, find_element(By.ID), text

Cài đặt: pip install selenium
Chạy:    python bai_drag_and_drop.py
"""
import os

from selenium import webdriver
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = os.environ.get("BASE_URL", "https://the-internet.herokuapp.com")

# Đoạn JavaScript giả lập kéo-thả HTML5: tạo DataTransfer và phát lần lượt
# các sự kiện dragstart -> dragenter -> dragover -> drop -> dragend.
# arguments[0] = phần tử nguồn, arguments[1] = phần tử đích (truyền từ Python).
JS_DRAG_AND_DROP = """
const src = arguments[0], dst = arguments[1];
const dt = new DataTransfer();
function fire(el, type) {
    el.dispatchEvent(new DragEvent(type, {bubbles: true, cancelable: true, dataTransfer: dt}));
}
fire(src, 'dragstart');
fire(dst, 'dragenter');
fire(dst, 'dragover');
fire(dst, 'drop');
fire(src, 'dragend');
"""


def doc_tieu_de(driver):
    """Đọc chữ trên hai ô: trả về (chữ ô trái, chữ ô phải)."""
    a = driver.find_element(By.ID, "column-a").text
    b = driver.find_element(By.ID, "column-b").text
    return a, b


def keo_bang_action_chains(driver):
    """Cách 1: ActionChains.drag_and_drop(...).perform() - mô phỏng chuột."""
    o_a = driver.find_element(By.ID, "column-a")
    o_b = driver.find_element(By.ID, "column-b")
    ActionChains(driver).drag_and_drop(o_a, o_b).perform()


def keo_bang_javascript(driver):
    """Cách 2: execute_script - phát sự kiện kéo-thả HTML5 trực tiếp trên trang."""
    o_a = driver.find_element(By.ID, "column-a")
    o_b = driver.find_element(By.ID, "column-b")
    driver.execute_script(JS_DRAG_AND_DROP, o_a, o_b)


def main():
    options = webdriver.ChromeOptions()
    if os.environ.get("HEADLESS"):
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
    driver = webdriver.Chrome(options=options)
    driver.maximize_window()
    wait = WebDriverWait(driver, 10)
    try:
        driver.get(BASE_URL + "/drag_and_drop")
        wait.until(EC.visibility_of_element_located((By.ID, "column-a")))

        ban_dau = doc_tieu_de(driver)
        print("Ban đầu          :", ban_dau)
        assert ban_dau == ("A", "B"), "Trạng thái ban đầu phải là A | B"

        # ---- Cách 1: ActionChains ----
        keo_bang_action_chains(driver)
        sau_cach_1 = doc_tieu_de(driver)
        print("Sau ActionChains :", sau_cach_1)
        if sau_cach_1 == ("B", "A"):
            print("-> ActionChains kéo-thả được trên trình duyệt này")
            # Đưa về A | B để thử cách 2 từ cùng trạng thái
            keo_bang_javascript(driver)
        else:
            print("-> ActionChains KHÔNG đổi chỗ được: trang dùng kéo-thả HTML5, "
                  "chuột giả lập của WebDriver không phát sự kiện dragstart/drop")

        # ---- Cách 2: execute_script ----
        keo_bang_javascript(driver)
        sau_cach_2 = doc_tieu_de(driver)
        print("Sau JavaScript   :", sau_cach_2)
        assert sau_cach_2 == ("B", "A"), "Kéo A sang B phải đổi thành B | A"

        # Kéo ngược lại để kiểm tra đổi chỗ hai chiều
        keo_bang_javascript(driver)
        sau_keo_nguoc = doc_tieu_de(driver)
        print("Kéo ngược lại    :", sau_keo_nguoc)
        assert sau_keo_nguoc == ("A", "B"), "Kéo lần 2 phải trở về A | B"

        print("KẾT QUẢ: PASS")
    finally:
        driver.quit()


if __name__ == "__main__":
    main()
