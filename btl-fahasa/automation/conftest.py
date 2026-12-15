"""Fixture trình duyệt + ghi kết quả từng ca kiểm thử (theo mã TC) ra results.json."""
import datetime as dt
import json
import os
import sys

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.edge.service import Service as EdgeService
from selenium.webdriver.firefox.service import Service as FirefoxService

sys.path.insert(0, os.path.dirname(__file__))
import config as cfg  # noqa: E402
from pages.fahasa import LoginPage  # noqa: E402

RESULTS = {}


def _service(cls):
    """Nếu có FHS_DRIVER_PATH thì dùng driver tải tay, Selenium sẽ không gọi selenium-manager.exe."""
    if cfg.DRIVER_PATH:
        if not os.path.isfile(cfg.DRIVER_PATH):
            pytest.exit(f"FHS_DRIVER_PATH không tồn tại: {cfg.DRIVER_PATH}", returncode=2)
        return cls(executable_path=cfg.DRIVER_PATH)
    return cls()


def _make_driver():
    b = cfg.BROWSER.lower()
    if b == "firefox":
        opt = webdriver.FirefoxOptions()
        if cfg.HEADLESS:
            opt.add_argument("-headless")
        drv = webdriver.Firefox(options=opt, service=_service(FirefoxService))
    else:
        opt = webdriver.EdgeOptions() if b == "edge" else webdriver.ChromeOptions()
        if cfg.HEADLESS:
            opt.add_argument("--headless=new")
        opt.add_argument("--window-size=1366,900")
        opt.add_argument("--lang=vi-VN")
        if b == "edge":
            drv = webdriver.Edge(options=opt, service=_service(EdgeService))
        else:
            drv = webdriver.Chrome(options=opt, service=_service(ChromeService))
    drv.set_page_load_timeout(60)
    return drv


@pytest.fixture
def driver():
    """Trình duyệt mới cho mỗi test (sạch cookie, giỏ hàng khách)."""
    drv = _make_driver()
    yield drv
    drv.quit()


@pytest.fixture
def logged_in(driver):
    """Trình duyệt đã đăng nhập tài khoản test (cần FHS_USER, FHS_PASSWORD)."""
    if not (cfg.USER and cfg.PASSWORD):
        pytest.skip("Chưa đặt FHS_USER / FHS_PASSWORD")
    lp = LoginPage(driver)
    lp.login(cfg.USER, cfg.PASSWORD)
    if not lp.is_logged_in():
        pytest.fail("Không đăng nhập được bằng tài khoản test (kiểm tra mật khẩu hoặc captcha)")
    return driver


def pytest_configure(config):
    config.addinivalue_line("markers", "tc(id): mã ca kiểm thử trong file Test Report")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    m = item.get_closest_marker("tc")
    if not m:
        return
    tc_ids = m.args
    if rep.when == "call" or (rep.when == "setup" and rep.outcome != "passed"):
        if rep.passed:
            status, note = "Pass", "Tự động: kết quả đúng như mong đợi"
        elif rep.skipped:
            status = "Untested"
            note = str(rep.longrepr[-1]) if isinstance(rep.longrepr, tuple) else "Bỏ qua"
        else:
            status = "Fail"
            msg = getattr(call.excinfo, "value", "")
            note = str(msg).strip().splitlines()[0][:300] if msg else "Lỗi khi chạy"
            drv = item.funcargs.get("driver") or item.funcargs.get("logged_in")
            if drv:
                os.makedirs(cfg.SCREENSHOT_DIR, exist_ok=True)
                path = os.path.join(cfg.SCREENSHOT_DIR, f"{tc_ids[0]}.png")
                try:
                    drv.save_screenshot(path)
                    note += f" (ảnh: screenshots/{tc_ids[0]}.png)"
                except Exception:
                    pass
        rank = {"Untested": 1, "Pass": 2, "Fail": 3}
        for tid in tc_ids:
            # ca có nhiều bộ dữ liệu (parametrize): chỉ cần 1 bộ Fail là cả ca Fail
            if tid in RESULTS and rank[RESULTS[tid]["result"]] > rank[status]:
                continue
            RESULTS[tid] = {"result": status, "actual": note,
                            "date": dt.date.today().strftime("%d/%m/%Y"), "test": item.nodeid}


def pytest_sessionfinish(session, exitstatus):
    if not RESULTS:
        return
    old = {}
    if os.path.exists(cfg.RESULTS_JSON):
        with open(cfg.RESULTS_JSON, encoding="utf-8") as f:
            old = json.load(f)
    old.update(RESULTS)
    with open(cfg.RESULTS_JSON, "w", encoding="utf-8") as f:
        json.dump(old, f, ensure_ascii=False, indent=2)
    print(f"\n>>> Đã ghi {len(RESULTS)} kết quả vào {cfg.RESULTS_JSON}")
