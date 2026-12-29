from page_object.core_page.core_element import CoreLocator
from page_object.core_page.core_page import CorePage
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


# 商品列表頁 /inventory.html
# 目前只放 LOGIN、MENU、E2E 需要的元素，其他元素等做 INV 模組時再加
# 定位於 2026-12-04 用 Playwright 實際打開網站確認；E2E 用的元素於 2026-12-29 確認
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

    # ===== 列表上的所有商品（多筆）=====
    # 購物車頁的商品也用 data-test="inventory-item"，所以限定在商品列表（inventory-list）裡
    item_names = CoreLocator(
        name='item_names',
        xpath='//*[@data-test="inventory-list"]//*[@data-test="inventory-item"]//*[@data-test="inventory-item-name"]')
    item_descriptions = CoreLocator(
        name='item_descriptions',
        xpath='//*[@data-test="inventory-list"]//*[@data-test="inventory-item"]//*[@data-test="inventory-item-desc"]')
    item_prices = CoreLocator(
        name='item_prices',
        xpath='//*[@data-test="inventory-list"]//*[@data-test="inventory-item"]//*[@data-test="inventory-item-price"]')
    # 商品圖片的 data-test 是 inventory-item-商品代稱-img，用 ends-with 的寫法（XPath 1.0 沒有 ends-with）比對
    item_images = CoreLocator(
        name='item_images',
        xpath='//*[@data-test="inventory-list"]//*[@data-test="inventory-item"]//img'
              '[substring(@data-test, string-length(@data-test) - 3) = "-img"]')
    # 每項商品的按鈕（Add to cart 或 Remove）
    item_buttons = CoreLocator(
        name='item_buttons',
        xpath='//*[@data-test="inventory-list"]//*[@data-test="inventory-item"]//button')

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

    # 多筆元素：框架的 find_element 只回傳單一元素，所以透過 driver 提供的 page 讀出全部文字
    # 不等待：要先呼叫 get_title_text 確認頁面已載入
    def get_item_names(self):
        return self._get_all_texts(InventoryLocator.item_names)

    def get_item_descriptions(self):
        return self._get_all_texts(InventoryLocator.item_descriptions)

    def get_item_prices(self):
        return self._get_all_texts(InventoryLocator.item_prices)

    def get_item_button_texts(self):
        return self._get_all_texts(InventoryLocator.item_buttons)

    def get_item_image_sources(self):
        # 回傳每張商品圖片的 src；不用 is_visible 判斷：圖片還沒載入完時尺寸為 0，is_visible 會回傳 False
        images = self._driver.page.locator(f'xpath={InventoryLocator.item_images.get_locator()}').all()
        return [image.get_attribute('src') or '' for image in images]

    def _get_all_texts(self, locator: CoreLocator):
        texts = self._driver.page.locator(f'xpath={locator.get_locator()}').all_text_contents()
        return [text.strip() for text in texts]
