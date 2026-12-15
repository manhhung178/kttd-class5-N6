"""FHS-M05 – Thanh toán.

QUAN TRỌNG – phạm vi an toàn khi kiểm thử trên website thật:
- Các test chỉ kiểm tra tới bước CHUYỂN SANG CỔNG THANH TOÁN rồi dừng, KHÔNG nhập thẻ/ví, KHÔNG trả tiền.
- Bấm 'Xác nhận thanh toán' sẽ tạo đơn thật (chờ thanh toán), nên các test đó chỉ chạy khi
  đặt FHS_ALLOW_CREATE_ORDER=1; sau khi chạy, nhóm vào 'Đơn hàng của tôi' hủy các đơn test.
- Không sửa request, không giả callback cổng thanh toán (ngoài phạm vi, vi phạm pháp luật).
Ca cần thanh toán thật (PAY_05 quét MoMo, PAY_14 QR hết hạn, PAY_17) -> kiểm thử TAY.
"""
import re
import time

import pytest

import config
from pages.fahasa import CartPage, CheckoutPage, ProductPage

need_order = pytest.mark.skipif(not config.ALLOW_CREATE_ORDER,
                                reason="Tạo đơn thật – bật FHS_ALLOW_CREATE_ORDER=1 nếu nhóm đồng ý")


@pytest.fixture
def checkout(logged_in):
    """Đăng nhập, giỏ có đúng 1 sách, mở trang thanh toán (tài khoản cần có địa chỉ mặc định)."""
    cp = CartPage(logged_in)
    cp.clear_cart()
    pp = ProductPage(logged_in)
    pp.open_book()
    pp.add_to_cart()
    co = CheckoutPage(logged_in)
    co.open_checkout()
    co.find("pay_confirm")  # trang thanh toán đã tải xong
    return co


@pytest.mark.tc("FHS_ORD_09", "FHS_PAY_11")
def test_tong_tien_khop_cong_thuc(checkout):
    """Tổng = Tạm tính - Giảm giá - F-Point + Phí ship (đọc từng dòng trong khối tổng tiền)."""
    body = checkout.body_text()

    def line_amount(label):
        m = re.search(label + r"[^\n]*?\n?\s*(-?[\d\.]+)\s*đ", body, re.I)
        return int(m.group(1).replace(".", "").replace("-", "")) if m else 0

    subtotal = line_amount("Thành tiền|Tạm tính")
    ship = line_amount("Phí vận chuyển")
    discount = line_amount("Giảm giá")
    fpoint = line_amount("F-Point")
    grand = checkout.grand_total()
    assert subtotal > 0, "Không đọc được 'Thành tiền' – kiểm tra lại nhãn trên trang"
    expected = subtotal - discount - fpoint + ship
    assert grand == expected, (f"Tổng tiền {grand} khác công thức {subtotal} - {discount} - {fpoint} + {ship} = {expected}")


@pytest.mark.tc("FHS_PAY_10", "FHS_PAY_16")
def test_fpoint_vuot_so_du(checkout):
    if not checkout.exists("fpoint_check", 3):
        pytest.skip("Tài khoản không có mục F-Point")
    bal_text = checkout.find("fpoint_balance").text
    balance = int(re.sub(r"[^\d]", "", bal_text) or 0)
    total_before = checkout.grand_total()
    checkout.click("fpoint_check")
    checkout.type("fpoint_input", str(balance + 1))
    time.sleep(3)
    used = total_before - checkout.grand_total()
    assert used <= balance, f"Dùng được {used} F-Point trong khi số dư chỉ {balance}"
    assert checkout.grand_total() >= 0, "Tổng tiền bị âm"


@need_order
@pytest.mark.parametrize("tc_id", [pytest.param(k, marks=pytest.mark.tc(k), id=k) for k in config.GATEWAYS])
def test_chuyen_sang_cong_thanh_toan(checkout, tc_id):
    label, domain = config.GATEWAYS[tc_id]
    checkout.choose_payment(label)
    total = checkout.grand_total()
    checkout.confirm()
    time.sleep(8)
    url = checkout.d.current_url
    assert re.search(domain, url, re.I), f"[{tc_id}] Chọn '{label}' nhưng không chuyển sang cổng mong đợi (URL: {url})"
    assert f"{total:,}".replace(",", ".") in checkout.body_text() or str(total) in checkout.d.page_source, \
        f"[{tc_id}] Cổng thanh toán không hiển thị đúng số tiền {total}"
    assert url.startswith("https://"), f"[{tc_id}] Cổng thanh toán không dùng HTTPS"


@need_order
@pytest.mark.tc("FHS_PAY_08")
def test_huy_tai_cong_vnpay(checkout):
    checkout.choose_payment("VNPAY")
    checkout.confirm()
    time.sleep(8)
    checkout.click([("xpath", "//*[self::a or self::button][contains(.,'Hủy')]")])
    time.sleep(8)
    assert "fahasa.com" in checkout.d.current_url, "Hủy tại cổng nhưng không quay về Fahasa"
    assert checkout.wait_text("không thành công", "chưa thanh toán", "thất bại", "đã hủy", "chờ thanh toán"), \
        "Không thông báo trạng thái thanh toán chưa thành công"


@need_order
@pytest.mark.tc("FHS_PAY_12")
def test_double_click_khong_tao_don_trung(checkout):
    order_id = r"\b\d{8,}\b"   # mã đơn Fahasa là dãy số dài; chỉnh regex nếu khác
    d = checkout.d
    d.get(config.URLS["orders"]); checkout.wait_ready()
    before = set(re.findall(order_id, checkout.body_text()))
    checkout.open_checkout()
    checkout.choose_payment("tiền mặt khi nhận hàng")
    btn = checkout.find("pay_confirm")
    d.execute_script("arguments[0].click(); arguments[0].click();", btn)
    time.sleep(10)
    d.get(config.URLS["orders"]); checkout.wait_ready()
    new = set(re.findall(order_id, checkout.body_text())) - before
    assert len(new) == 1, f"Bấm 2 lần tạo ra {len(new)} đơn mới: {sorted(new)} (nhớ hủy các đơn test)"
