from page_object.core_page.core_element import CoreLocator
from page_object.core_page.core_page import CorePage
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


# 結帳資料頁 /checkout-step-one.html
# 目前只放 E2E 需要的元素
# 定位於 2026-12-29 參考 Codegen 錄製結果，並用 Playwright 實際打開網站確認
class CheckoutInfoLocator:
    # 頁面上的標題文字（Checkout: Your Information）
    # 其他頁面也用 data-test="title"，加上條件：結帳資料表單（data-test="checkout-info-container"）也在畫面上時才算
    title = CoreLocator(name='title',
                        xpath='//*[@data-test="title"][//*[@data-test="checkout-info-container"]]')
    input_first_name = CoreLocator(name='first_name', xpath='//*[@data-test="firstName"]')
    input_last_name = CoreLocator(name='last_name', xpath='//*[@data-test="lastName"]')
    input_postal_code = CoreLocator(name='postal_code', xpath='//*[@data-test="postalCode"]')
    continue_button = CoreLocator(name='continue_button', xpath='//*[@data-test="continue"]')
    cancel_button = CoreLocator(name='cancel_button', xpath='//*[@data-test="cancel"]')


class CheckoutInfoOperator(CorePage[PlaywrightDriver]):
    # ===== 動作 =====
    def input_first_name(self, first_name):
        self._driver.find_element(CheckoutInfoLocator.input_first_name).fill(first_name)

    def input_last_name(self, last_name):
        self._driver.find_element(CheckoutInfoLocator.input_last_name).fill(last_name)

    def input_postal_code(self, postal_code):
        self._driver.find_element(CheckoutInfoLocator.input_postal_code).fill(postal_code)

    def click_continue(self):
        self._driver.find_element(CheckoutInfoLocator.continue_button).click()

    def click_cancel(self):
        self._driver.find_element(CheckoutInfoLocator.cancel_button).click()

    # ===== 讀取 =====
    def get_current_url(self):
        return self._driver.page.url

    def get_title_text(self):
        # find_element 會先等標題出現，可以順便確認頁面已載入
        return self._driver.find_element(CheckoutInfoLocator.title).get_text_content()

    def is_first_name_input_visible(self):
        return self._driver.find_element(CheckoutInfoLocator.input_first_name).is_visible()

    def is_last_name_input_visible(self):
        return self._driver.find_element(CheckoutInfoLocator.input_last_name).is_visible()

    def is_postal_code_input_visible(self):
        return self._driver.find_element(CheckoutInfoLocator.input_postal_code).is_visible()
