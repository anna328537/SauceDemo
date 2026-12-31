from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from page_object.core_page.core_element import CoreLocator
from page_object.core_page.core_page import CorePage
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


# 頁首與側邊選單（所有登入後頁面共用）
# 定位於 2026-12-04 用 Playwright 實際打開網站確認
class HeaderLocator:
    # ===== 購物車圖示與徽章 =====
    cart_link = CoreLocator(name='cart_link', xpath='//*[@data-test="shopping-cart-link"]')
    # 購物車沒有商品時，徽章不在畫面上（整個元素不存在）
    cart_badge = CoreLocator(name='cart_badge', xpath='//*[@data-test="shopping-cart-badge"]')

    # ===== 側邊選單：開啟按鈕 =====
    # data-test="open-menu" 在按鈕裡的 <img> 上，真正接收點擊的是外層 <button>，
    # 點 img 會被 button 擋住，所以改用 button 的 id
    open_menu_button = CoreLocator(name='open_menu_button', xpath='//*[@id="react-burger-menu-btn"]')
    # 選單外框：開啟時 aria-hidden="false"、收起時 aria-hidden="true"
    # 選單「從沒開過」時選項只是被移到畫面外，is_visible 仍會回傳 True，所以判斷「已開啟」要看 aria-hidden
    # 外框沒有 data-test，用 class
    menu_opened = CoreLocator(name='menu_opened',
                              xpath='//*[contains(@class,"bm-menu-wrap") and @aria-hidden="false"]')

    # ===== 側邊選單：選項 =====
    logout_link = CoreLocator(name='logout_link', xpath='//*[@data-test="logout-sidebar-link"]')
    reset_link = CoreLocator(name='reset_link', xpath='//*[@data-test="reset-sidebar-link"]')


class HeaderOperator(CorePage[PlaywrightDriver]):
    # ===== 購物車圖示與徽章 =====
    def click_cart_link(self):
        self._driver.find_element(HeaderLocator.cart_link).click()

    def get_cart_badge_text(self):
        # find_element 會先等徽章出現
        return self._driver.find_element(HeaderLocator.cart_badge).get_text_content()

    def is_cart_badge_hidden(self, timeout=None):
        # 等徽章消失（元素不存在也算消失）；等不到就回傳 False
        try:
            self._driver.find_element(HeaderLocator.cart_badge, wait_until_element=False).wait_hidden(timeout=timeout)
            return True
        except PlaywrightTimeoutError:
            return False

    # ===== 側邊選單：開啟 =====
    def click_open_menu(self):
        self._driver.find_element(HeaderLocator.open_menu_button).click()

    def is_menu_opened(self, timeout=None):
        # 等選單外框變成 aria-hidden="false"；等不到就回傳 False
        try:
            self._driver.find_element(HeaderLocator.menu_opened, timeout=timeout)
            return True
        except PlaywrightTimeoutError:
            return False

    # ===== 側邊選單：選項 =====
    def click_logout(self):
        self._driver.find_element(HeaderLocator.logout_link).click()

    def click_reset_app_state(self):
        self._driver.find_element(HeaderLocator.reset_link).click()
