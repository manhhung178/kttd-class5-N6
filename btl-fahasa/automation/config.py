"""Cấu hình chung cho bộ kiểm thử tự động fahasa.com.

Thông tin đăng nhập KHÔNG ghi vào code: đặt bằng biến môi trường
    FHS_USER      SĐT hoặc email tài khoản test
    FHS_PASSWORD  mật khẩu tài khoản test
Các ca cần đăng nhập sẽ tự SKIP nếu chưa đặt hai biến này.
"""
import os

BASE_URL = "https://www.fahasa.com"

# Đường dẫn các trang (kiểm tra lại trên web nếu Fahasa đổi URL)
URLS = {
    "home": BASE_URL + "/",
    "login": BASE_URL + "/customer/account/login",
    "account": BASE_URL + "/customer/account/",
    "orders": BASE_URL + "/sales/order/history/",
    "search": BASE_URL + "/searchengine?q={q}",
    "category_vanhoc": BASE_URL + "/sach-trong-nuoc/van-hoc-trong-nuoc.html",
    "flashsale": BASE_URL + "/flashsale",
    "cart": BASE_URL + "/checkout/cart/",
    "checkout": BASE_URL + "/onestepcheckout/index/",
}

USER = os.getenv("FHS_USER", "")
PASSWORD = os.getenv("FHS_PASSWORD", "")

BROWSER = os.getenv("FHS_BROWSER", "chrome")      # chrome | edge | firefox
# Đường dẫn tới chromedriver.exe / msedgedriver.exe tải tay. Dùng khi Windows chặn selenium-manager.exe
# (lỗi "WinError 4551: An Application Control policy has blocked this file").
DRIVER_PATH = os.getenv("FHS_DRIVER_PATH", "")
HEADLESS = os.getenv("FHS_HEADLESS", "0") == "1"  # web có chống bot: nên chạy có giao diện
TIMEOUT = int(os.getenv("FHS_TIMEOUT", "15"))

# Cho phép bấm "Xác nhận thanh toán" (sẽ TẠO ĐƠN THẬT trên Fahasa ở trạng thái chờ thanh toán).
# Mặc định TẮT. Chỉ bật khi nhóm chấp nhận tự hủy các đơn test sau khi chạy.
ALLOW_CREATE_ORDER = os.getenv("FHS_ALLOW_CREATE_ORDER", "0") == "1"

# Dừng lại cho người kiểm thử tự giải captcha / Cloudflare (nếu có) rồi bấm Enter.
PAUSE_FOR_CAPTCHA = os.getenv("FHS_PAUSE_FOR_CAPTCHA", "0") == "1"

# Dữ liệu test
BOOK_TITLE = "Nhà Giả Kim"
BOOK_KEYWORD_NO_ACCENT = "nha gia kim"
AUTHOR = "Nguyễn Nhật Ánh"
NONSENSE_KEYWORD = "xyzqwe999"
XSS_PAYLOAD = "<script>alert(1)</script>"
SQLI_PAYLOAD = "' OR '1'='1' --"

# Tên miền cổng thanh toán mong đợi khi chuyển hướng (regex, không phân biệt hoa thường)
GATEWAYS = {
    "FHS_PAY_02": ("Ví ZaloPay", r"zalopay"),
    "FHS_PAY_03": ("VNPAY", r"vnpay"),
    "FHS_PAY_04": ("Ví ShopeePay", r"shopeepay|airpay|shopee"),
    "FHS_PAY_05": ("Ví Momo", r"momo"),
    "FHS_PAY_06": ("ATM / Internet Banking", r"vnpay|napas|zalopay|payoo|onepay"),
    "FHS_PAY_07": ("Visa / Master / JCB", r"vnpay|cybersource|onepay|zalopay|payoo|napas"),
}

# Ngưỡng phi chức năng (nhóm tự đặt, ghi rõ trong báo cáo)
PAGE_LOAD_MAX_SEC = 3.0
BROKEN_LINK_SAMPLE = 60

# File kết quả và file báo cáo Excel để ghi ngược
RESULTS_JSON = os.path.join(os.path.dirname(__file__), "results.json")
SCREENSHOT_DIR = os.path.join(os.path.dirname(__file__), "screenshots")
