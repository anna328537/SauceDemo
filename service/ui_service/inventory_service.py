import allure

from page_object.pages.header.header_operator_page import HeaderOperator
from page_object.pages.inventory.inventory_operator_page import InventoryOperator
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


# 商品列表頁的 UI 操作
# 目前只放 MENU 前置作業（購物車已有商品）需要的方法，其他等做 INV 模組時再加
class InventoryService:
    REMOVE_TEXT = 'Remove'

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
