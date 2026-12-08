"""Descriptor tương tự mục 6.3: đọc/ghi giá trị ô nhập liệu."""
class BasePageElement:
    def __init__(self, locator):
        self.locator = locator

    def __set__(self, obj, value):
        obj.input_text(self.locator, value)

    def __get__(self, obj, owner=None):
        if obj is None:
            return self
        return obj.visible(self.locator).get_attribute('value')
