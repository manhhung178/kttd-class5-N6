"""FHS-M03 – Giỏ hàng & Khuyến mãi (chạy với giỏ hàng khách, không cần đăng nhập)."""
import time

import pytest

from pages.fahasa import CartPage, ProductPage


@pytest.fixture
def cart_one_item(driver):
    pp = ProductPage(driver)
    pp.open_book()
    pp.add_to_cart()
    cp = CartPage(driver)
    cp.open_cart()
    assert cp.items(), "Giỏ hàng trống sau khi bấm 'Thêm vào giỏ hàng'"
    return cp


@pytest.mark.tc("FHS_CRT_01")
def test_them_vao_gio(cart_one_item):
    assert len(cart_one_item.items()) == 1
    assert cart_one_item.qty() == 1, "Số lượng sau khi thêm khác 1"


@pytest.mark.tc("FHS_CRT_03")
def test_cong_don_so_luong(driver, cart_one_item):
    pp = ProductPage(driver)
    pp.open_book()
    pp.add_to_cart()
    cart_one_item.open_cart()
    assert len(cart_one_item.items()) == 1, "Thêm cùng sản phẩm 2 lần tạo ra 2 dòng"
    assert cart_one_item.qty() == 2, f"Số lượng không cộng dồn (={cart_one_item.qty()})"


@pytest.mark.tc("FHS_CRT_04")
def test_tang_giam_so_luong(cart_one_item):
    cp = cart_one_item
    total1 = cp.total()
    cp.click("cart_plus"); time.sleep(3)
    cp.click("cart_plus"); time.sleep(3)
    assert cp.qty() == 3, f"Bấm '+' 2 lần nhưng số lượng = {cp.qty()}"
    cp.click("cart_minus"); time.sleep(3)
    assert cp.qty() == 2, f"Bấm '-' nhưng số lượng = {cp.qty()}"
    assert cp.total() == total1 * 2, f"Tổng tiền không cập nhật đúng: {cp.total()} != {total1 * 2}"


@pytest.mark.tc("FHS_CRT_05")
@pytest.mark.parametrize("bad", ["0", "-1", "abc"])
def test_so_luong_khong_hop_le(cart_one_item, bad):
    cp = cart_one_item
    cp.set_qty(bad)
    cp.open_cart()
    assert cp.items(), f"Nhập '{bad}' làm mất sản phẩm khỏi giỏ"
    assert cp.qty() >= 1, f"Nhập '{bad}' được chấp nhận, số lượng = {cp.qty()}"


@pytest.mark.tc("FHS_CRT_06")
def test_vuot_ton_kho(cart_one_item):
    cp = cart_one_item
    cp.set_qty(9999)
    msg = cp.wait_text("tồn kho", "không đủ", "vượt quá", "tối đa", timeout=6)
    cp.open_cart()
    assert msg or cp.qty() < 9999, "Cho phép đặt 9999 cuốn mà không cảnh báo"


@pytest.mark.tc("FHS_CRT_07")
def test_xoa_san_pham(cart_one_item):
    cp = cart_one_item
    cp.clear_cart()
    cp.open_cart()
    assert not cp.items(), "Đã bấm xóa nhưng sản phẩm vẫn còn trong giỏ"


@pytest.mark.tc("FHS_PRO_02")
def test_ma_giam_gia_khong_ton_tai(cart_one_item):
    cp = cart_one_item
    before = cp.total()
    cp.type("coupon_input", "SAIMA123")
    cp.click("coupon_apply")
    assert cp.wait_text("không hợp lệ", "không tồn tại", "không đúng", "hết hạn", timeout=8), \
        "Mã sai nhưng không có thông báo lỗi"
    assert cp.total() == before, "Mã sai nhưng tổng tiền bị thay đổi"
