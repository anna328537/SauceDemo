import allure

from page_object.pages.inventory.inventory_operator_page import InventoryOperator
from page_object.pages.login.login_operator_page import LoginOperator
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


# 登入相關的 UI 操作（對應 TC-LOGIN-001）
# 命名規則：動作_對象_..._and_verify；只給 Service 內部用的方法用底線開頭
# 帳號密碼不在這裡讀檔：由 conftest 的 get_token fixture 從 config/token.json 讀出後當參數傳進來
class LoginService:
    # 網站固定顯示的文字（依 PRD 驗收條件）
    INVENTORY_TITLE = 'Products'
    INVENTORY_PATH = 'inventory.html'

    def __init__(self, driver: PlaywrightDriver, base_url):
        # base_url 由 conftest 的 fixture 從 config.ini 讀出後傳進來，例如 https://www.saucedemo.com/
        self.base_url = base_url
        self.login_operator = LoginOperator(driver)
        self.inventory_operator = InventoryOperator(driver)

    @allure.step('UI 以帳號 {username} 登入')
    def login_and_verify(self, username, password):
        # TC-LOGIN-001；也給「已登入」的 fixture 當前置作業用
        # 回傳商品列表頁的標題文字
        self.login_operator.input_username(username)
        self.login_operator.input_password(password)
        self.login_operator.click_login_button()
        return self._verify_inventory_page_opened()

    # ===== 只給 Service 內部用 =====
    def _verify_inventory_page_opened(self):
        # 先讀標題（會等標題出現，代表頁面已載入），再檢查網址
        title = self.inventory_operator.get_title_text()
        expected_url = f'{self.base_url}{self.INVENTORY_PATH}'
        current_url = self.inventory_operator.get_current_url()
        assert current_url == expected_url, f'網址應為 {expected_url}，實際為 {current_url}'
        assert title == self.INVENTORY_TITLE, f'頁面標題應為 {self.INVENTORY_TITLE}，實際為 {title}'
        return title
