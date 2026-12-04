import allure

from page_object.pages.cart.cart_operator_page import CartOperator
from page_object.pages.header.header_operator_page import HeaderOperator
from page_object.pages.inventory.inventory_operator_page import InventoryOperator
from page_object.pages.login.login_operator_page import LoginOperator
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


# 側邊選單相關的 UI 操作（對應 TC-MENU-001～003、005～007、009）
# 命名規則：動作_對象_..._and_verify；只給 Service 內部用的方法用底線開頭
# 每個對外方法都從「選單收起」開始：需要時自己先開選單
class MenuService:
    # 網站固定顯示的文字（依 PRD 驗收條件）
    MENU_ITEM_NAMES = ['All Items', 'About', 'Logout', 'Reset App State']
    INVENTORY_TITLE = 'Products'
    INVENTORY_PATH = 'inventory.html'
    CART_PATH = 'cart.html'
    ADD_TO_CART_TEXT = 'Add to cart'
    ABOUT_URL = 'https://saucelabs.com/'

    def __init__(self, driver: PlaywrightDriver, base_url):
        self.base_url = base_url
        self.header_operator = HeaderOperator(driver)
        self.inventory_operator = InventoryOperator(driver)
        self.cart_operator = CartOperator(driver)
        self.login_operator = LoginOperator(driver)

    @allure.step('UI 開啟側邊選單')
    def open_menu_and_verify(self):
        # TC-MENU-001；也給「選單已開啟」的 fixture 當前置作業用
        # 只驗證「包含」4 個選項（實際另有 Dynamic Catalog，PRD 未列）
        self._open_menu()
        for item_name in self.MENU_ITEM_NAMES:
            assert self.header_operator.is_menu_item_visible(item_name), f'選單沒有顯示 {item_name}'

    @allure.step('UI 關閉側邊選單')
    def close_menu_and_verify(self):
        # TC-MENU-002：「選單收起」以 4 個選項都不可見驗證
        self.header_operator.click_close_menu()
        for item_name in self.MENU_ITEM_NAMES:
            assert self.header_operator.is_menu_item_hidden(item_name), f'選單收起後仍顯示 {item_name}'

    @allure.step('UI 點擊 All Items 回到商品列表')
    def go_to_all_items_and_verify(self):
        # TC-MENU-003：回到商品列表頁，回傳頁面標題文字
        self._open_menu()
        self.header_operator.click_all_items()
        title = self.inventory_operator.get_title_text()
        expected_url = f'{self.base_url}{self.INVENTORY_PATH}'
        current_url = self.inventory_operator.get_current_url()
        assert current_url == expected_url, f'網址應為 {expected_url}，實際為 {current_url}'
        assert title == self.INVENTORY_TITLE, f'頁面標題應為 {self.INVENTORY_TITLE}，實際為 {title}'
        return title

    @allure.step('UI 登出')
    def logout_and_verify(self):
        # TC-MENU-005：回到登入頁，帳號、密碼欄位都顯示
        self._open_menu()
        self.header_operator.click_logout()
        assert self.login_operator.is_username_input_visible(), 'Username 輸入框沒有顯示'
        assert self.login_operator.is_password_input_visible(), 'Password 輸入框沒有顯示'
        current_url = self.login_operator.get_current_url()
        assert current_url == self.base_url, f'網址應為 {self.base_url}，實際為 {current_url}'

    @allure.step('UI 重設 App 狀態並確認購物車已清空')
    def reset_app_state_and_verify_cart_cleared(self):
        # TC-MENU-006：徽章消失 → 進購物車頁 → 0 項商品
        self._reset_app_state()
        self.header_operator.click_cart_link()
        self.cart_operator.get_title_text()  # 會等購物車頁標題出現，代表頁面已載入
        expected_url = f'{self.base_url}{self.CART_PATH}'
        current_url = self.cart_operator.get_current_url()
        assert current_url == expected_url, f'網址應為 {expected_url}，實際為 {current_url}'
        assert not self.cart_operator.is_any_cart_item_visible(), '購物車頁仍有商品'

    @allure.step('UI 重設 App 狀態並確認商品按鈕變回 Add to cart')
    def reset_app_state_and_verify_buttons_restored(self, item_names):
        # TC-MENU-007（BUG-01，xfail）：不重新整理頁面，直接檢查列表頁按鈕
        self._reset_app_state()
        for item_name in item_names:
            button_text = self.inventory_operator.get_item_button_text(item_name)
            assert button_text == self.ADD_TO_CART_TEXT, \
                f'{item_name} 的按鈕文字應為 {self.ADD_TO_CART_TEXT}，實際為 {button_text}'
        # 「6 項商品都顯示 Add to cart」以「列表上沒有任何 Remove 按鈕」驗證
        assert not self.inventory_operator.is_any_remove_button_visible(), '列表上仍有 Remove 按鈕'

    @allure.step('UI 讀取 About 連結網址')
    def get_about_link_and_verify(self):
        # TC-MENU-009：只讀 href，不點擊進入外部網站；回傳讀到的網址
        self._open_menu()
        href = self.header_operator.get_about_link_href()
        assert href == self.ABOUT_URL, f'About 連結應為 {self.ABOUT_URL}，實際為 {href}'
        return href

    # ===== 只給 Service 內部用 =====
    def _open_menu(self):
        self.header_operator.click_open_menu()
        assert self.header_operator.is_menu_opened(), '側邊選單沒有開啟'

    def _reset_app_state(self):
        # 開選單 → Reset App State → 徽章消失
        self._open_menu()
        self.header_operator.click_reset_app_state()
        assert self.header_operator.is_cart_badge_hidden(), 'Reset App State 後購物車徽章仍顯示'
