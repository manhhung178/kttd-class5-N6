from pages.t9_pages import EntryAdPage, DisappearingElementsPage


def test_entry_ad_close_and_reopen(driver, base_url):
    page = EntryAdPage(driver, base_url).open()
    assert 'THIS IS A MODAL WINDOW' in page.title().upper()
    page.close_ad()
    page.reopen_ad()
    assert 'THIS IS A MODAL WINDOW' in page.title().upper()
    page.close_ad()


def test_disappearing_elements(driver, base_url):
    page = DisappearingElementsPage(driver, base_url).open()
    # Gallery là ngẫu nhiên: mỗi trạng thái hợp lệ đều phải pass.
    required = {'Home', 'About', 'Contact Us', 'Portfolio'}
    for i in range(5):
        if i:
            page.refresh()
        names, gallery_count = page.snapshot()
        assert page.required_links_visible()
        assert set(names) in (required, required | {'Gallery'})
        assert len(names) == 4 + gallery_count
        assert gallery_count in (0, 1)
