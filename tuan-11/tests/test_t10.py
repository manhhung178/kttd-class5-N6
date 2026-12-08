from pages.t10_page import DragAndDropPage


def test_drag_drop_swap_and_restore(driver, base_url, evidence_dir, record_property):
    page = DragAndDropPage(driver, base_url).open()
    assert page.labels() == ('A', 'B')
    record_property('drag_method_1', page.swap())
    assert page.labels() == ('B', 'A')
    record_property('drag_method_2', page.swap())
    assert page.labels() == ('A', 'B')
    page.screenshot(evidence_dir / 't10_restored.png')
