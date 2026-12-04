from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from page_object.core_page.core_element import CoreLocator
from page_object.core_page.core_page import CorePage
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


# 登入頁 https://www.saucedemo.com/
# 定位皆使用網站提供的 data-test 屬性（2026-12-04 用 Playwright 實際打開網站確認）
class LoginLocator:
    input_username = CoreLocator(name='username', xpath='//*[@data-test="username"]')
    input_password = CoreLocator(name='password', xpath='//*[@data-test="password"]')
    login_button = CoreLocator(name='login_button', xpath='//*[@data-test="login-button"]')


class LoginOperator(CorePage[PlaywrightDriver]):
    # ===== 動作 =====
    def open_login_page(self, url):
        self._driver.goto(url)

    def input_username(self, username):
        self._driver.find_element(LoginLocator.input_username).fill(username)

    def input_password(self, password):
        self._driver.find_element(LoginLocator.input_password).fill(password)

    def click_login_button(self):
        self._driver.find_element(LoginLocator.login_button).click()

    # ===== 讀取 =====
    def get_current_url(self):
        return self._driver.page.url

    def get_login_button_text(self):
        # Login 按鈕是 <input type="submit" value="Login">，文字在 value 屬性裡，讀 text_content 會是空字串
        return self._driver.find_element(LoginLocator.login_button).get_attribute('value')

    def get_password_input_type(self):
        # type="password" 代表輸入內容以遮罩顯示
        return self._driver.find_element(LoginLocator.input_password).get_attribute('type')

    # ===== 驗證用：回傳 True / False =====
    # find_element 會先等元素出現，等不到（逾時）就回傳 False
    def is_username_input_visible(self):
        return self._is_visible(LoginLocator.input_username)

    def is_password_input_visible(self):
        return self._is_visible(LoginLocator.input_password)

    def is_login_button_visible(self):
        return self._is_visible(LoginLocator.login_button)

    def _is_visible(self, locator):
        try:
            return self._driver.find_element(locator).is_visible()
        except PlaywrightTimeoutError:
            return False
