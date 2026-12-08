import pytest
from pages.t7_pages import JavaScriptAlertsPage, ContextMenuPage


@pytest.mark.parametrize('kind,accept,value,expected_alert,expected_result', [
    ('alert', True, None, 'I am a JS Alert', 'You successfully clicked an alert'),
    ('confirm', True, None, 'I am a JS Confirm', 'You clicked: Ok'),
    ('confirm', False, None, 'I am a JS Confirm', 'You clicked: Cancel'),
    ('prompt', True, 'W3 Week 11', 'I am a JS prompt', 'You entered: W3 Week 11'),
    ('prompt', False, None, 'I am a JS prompt', 'You entered: null'),
])
def test_javascript_dialogs(driver, base_url, kind, accept, value, expected_alert, expected_result):
    page = JavaScriptAlertsPage(driver, base_url).open()
    message, result = page.handle(kind, accept, value)
    assert message == expected_alert
    assert result == expected_result


def test_context_click(driver, base_url):
    page = ContextMenuPage(driver, base_url).open()
    assert page.right_click() == 'You selected a context menu'
