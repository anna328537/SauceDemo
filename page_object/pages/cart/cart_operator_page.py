from page_object.core_page.core_element import CoreLocator
from page_object.core_page.core_page import CorePage
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


# 購物車頁 /cart.html
# 目前只放 MENU 需要的元素，其他元素等做 CART 模組時再加
# 定位於 2026-12-04 用 Playwright 實際打開網站確認
class CartLocator:
    # 頁面上的標題文字（Your Cart）
    # 商品列表頁等其他頁面也用 data-test="title"，換頁時可能先讀到上一頁的標題，
    # 所以加上條件：購物車列表（data-test="cart-list"）也在畫面上時才算，確保讀到的是購物車頁的標題
    title = CoreLocator(name='title', xpath='//*[@data-test="title"][//*[@data-test="cart-list"]]')
    # 購物車列表裡的第一項商品：用來判斷購物車是不是空的
    first_cart_item = CoreLocator(
        name='first_cart_item',
        xpath='(//*[@data-test="cart-list"]//*[@data-test="inventory-item"])[1]')


class CartOperator(CorePage[PlaywrightDriver]):
    def get_current_url(self):
        return self._driver.page.url

    def get_title_text(self):
        # find_element 會先等標題出現，可以順便確認頁面已載入
        return self._driver.find_element(CartLocator.title).get_text_content()

    def is_any_cart_item_visible(self):
        # 不等待：購物車頁已載入後（先呼叫 get_title_text），直接看「現在」有沒有商品
        return self._driver.find_element(CartLocator.first_cart_item, wait_until_element=False).is_visible()
