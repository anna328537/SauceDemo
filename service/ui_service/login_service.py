import allure

from page_object.pages.header.header_operator_page import HeaderOperator
from page_object.pages.inventory.inventory_operator_page import InventoryOperator
from page_object.pages.login.login_operator_page import LoginOperator
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


# 登入相關的 UI 操作（對應 TC-LOGIN-001～003）
# 命名規則：動作_對象_..._and_verify；只給 Service 內部用的方法用底線開頭
# 帳號密碼不在這裡讀檔：由 conftest 的 get_token fixture 從 config/token.json 讀出後當參數傳進來
class LoginService:
    # 網站固定顯示的文字（依 PRD 驗收條件）
    LOGIN_BUTTON_TEXT = 'Login'
    INVENTORY_TITLE = 'Products'
    HEADER_TITLE = 'Swag Labs'
    INVENTORY_PATH = 'inventory.html'

    def __init__(self, driver: PlaywrightDriver, base_url):
        # base_url 由 conftest 的 fixture 從 config.ini 讀出後傳進來，例如 https://www.saucedemo.com/
        self.base_url = base_url
        self.login_operator = LoginOperator(driver)
        self.inventory_operator = InventoryOperator(driver)
        self.header_operator = HeaderOperator(driver)

    @allure.step('UI 開啟登入頁')
    def open_login_page_and_verify(self):
        # TC-LOGIN-001：開啟登入頁，確認帳號、密碼欄位與 Login 按鈕都顯示
        self.login_operator.open_login_page(self.base_url)
        self._verify_login_page_opened()
        assert self.login_operator.is_login_button_visible(), 'Login 按鈕沒有顯示'
        button_text = self.login_operator.get_login_button_text()
        assert button_text == self.LOGIN_BUTTON_TEXT, \
            f'Login 按鈕文字應為 {self.LOGIN_BUTTON_TEXT}，實際為 {button_text}'

    @allure.step('UI 在密碼欄輸入文字並確認以遮罩顯示')
    def input_password_and_verify(self, text):
        # TC-LOGIN-001：密碼欄輸入文字後，type 屬性為 password（輸入內容以遮罩顯示）
        # 參數不放進 step 名稱，避免密碼出現在報告上
        self.login_operator.input_password(text)
        input_type = self.login_operator.get_password_input_type()
        assert input_type == 'password', f'Password 輸入框 type 應為 password，實際為 {input_type}'

    @allure.step('UI 以帳號 {username} 登入')
    def login_and_verify(self, username, password):
        # TC-LOGIN-002；也給「已登入」的 fixture 當前置作業用
        # 回傳商品列表頁的標題文字
        self.login_operator.input_username(username)
        self.login_operator.input_password(password)
        self.login_operator.click_login_button()
        return self._verify_inventory_page_opened()

    @allure.step('UI 讀取頁首的網站名稱')
    def get_header_title_and_verify(self):
        # TC-LOGIN-003：登入後頁首顯示 Swag Labs，回傳讀到的文字
        header_title = self.header_operator.get_app_logo_text()
        assert header_title == self.HEADER_TITLE, \
            f'頁首網站名稱應為 {self.HEADER_TITLE}，實際為 {header_title}'
        return header_title

    # ===== 只給 Service 內部用 =====
    def _verify_login_page_opened(self):
        # 網址為登入頁，帳號、密碼欄位都顯示（之後 MENU 登出後的驗證也可以用）
        assert self.login_operator.is_username_input_visible(), 'Username 輸入框沒有顯示'
        assert self.login_operator.is_password_input_visible(), 'Password 輸入框沒有顯示'
        current_url = self.login_operator.get_current_url()
        assert current_url == self.base_url, f'網址應為 {self.base_url}，實際為 {current_url}'

    def _verify_inventory_page_opened(self):
        # 先讀標題（會等標題出現，代表頁面已載入），再檢查網址
        title = self.inventory_operator.get_title_text()
        expected_url = f'{self.base_url}{self.INVENTORY_PATH}'
        current_url = self.inventory_operator.get_current_url()
        assert current_url == expected_url, f'網址應為 {expected_url}，實際為 {current_url}'
        assert title == self.INVENTORY_TITLE, f'頁面標題應為 {self.INVENTORY_TITLE}，實際為 {title}'
        return title
