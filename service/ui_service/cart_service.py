import allure

from page_object.pages.cart.cart_operator_page import CartOperator
from page_object.pages.checkout_info.checkout_info_operator_page import CheckoutInfoOperator
from page_object.pages.header.header_operator_page import HeaderOperator
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


# 購物車頁的 UI 操作
# 目前只放 MENU 前置作業（位於購物車頁）與 E2E 需要的方法，其他等做 CART 模組時再加
class CartService:
    CART_TITLE = 'Your Cart'
    CART_PATH = 'cart.html'
    CHECKOUT_INFO_TITLE = 'Checkout: Your Information'
    CHECKOUT_INFO_PATH = 'checkout-step-one.html'

    def __init__(self, driver: PlaywrightDriver, base_url):
        self.base_url = base_url
        self.cart_operator = CartOperator(driver)
        self.header_operator = HeaderOperator(driver)
        self.checkout_info_operator = CheckoutInfoOperator(driver)

    @allure.step('UI 點擊購物車圖示進入購物車頁')
    def open_cart_page_and_verify(self):
        # 回傳頁面標題文字
        self.header_operator.click_cart_link()
        title = self.cart_operator.get_title_text()
        expected_url = f'{self.base_url}{self.CART_PATH}'
        current_url = self.cart_operator.get_current_url()
        assert current_url == expected_url, f'網址應為 {expected_url}，實際為 {current_url}'
        assert title == self.CART_TITLE, f'頁面標題應為 {self.CART_TITLE}，實際為 {title}'
        return title

    @allure.step('UI 讀取購物車商品並確認與加入的一致')
    def get_cart_items_and_verify(self, expected_items):
        # TC-E2E-001 步驟 4、10（REQ-CART-01、REQ-CHKDONE-02、REQ-NFR-02）：要在購物車頁呼叫
        # expected_items：[{'name': 商品名稱, 'price': '$7.99'}, ...]；空清單代表購物車應為 0 項
        # 名稱、價格與加入的一致（不比順序），QTY 皆為 1；徽章數字等於商品數（0 項時徽章不顯示）
        # 回傳 [{'name': ..., 'price': ...}, ...]
        self.cart_operator.get_title_text()  # 會等購物車頁標題出現，代表頁面已載入
        names = self.cart_operator.get_item_names()
        prices = self.cart_operator.get_item_prices()
        quantities = self.cart_operator.get_item_quantities()
        items = [{'name': name, 'price': price} for name, price in zip(names, prices)]
        assert sorted(items, key=lambda item: item['name']) == sorted(expected_items, key=lambda item: item['name']), \
            f'購物車商品應為 {expected_items}，實際為 {items}'
        assert quantities == ['1'] * len(expected_items), f'每項商品 QTY 應為 1，實際為 {quantities}'
        self._verify_cart_badge(len(expected_items))
        return items

    @allure.step('UI 點擊 Checkout 進入結帳資料頁')
    def go_to_checkout_and_verify(self, expected_count):
        # TC-E2E-001 步驟 5（REQ-CART-04、REQ-CHKINFO-01、REQ-NFR-02）
        # 網址、標題正確，顯示 3 個輸入框；徽章數字等於 expected_count；回傳頁面標題文字
        self.cart_operator.click_checkout()
        title = self.checkout_info_operator.get_title_text()
        expected_url = f'{self.base_url}{self.CHECKOUT_INFO_PATH}'
        current_url = self.checkout_info_operator.get_current_url()
        assert current_url == expected_url, f'網址應為 {expected_url}，實際為 {current_url}'
        assert title == self.CHECKOUT_INFO_TITLE, f'頁面標題應為 {self.CHECKOUT_INFO_TITLE}，實際為 {title}'
        assert self.checkout_info_operator.is_first_name_input_visible(), 'First Name 輸入框沒有顯示'
        assert self.checkout_info_operator.is_last_name_input_visible(), 'Last Name 輸入框沒有顯示'
        assert self.checkout_info_operator.is_postal_code_input_visible(), 'Zip/Postal Code 輸入框沒有顯示'
        self._verify_cart_badge(expected_count)
        return title

    # ===== 只給 Service 內部用 =====
    def _verify_cart_badge(self, expected_count):
        # 0 項時徽章不顯示；其他情況徽章數字等於 expected_count
        if expected_count == 0:
            assert self.header_operator.is_cart_badge_hidden(), '購物車為空時徽章仍顯示'
            return
        count = int(self.header_operator.get_cart_badge_text())
        assert count == expected_count, f'購物車徽章應為 {expected_count}，實際為 {count}'
