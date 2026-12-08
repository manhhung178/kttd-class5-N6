"""
Bài tập Selenium: Quảng cáo bật lên (Entry Ad) & Phần tử lúc có lúc không (Disappearing Elements)
Trang thực hành: https://the-internet.herokuapp.com

Kỹ thuật sử dụng:
  WebDriverWait, EC.visibility_of_element_located, EC.invisibility_of_element_located,
  find_elements, By.LINK_TEXT, refresh, len

Cài đặt: pip install selenium
Chạy:    python bai_entry_ad_disappearing.py
"""
import os

from selenium import webdriver
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = os.environ.get("BASE_URL", "https://the-internet.herokuapp.com")
MODAL = (By.ID, "modal")
MODAL_TITLE = (By.CSS_SELECTOR, "#modal .modal-title h3")
MODAL_CLOSE = (By.CSS_SELECTOR, "#modal .modal-footer p")
MENU_LINKS = (By.CSS_SELECTOR, ".example ul li a")


def bai_1_entry_ad(driver):
    """Quảng cáo bật lên khi tải trang: chờ hiện -> đóng -> chờ biến mất -> refresh kiểm tra lại."""
    print("\n===== BÀI 1: ENTRY AD =====")
    wait = WebDriverWait(driver, 10)
    driver.get(BASE_URL + "/entry_ad")

    # 1. Quảng cáo hiện ra sau khi trang tải xong (có độ trễ) -> chờ tường minh
    wait.until(EC.visibility_of_element_located(MODAL))
    print("Bước 1: Quảng cáo đã hiện:", driver.find_element(*MODAL_TITLE).text)

    # 2. Bấm Close
    driver.find_element(*MODAL_CLOSE).click()

    # 3. Chờ quảng cáo biến mất
    wait.until(EC.invisibility_of_element_located(MODAL))
    print("Bước 2: Đã đóng quảng cáo -> quảng cáo không còn hiển thị")

    # 4. Tải lại trang: theo đặc tả, đã đóng thì không hiện lại
    driver.refresh()
    try:
        WebDriverWait(driver, 3).until(EC.visibility_of_element_located(MODAL))
        print("Bước 3: Sau refresh quảng cáo VẪN hiện lại")
    except TimeoutException:
        print("Bước 3: Sau refresh quảng cáo KHÔNG hiện lại (đúng đặc tả)")

    # 5. Bấm 'click here' để bật lại quảng cáo, refresh -> quảng cáo phải hiện lại
    driver.find_element(By.LINK_TEXT, "click here").click()
    driver.refresh()
    wait.until(EC.visibility_of_element_located(MODAL))
    print("Bước 4: Sau khi bấm 'click here' và refresh, quảng cáo hiện lại")
    driver.find_element(*MODAL_CLOSE).click()
    wait.until(EC.invisibility_of_element_located(MODAL))


def bai_2_disappearing_elements(driver, so_lan_tai=10):
    """Menu có nút Gallery lúc có lúc không: refresh nhiều lần, đếm bằng find_elements + len."""
    print("\n===== BÀI 2: DISAPPEARING ELEMENTS =====")
    wait = WebDriverWait(driver, 10)
    driver.get(BASE_URL + "/disappearing_elements")

    lan_co, lan_khong = 0, 0
    for lan in range(1, so_lan_tai + 1):
        if lan > 1:
            driver.refresh()
        wait.until(EC.visibility_of_element_located((By.LINK_TEXT, "Home")))

        so_muc_menu = len(driver.find_elements(*MENU_LINKS))
        # find_elements KHÔNG báo lỗi khi không tìm thấy, chỉ trả về danh sách rỗng
        gallery = driver.find_elements(By.LINK_TEXT, "Gallery")
        if len(gallery) > 0:
            lan_co += 1
            trang_thai = "CÓ Gallery"
        else:
            lan_khong += 1
            trang_thai = "KHÔNG có Gallery"
        print(f"Lần tải {lan:2d}: menu có {so_muc_menu} mục -> {trang_thai}")

        # 4 mục cố định luôn phải có
        for ten in ["Home", "About", "Contact Us", "Portfolio"]:
            assert len(driver.find_elements(By.LINK_TEXT, ten)) == 1, f"Thiếu mục {ten}"

    print(f"Tổng kết: {lan_co} lần có Gallery, {lan_khong} lần không có Gallery")

    # Refresh cho tới khi Gallery xuất hiện rồi bấm vào
    for _ in range(20):
        if len(driver.find_elements(By.LINK_TEXT, "Gallery")) > 0:
            driver.find_element(By.LINK_TEXT, "Gallery").click()
            print("Đã bấm Gallery, URL hiện tại:", driver.current_url)
            break
        driver.refresh()
        wait.until(EC.visibility_of_element_located((By.LINK_TEXT, "Home")))


if __name__ == "__main__":
    options = webdriver.ChromeOptions()
    if os.environ.get("HEADLESS"):
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
    driver = webdriver.Chrome(options=options)
    driver.maximize_window()
    try:
        bai_1_entry_ad(driver)
        bai_2_disappearing_elements(driver)
    finally:
        driver.quit()
