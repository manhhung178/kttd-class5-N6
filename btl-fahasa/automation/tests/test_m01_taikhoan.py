"""FHS-M01 – Tài khoản & Xác thực.
Ca đăng ký / quên mật khẩu cần OTP qua SMS -> kiểm thử TAY (không tự động hóa).
"""
import pytest

import config
from pages.fahasa import LoginPage

LOGIN_ERRORS = ("không chính xác", "không đúng", "không tồn tại", "sai", "không hợp lệ")


@pytest.mark.tc("FHS_LOG_01")
def test_dang_nhap_thanh_cong(logged_in):
    assert LoginPage(logged_in).is_logged_in(), "Sau khi đăng nhập vẫn bị chuyển về trang login"


@pytest.mark.tc("FHS_LOG_03")
def test_dang_nhap_sai_mat_khau(driver):
    if not config.USER:
        pytest.skip("Cần FHS_USER (SĐT đã đăng ký) để thử sai mật khẩu")
    lp = LoginPage(driver)
    lp.login(config.USER, "SaiPass123")
    found = lp.wait_text(*LOGIN_ERRORS, timeout=8)
    assert found, "Không hiển thị thông báo lỗi khi sai mật khẩu"
    assert "login" in driver.current_url or lp.exists("login_pass", 2), "Sai mật khẩu nhưng vẫn vào được tài khoản"


@pytest.mark.tc("FHS_LOG_04")
def test_dang_nhap_tai_khoan_khong_ton_tai(driver):
    lp = LoginPage(driver)
    lp.login("0999999999", "Abc@12345")
    assert lp.wait_text(*LOGIN_ERRORS, timeout=8), "Không báo lỗi với tài khoản chưa đăng ký"


@pytest.mark.tc("FHS_LOG_05")
def test_dang_nhap_bo_trong(driver):
    lp = LoginPage(driver)
    lp.open_login()
    btn = lp.find("login_btn")
    disabled = (not btn.is_enabled()) or "disable" in (btn.get_attribute("class") or "")
    if not disabled:
        lp.click("login_btn")
    assert disabled or lp.exists("login_pass", 3), "Bỏ trống nhưng không bị chặn"
    assert not lp.is_logged_in(), "Bỏ trống nhưng vẫn đăng nhập được"


@pytest.mark.tc("FHS_LOG_06")
def test_dang_nhap_sql_injection(driver):
    lp = LoginPage(driver)
    lp.login(config.SQLI_PAYLOAD, config.SQLI_PAYLOAD)
    src = driver.page_source.lower()
    for leak in ("sqlstate", "mysql", "syntax error", "pdoexception", "stack trace"):
        assert leak not in src, f"Trang lộ thông báo lỗi CSDL: '{leak}'"
    assert not lp.is_logged_in(), "Chuỗi SQL Injection bypass được đăng nhập"


@pytest.mark.tc("FHS_LOG_07")
def test_an_hien_mat_khau(driver):
    lp = LoginPage(driver)
    lp.open_login()
    lp.type("login_pass", "Fhs@2026")
    assert lp.find("login_pass").get_attribute("type") == "password", "Mật khẩu không bị ẩn mặc định"
    lp.click("login_show_pass")
    assert driver.find_element("css selector", "#login_password, input[name='login[password]']") \
        .get_attribute("type") == "text", "Bấm 'Hiện' nhưng mật khẩu vẫn bị ẩn"


@pytest.mark.tc("FHS_LGO_01", "FHS_SEC_02")
def test_dang_xuat_va_chan_truy_cap(logged_in):
    lp = LoginPage(logged_in)
    lp.logout()
    logged_in.get(config.URLS["orders"])
    lp.wait_ready()
    assert "login" in logged_in.current_url or lp.exists("login_pass", 5), \
        "Đã đăng xuất nhưng vẫn mở được trang 'Đơn hàng của tôi'"
