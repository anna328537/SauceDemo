from page_object.core_page.core_element import CoreLocator
from page_object.core_page.core_page import CorePage
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


# 商品列表頁 /inventory.html
# 目前只放登入驗證需要的元素，其他元素等做 INV 模組時再加
class InventoryLocator:
    # 頁面上的標題文字（Products）
    title = CoreLocator(name='title', xpath='//*[@data-test="title"]')


class InventoryOperator(CorePage[PlaywrightDriver]):
    def get_current_url(self):
        return self._driver.page.url

    def get_title_text(self):
        # find_element 會先等標題出現，可以順便確認頁面已載入
        return self._driver.find_element(InventoryLocator.title).get_text_content()
