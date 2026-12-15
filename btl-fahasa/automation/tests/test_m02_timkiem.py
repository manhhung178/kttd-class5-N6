"""FHS-M02 – Danh mục, Tìm kiếm & Chi tiết sản phẩm."""
import time
import unicodedata

import pytest

import config
from pages.fahasa import SearchPage


def strip_accents(s):
    s = unicodedata.normalize("NFD", s.lower()).replace("đ", "d")
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


@pytest.mark.tc("FHS_CAT_01")
def test_danh_muc_van_hoc(driver):
    sp = SearchPage(driver)
    sp.open(config.URLS["category_vanhoc"])
    assert len(sp.titles()) >= 5, "Danh mục Văn Học hiển thị ít hơn 5 sản phẩm"
    assert sp.prices(), "Sản phẩm trong danh mục không hiển thị giá"


@pytest.mark.tc("FHS_CAT_04")
def test_trang_flash_sale(driver):
    sp = SearchPage(driver)
    sp.open(config.URLS["flashsale"])
    timer = sp.find("flashsale_timer")
    t1 = timer.text
    time.sleep(3)
    assert timer.text != t1, "Đồng hồ đếm ngược Flash Sale không chạy"


@pytest.mark.tc("FHS_CAT_05")
def test_phan_trang(driver):
    sp = SearchPage(driver)
    sp.open(config.URLS["category_vanhoc"])
    page1 = set(sp.titles())
    sp.click("pager_page2")
    sp.wait_ready()
    time.sleep(2)
    page2 = set(sp.titles())
    assert page2, "Trang 2 không có sản phẩm"
    assert not (page1 & page2), f"Trang 2 lặp sản phẩm của trang 1: {list(page1 & page2)[:3]}"


@pytest.mark.tc("FHS_SCH_01")
def test_tim_dung_ten_sach(driver):
    sp = SearchPage(driver)
    sp.search_via_box(config.BOOK_TITLE)
    titles = sp.titles()
    assert titles, "Không có kết quả tìm kiếm"
    assert any(config.BOOK_TITLE.lower() in t.lower() for t in titles[:5]), \
        f"'{config.BOOK_TITLE}' không nằm trong 5 kết quả đầu: {titles[:5]}"


@pytest.mark.tc("FHS_SCH_02")
def test_tim_khong_dau(driver):
    sp = SearchPage(driver)
    sp.search_via_url(config.BOOK_KEYWORD_NO_ACCENT)
    titles = sp.titles()
    assert any(config.BOOK_KEYWORD_NO_ACCENT in strip_accents(t) for t in titles[:10]), \
        f"Tìm không dấu không ra sách tương ứng: {titles[:5]}"


@pytest.mark.tc("FHS_SCH_03")
def test_tim_theo_tac_gia(driver):
    sp = SearchPage(driver)
    sp.search_via_url(config.AUTHOR)
    assert len(sp.titles()) >= 3, f"Tìm theo tác giả '{config.AUTHOR}' trả về ít hơn 3 kết quả"


@pytest.mark.tc("FHS_SCH_05")
def test_tim_khong_co_ket_qua(driver):
    sp = SearchPage(driver)
    sp.search_via_url(config.NONSENSE_KEYWORD)
    assert "500" not in driver.title, "Trang lỗi 500"
    found = sp.wait_text("không tìm thấy", "không có sản phẩm", "0 kết quả", timeout=8)
    assert found or not sp.titles(), "Từ khóa vô nghĩa nhưng vẫn ra sản phẩm, không có thông báo"


@pytest.mark.tc("FHS_SCH_06")
def test_tim_kiem_xss(driver):
    sp = SearchPage(driver)
    sp.search_via_url(config.XSS_PAYLOAD)
    time.sleep(2)
    assert not sp.alert_present(), "Script trong từ khóa bị thực thi (có hộp thoại alert) -> lỗi XSS"
    assert "<script>alert(1)</script>" not in driver.page_source, "Chuỗi script được chèn nguyên vào HTML"


@pytest.mark.tc("FHS_SRT_01")
def test_sap_xep_gia_tang(driver):
    sp = SearchPage(driver)
    sp.open(config.URLS["category_vanhoc"])
    sp.sort_by("thấp")
    prices = sp.prices()[:20]
    assert len(prices) >= 5, "Không đọc được giá sau khi sắp xếp"
    assert prices == sorted(prices), f"Giá không tăng dần: {prices}"


@pytest.mark.tc("FHS_DET_01")
def test_chi_tiet_san_pham(driver):
    sp = SearchPage(driver)
    sp.search_via_url(config.BOOK_TITLE)
    sp.open_first_product()
    assert config.BOOK_TITLE.lower() in sp.find("pdp_title").text.lower(), "Tiêu đề trang chi tiết không đúng"
    assert sp.exists("pdp_add_cart"), "Không có nút 'Thêm vào giỏ hàng'"
    assert sp.exists("pdp_buy_now"), "Không có nút 'Mua ngay'"
    body = sp.body_text()
    for field in ("Tác giả", "Nhà xuất bản"):
        assert field in body, f"Trang chi tiết thiếu thông tin '{field}'"
