import allure

from page_object.pages.header.header_operator_page import HeaderOperator
from page_object.pages.inventory.inventory_operator_page import InventoryOperator
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


# 商品列表頁的 UI 操作
# 目前只放 MENU 前置作業（購物車已有商品）與 E2E 需要的方法，其他等做 INV 模組時再加
class InventoryService:
    REMOVE_TEXT = 'Remove'
    ADD_TO_CART_TEXT = 'Add to cart'
    # 網站固定的商品資料（PRD 4.2 商品資料表）：商品名稱 → 價格
    CATALOG = {
        'Sauce Labs Backpack': '$29.99',
        'Sauce Labs Bike Light': '$9.99',
        'Sauce Labs Bolt T-Shirt': '$15.99',
        'Sauce Labs Fleece Jacket': '$49.99',
        'Sauce Labs Onesie': '$7.99',
        'Test.allTheThings() T-Shirt (Red)': '$15.99',
    }

    def __init__(self, driver: PlaywrightDriver):
        self.inventory_operator = InventoryOperator(driver)
        self.header_operator = HeaderOperator(driver)

    @allure.step('UI 將商品 {item_name} 加入購物車')
    def add_item_to_cart_and_verify(self, item_name):
        # 加入後該商品按鈕變成 Remove
        self.inventory_operator.click_add_to_cart(item_name)
        button_text = self.inventory_operator.get_item_button_text(item_name)
        assert button_text == self.REMOVE_TEXT, \
            f'{item_name} 加入購物車後按鈕應為 {self.REMOVE_TEXT}，實際為 {button_text}'

    @allure.step('UI 讀取購物車徽章數字')
    def get_cart_count_and_verify(self, expected_count):
        # 回傳徽章上的數字
        count = int(self.header_operator.get_cart_badge_text())
        assert count == expected_count, f'購物車徽章應為 {expected_count}，實際為 {count}'
        return count

    @allure.step('UI 讀取商品列表並確認商品資料正確')
    def get_inventory_items_and_verify(self):
        # TC-E2E-001 步驟 2（REQ-INV-01、02）：要在商品列表頁呼叫
        # 6 項商品都有圖片、名稱、描述、價格與 Add to cart 按鈕；名稱與價格與 PRD 4.2 一致
        # 回傳 {商品名稱: 價格}
        self.inventory_operator.get_title_text()  # 會等列表頁標題出現，代表頁面已載入
        names = self.inventory_operator.get_item_names()
        prices = self.inventory_operator.get_item_prices()
        descriptions = self.inventory_operator.get_item_descriptions()
        button_texts = self.inventory_operator.get_item_button_texts()
        image_sources = self.inventory_operator.get_item_image_sources()
        expected_count = len(self.CATALOG)

        assert len(names) == expected_count, f'商品應有 {expected_count} 項，實際為 {len(names)} 項：{names}'
        items = dict(zip(names, prices))
        assert items == self.CATALOG, f'商品名稱與價格應為 {self.CATALOG}，實際為 {items}'
        assert len(image_sources) == expected_count and all(image_sources), \
            f'應有 {expected_count} 張商品圖片（src 不為空），實際為 {image_sources}'
        assert len(descriptions) == expected_count and all(descriptions), f'有商品沒有描述：{descriptions}'
        assert button_texts == [self.ADD_TO_CART_TEXT] * expected_count, \
            f'商品按鈕應都為 {self.ADD_TO_CART_TEXT}，實際為 {button_texts}'
        return items
