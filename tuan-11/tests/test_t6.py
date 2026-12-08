from pages.t6_pages import AddRemoveElementsPage, ChallengingDomPage


def test_add_remove_elements(driver, base_url):
    page = AddRemoveElementsPage(driver, base_url).open()
    assert page.count() == 0
    page.add()
    page.add()
    assert page.count() == 2
    page.remove_one()
    assert page.count() == 1
    page.remove_one()
    assert page.count() == 0


def test_challenging_dom_after_refresh(driver, base_url):
    page = ChallengingDomPage(driver, base_url).open()
    before = page.snapshot()
    assert before['buttons'] == 3 and before['rows'] == 10
    assert before['first_cell'] and before['edit'] and before['delete'] and before['canvas']
    page.refresh()
    assert page.snapshot() == before
    assert page.missing_element_handled()
