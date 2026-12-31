from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from page_object.core_page.core_element import CoreLocator
from page_object.core_page.core_page import CorePage
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


# 購物車頁 /cart.html
# 目前只放 MENU、E2E 需要的元素，其他元素等做 CART 模組時再加
# 定位於 2026-12-04 用 Playwright 實際打開網站確認；E2E 用的元素於 2026-12-29 參考 Codegen 錄製結果確認
class CartLocator:
    # 頁面上的標題文字（Your Cart）
    # 商品列表頁等其他頁面也用 data-test="title"，換頁時可能先讀到上一頁的標題，
    # 所以加上條件：購物車列表（data-test="cart-list"）也在畫面上時才算，確保讀到的是購物車頁的標題
    title = CoreLocator(name='title', xpath='//*[@data-test="title"][//*[@data-test="cart-list"]]')
    # 購物車列表裡的第一項商品：用來判斷購物車是不是空的
    first_cart_item = CoreLocator(
        name='first_cart_item',
        xpath='(//*[@data-test="cart-list"]//*[@data-test="inventory-item"])[1]')

    # ===== 購物車商品（多筆）=====
    # 結帳總覽頁也有 data-test="cart-list"，所以限定在購物車頁的內容區（data-test="cart-contents-container"）裡
    item_names = CoreLocator(
        name='item_names',
        xpath='//*[@data-test="cart-contents-container"]//*[@data-test="inventory-item"]//*[@data-test="inventory-item-name"]')
    item_prices = CoreLocator(
        name='item_prices',
        xpath='//*[@data-test="cart-contents-container"]//*[@data-test="inventory-item"]//*[@data-test="inventory-item-price"]')
    item_quantities = CoreLocator(
        name='item_quantities',
        xpath='//*[@data-test="cart-contents-container"]//*[@data-test="inventory-item"]//*[@data-test="item-quantity"]')

    checkout_button = CoreLocator(name='checkout_button', xpath='//*[@data-test="checkout"]')
    continue_shopping_button = CoreLocator(name='continue_shopping_button', xpath='//*[@data-test="continue-shopping"]')

    # 依商品名稱找該商品的 Remove 按鈕（和商品列表頁相同做法：用畫面上的商品名稱找，不用自己轉代稱）
    @staticmethod
    def remove_button(item_name: str) -> CoreLocator:
        return CoreLocator(
            name=f'remove_button({item_name})',
            xpath=f'//*[@data-test="cart-contents-container"]//*[@data-test="inventory-item"][.//*[@data-test="inventory-item-name" and normalize-space()="{item_name}"]]//button[starts-with(@data-test,"remove-")]')


class CartOperator(CorePage[PlaywrightDriver]):
    def get_current_url(self):
        return self._driver.page.url

    def get_title_text(self):
        # find_element 會先等標題出現，可以順便確認頁面已載入
        return self._driver.find_element(CartLocator.title).get_text_content()

    def is_any_cart_item_visible(self):
        # 不等待：購物車頁已載入後（先呼叫 get_title_text），直接看「現在」有沒有商品
        return self._driver.find_element(CartLocator.first_cart_item, wait_until_element=False).is_visible()

    def click_checkout(self):
        self._driver.find_element(CartLocator.checkout_button).click()

    def click_continue_shopping(self):
        self._driver.find_element(CartLocator.continue_shopping_button).click()

    def click_remove(self, item_name):
        self._driver.find_element(CartLocator.remove_button(item_name)).click()

    def is_item_hidden(self, item_name, timeout=None):
        # 等這項商品從購物車消失（以它的 Remove 按鈕消失判斷）；等不到就回傳 False
        try:
            self._driver.find_element(CartLocator.remove_button(item_name),
                                      wait_until_element=False).wait_hidden(timeout=timeout)
            return True
        except PlaywrightTimeoutError:
            return False

    # 多筆元素：框架的 find_element 只回傳單一元素，所以透過 driver 提供的 page 讀出全部文字
    # 不等待：要先呼叫 get_title_text 確認頁面已載入
    def get_item_names(self):
        return self._get_all_texts(CartLocator.item_names)

    def get_item_prices(self):
        return self._get_all_texts(CartLocator.item_prices)

    def get_item_quantities(self):
        return self._get_all_texts(CartLocator.item_quantities)

    def _get_all_texts(self, locator: CoreLocator):
        texts = self._driver.page.locator(f'xpath={locator.get_locator()}').all_text_contents()
        return [text.strip() for text in texts]
