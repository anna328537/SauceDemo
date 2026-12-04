from page_object.core_page.core_element import CoreLocator
from page_object.core_page.core_page import CorePage
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


# 商品列表頁 /inventory.html
# 目前只放 LOGIN、MENU 需要的元素，其他元素等做 INV 模組時再加
# 定位於 2026-12-04 用 Playwright 實際打開網站確認
class InventoryLocator:
    # 頁面上的標題文字（Products）
    # 購物車頁等其他頁面也用 data-test="title"，換頁時可能先讀到上一頁的標題，
    # 所以加上條件：商品列表（data-test="inventory-list"）也在畫面上時才算，確保讀到的是商品列表頁的標題
    title = CoreLocator(name='title', xpath='//*[@data-test="title"][//*[@data-test="inventory-list"]]')

    # 畫面上第一個 Remove 按鈕：用來判斷「列表上還有沒有已加入購物車的商品」
    # Remove 按鈕的 data-test 都是 remove-商品代稱，用 starts-with 比對
    # 購物車頁的商品也用 data-test="inventory-item"，所以限定在商品列表（inventory-list）裡
    first_remove_button = CoreLocator(
        name='first_remove_button',
        xpath='(//*[@data-test="inventory-list"]//*[@data-test="inventory-item"]//button[starts-with(@data-test,"remove-")])[1]')

    # ===== 依商品名稱找按鈕 =====
    # 按鈕的 data-test 是由商品名稱轉成的代稱（例如 add-to-cart-sauce-labs-backpack），
    # 改用畫面上的商品名稱（data-test="inventory-item-name"）找到那一項商品，再找裡面的按鈕，不用自己轉代稱
    @staticmethod
    def item_button(item_name: str) -> CoreLocator:
        # 這項商品的按鈕（不論目前是 Add to cart 還是 Remove），給讀按鈕文字用
        return CoreLocator(
            name=f'item_button({item_name})',
            xpath=f'//*[@data-test="inventory-list"]//*[@data-test="inventory-item"][.//*[@data-test="inventory-item-name" and normalize-space()="{item_name}"]]//button')

    @staticmethod
    def add_to_cart_button(item_name: str) -> CoreLocator:
        return CoreLocator(
            name=f'add_to_cart_button({item_name})',
            xpath=f'//*[@data-test="inventory-list"]//*[@data-test="inventory-item"][.//*[@data-test="inventory-item-name" and normalize-space()="{item_name}"]]//button[starts-with(@data-test,"add-to-cart-")]')


class InventoryOperator(CorePage[PlaywrightDriver]):
    def get_current_url(self):
        return self._driver.page.url

    def get_title_text(self):
        # find_element 會先等標題出現，可以順便確認頁面已載入
        return self._driver.find_element(InventoryLocator.title).get_text_content()

    def click_add_to_cart(self, item_name):
        self._driver.find_element(InventoryLocator.add_to_cart_button(item_name)).click()

    def get_item_button_text(self, item_name):
        return self._driver.find_element(InventoryLocator.item_button(item_name)).get_text_content()

    def is_any_remove_button_visible(self):
        # 不等待：列表頁已載入後，直接看畫面上「現在」有沒有 Remove 按鈕
        return self._driver.find_element(InventoryLocator.first_remove_button, wait_until_element=False).is_visible()
