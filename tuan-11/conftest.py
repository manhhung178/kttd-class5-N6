import os
import re
from pathlib import Path
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service


def pytest_addoption(parser):
    parser.addoption('--base-url', default=os.getenv('BASE_URL', 'https://the-internet.herokuapp.com'))
    parser.addoption('--headed', action='store_true', help='Hiển thị cửa sổ Chrome')
    parser.addoption('--evidence-dir', default='reports/screenshots')

@pytest.fixture
def base_url(request):
    return request.config.getoption('--base-url').rstrip('/')

@pytest.fixture
def evidence_dir(request):
    path = Path(request.config.getoption('--evidence-dir'))
    path.mkdir(parents=True, exist_ok=True)
    return path

@pytest.fixture
def driver(request):
    options = webdriver.ChromeOptions()
    if not request.config.getoption('--headed'):
        options.add_argument('--headless=new')
    options.add_argument('--window-size=1440,1000')
    options.add_argument('--disable-dev-shm-usage')
    if os.getenv('CHROME_BINARY'):
        options.binary_location = os.environ['CHROME_BINARY']
    service = Service(os.environ['CHROMEDRIVER']) if os.getenv('CHROMEDRIVER') else Service()
    browser = webdriver.Chrome(service=service, options=options)
    try:
        browser.set_page_load_timeout(45)
        browser.set_script_timeout(15)
        yield browser
    finally:
        browser.quit()

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    browser = item.funcargs.get('driver')
    if report.failed and browser is not None and report.when in ('setup', 'call'):
        try:
            folder = Path(item.config.getoption('--evidence-dir'))
            folder.mkdir(parents=True, exist_ok=True)
            name = re.sub(r'[^\w.-]+', '_', item.nodeid) + '.png'
            image = folder / name
            if browser.save_screenshot(str(image)):
                report.sections.append(('Ảnh lỗi', str(image)))
                try:
                    from pytest_html import extras
                    report.extras = getattr(report, 'extras', []) + [extras.png(browser.get_screenshot_as_base64(), name='Ảnh lỗi')]
                except ImportError:
                    pass
        except Exception as exc:
            report.sections.append(('Không thể chụp ảnh lỗi', str(exc)))
