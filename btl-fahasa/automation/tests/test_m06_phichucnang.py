"""FHS-M06 – Phi chức năng (GUI, hiệu năng, bảo mật cơ bản)."""
import re
from urllib.parse import urljoin, urlparse

import pytest
import requests

import config
from pages.base import BasePage

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124 INT1401-student-test"}


@pytest.mark.tc("FHS_GUI_02")
def test_responsive_mobile(driver):
    driver.set_window_size(390, 844)
    p = BasePage(driver)
    p.open(config.URLS["home"])
    sw, cw = driver.execute_script(
        "return [document.documentElement.scrollWidth, document.documentElement.clientWidth]")
    assert sw <= cw + 2, f"Có thanh cuộn ngang ở màn hình 390px (scrollWidth={sw} > {cw})"


@pytest.mark.tc("FHS_GUI_03")
def test_lien_ket_hong(driver):
    p = BasePage(driver)
    p.open(config.URLS["home"])
    hrefs = driver.execute_script("return [...document.querySelectorAll('a[href]')].map(a => a.href)")
    links = sorted({h.split("#")[0] for h in hrefs
                    if h.startswith("http") and "fahasa.com" in urlparse(h).netloc})[:config.BROKEN_LINK_SAMPLE]
    broken = []
    for url in links:  # tuần tự, có timeout -> không gây tải cho máy chủ
        try:
            r = requests.get(url, headers=UA, timeout=15, allow_redirects=True, stream=True)
            if r.status_code >= 400:
                broken.append(f"{r.status_code} {url}")
            r.close()
        except requests.RequestException as e:
            broken.append(f"ERR {url} ({type(e).__name__})")
    assert not broken, f"{len(broken)}/{len(links)} liên kết hỏng: {broken[:5]}"


@pytest.mark.tc("FHS_PERF_01")
def test_thoi_gian_tai_trang_chu(driver):
    p = BasePage(driver)
    p.open(config.URLS["home"])
    t = driver.execute_script(
        "const n = performance.getEntriesByType('navigation')[0];"
        "return [n.domContentLoadedEventEnd, n.loadEventEnd].map(x => x/1000);")
    dcl, load = t
    assert load <= config.PAGE_LOAD_MAX_SEC, f"Tải trang chủ {load:.2f}s (DOMContentLoaded {dcl:.2f}s) > ngưỡng {config.PAGE_LOAD_MAX_SEC}s"


@pytest.mark.tc("FHS_SEC_01")
def test_chuyen_huong_https():
    r = requests.get("http://fahasa.com", headers=UA, timeout=20, allow_redirects=True)
    assert r.url.startswith("https://"), f"Không chuyển sang HTTPS: {r.url}"
    hsts = r.headers.get("Strict-Transport-Security")
    print("HSTS:", hsts)  # ghi nhận thêm, không bắt buộc


@pytest.mark.tc("FHS_SEC_03")
def test_cookie_phien_an_toan(logged_in):
    session_like = [c for c in logged_in.get_cookies()
                    if re.search(r"sess|frontend|phpsess", c["name"], re.I)]
    assert session_like, "Không tìm thấy cookie phiên (đổi regex theo tên cookie thực tế)"
    bad = [c["name"] for c in session_like if not (c.get("secure") and c.get("httpOnly"))]
    assert not bad, f"Cookie phiên thiếu cờ Secure/HttpOnly: {bad}"


@pytest.mark.tc("FHS_CMP_01")
def test_tuong_thich_trinh_duyet(driver):
    """Chạy lại file này với FHS_BROWSER=chrome / edge / firefox để phủ nhiều trình duyệt."""
    from pages.fahasa import SearchPage
    sp = SearchPage(driver)
    sp.search_via_box(config.BOOK_TITLE)
    assert sp.titles(), f"[{config.BROWSER}] Không hiển thị kết quả tìm kiếm"
    links = driver.execute_script("return [...document.querySelectorAll('img')].filter(i => i.complete && i.naturalWidth===0).length")
    assert links == 0, f"[{config.BROWSER}] Có {links} ảnh không tải được"
