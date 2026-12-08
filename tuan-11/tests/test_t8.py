from pages.t8_pages import InfiniteScrollPage, FloatingMenuPage
from locators import FloatingLocators as F


def test_infinite_scroll(driver, base_url, evidence_dir):
    page = InfiniteScrollPage(driver, base_url).open()
    for _ in range(2):
        before, after = page.scroll_and_load()
        assert after > before
    assert page.current_url.endswith('/infinite_scroll')
    assert page.screenshot(evidence_dir / 't8_infinite_scroll.png').stat().st_size > 0


def test_floating_menu(driver, base_url, evidence_dir):
    page = FloatingMenuPage(driver, base_url).open()
    page.scroll_down()
    assert page.wait_menu_in_viewport()
    assert page.screenshot(evidence_dir / 't8_floating_menu.png', F.MENU).stat().st_size > 0
    page.click_news()
    assert page.current_url.endswith('#news')
