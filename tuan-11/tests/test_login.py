from pages.login_page import LoginPage, SecurePage


def test_login_success_and_logout(driver, base_url):
    page = LoginPage(driver, base_url).open()
    page.login('tomsmith', 'SuperSecretPassword!')
    secure = SecurePage(driver, base_url)
    assert secure.is_logged_in()
    assert 'You logged into a secure area!' in page.message()
    secure.logout()
    assert page.current_url.endswith('/login')
    assert 'You logged out of the secure area!' in page.message()


def test_login_invalid(driver, base_url):
    page = LoginPage(driver, base_url).open()
    page.login('tomsmith', 'wrong-password')
    assert page.current_url.endswith('/login')
    assert 'Your password is invalid!' in page.message()
