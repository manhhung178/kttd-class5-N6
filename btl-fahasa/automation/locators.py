"""Tất cả bộ chọn (locator) gom về một chỗ.

Mỗi phần tử có NHIỀU locator dự phòng, code sẽ thử lần lượt đến khi tìm thấy.
Fahasa có thể đổi giao diện bất kỳ lúc nào: nếu một test báo "Không tìm thấy phần tử X",
mở DevTools (F12) -> chuột phải phần tử -> Copy selector, rồi thêm vào ĐẦU danh sách tương ứng.
"""
from selenium.webdriver.common.by import By

X = By.XPATH
C = By.CSS_SELECTOR


def text_btn(*texts):
    """Locator nút/link theo chữ hiển thị (bền hơn class)."""
    return [(X, f"//*[self::button or self::a or self::span][contains(normalize-space(.), '{t}')]") for t in texts]


L = {
    # ---- Header / tìm kiếm
    "search_input": [(C, "#search_desktop"), (C, "input[name='q']"), (C, "input[placeholder*='Tìm']")],

    # ---- Danh sách sản phẩm
    "product_name": [(C, "#products_grid .product-name-no-ellipsis"), (C, ".product-name-no-ellipsis"),
                     (C, "h2.product-name a"), (C, ".product-name")],
    "product_link": [(C, "#products_grid .product-name-no-ellipsis a"), (C, ".product-name-no-ellipsis a"),
                     (C, ".product-images-container a"), (C, "h2.product-name a")],
    "product_price": [(C, "#products_grid .special-price .price"), (C, ".price-label .price"),
                      (C, ".special-price .price"), (C, "span.price")],
    "sort_select": [(C, "select[name='sort']"), (C, "select.sort-by"), (C, "#sort-by-select")],
    "pager_page2": [(X, "//*[contains(@class,'pages')]//a[normalize-space(.)='2']"), (C, "a[href*='p=2']")],
    "flashsale_timer": [(C, "[class*='flashsale'] [class*='countdown']"), (C, "[class*='countdown']"),
                        (C, "[class*='timer']")],

    # ---- Trang chi tiết sản phẩm
    "pdp_title": [(C, ".product-essential-detail h1"), (C, "h1")],
    "pdp_add_cart": [(C, "button.btn-cart-to-cart")] + text_btn("Thêm vào giỏ hàng"),
    "pdp_buy_now": [(C, "button.btn-buy-now")] + text_btn("Mua ngay"),
    "pdp_price": [(C, ".product-view-price .special-price .price"), (C, ".price-box .price")],

    # ---- Đăng nhập
    "login_tab": text_btn("Đăng nhập"),
    "login_user": [(C, "#login_username"), (C, "input[name='login[username]']"), (C, "input[type='tel']"),
                   (C, "input[placeholder*='điện thoại']")],
    "login_pass": [(C, "#login_password"), (C, "input[name='login[password]']"), (C, "input[type='password']")],
    "login_btn": [(C, "button.fhs-btn-login")] + text_btn("Đăng nhập"),
    "login_show_pass": text_btn("Hiện", "Hiển thị"),
    "account_menu": [(C, ".fhs_header_account"), (C, "[class*='header'] [class*='account']")],
    "logout": text_btn("Thoát tài khoản", "Đăng xuất"),

    # ---- Giỏ hàng
    "cart_item": [(C, ".item-product-cart"), (C, "[class*='item-product-cart']"), (C, "#shopping-cart-table tr.item")],
    "cart_qty": [(C, "input.qty-carts"), (C, "input[id^='qty-']"), (C, "input.qty")],
    "cart_plus": [(C, "a.btn-add-qty"), (C, "[class*='add-qty']"), (C, "[onclick*='addQty']")],
    "cart_minus": [(C, "a.btn-subtract-qty"), (C, "[class*='subtract-qty']"), (C, "[onclick*='subtractQty']")],
    "cart_remove": [(C, "a.btn-remove-desktop-cart"), (C, "[class*='btn-remove']"), (C, "a[title*='Xóa']")],
    "cart_total": [(C, ".total-cart-page .price"), (C, "[class*='total'] .price")],
    "coupon_input": [(C, "#coupon_code"), (C, "input[name='coupon_code']"), (C, "input[placeholder*='mã']")],
    "coupon_apply": text_btn("Áp dụng"),
    "cart_checkout": text_btn("Thanh toán", "THANH TOÁN"),

    # ---- Trang thanh toán
    "pay_confirm": text_btn("Xác nhận thanh toán"),
    "grand_total": [(C, "#grand-total .price"), (C, "[class*='grand-total'] .price"), (C, "[class*='grandtotal']")],
    "fpoint_check": [(X, "//label[contains(.,'F-point') or contains(.,'F-Point')]//input"),
                     (X, "//*[contains(.,'Sử dụng F-point')]/preceding-sibling::input")],
    "fpoint_input": [(C, "input[name*='fpoint']"), (C, "input[id*='fpoint']")],
    "fpoint_balance": [(X, "//*[contains(.,'F-Point hiện có')]")],
}


def pay_method(label):
    """Ô chọn phương thức thanh toán theo tên hiển thị."""
    return [(X, f"//label[contains(normalize-space(.), '{label}')]"),
            (X, f"//*[contains(@class,'payment')]//*[contains(normalize-space(.), '{label}')]")]
