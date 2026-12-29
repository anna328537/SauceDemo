from page_object.core_page.core_element import CoreLocator
from page_object.core_page.core_page import CorePage
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


# 完成頁 /checkout-complete.html
# 目前只放 E2E（TC-E2E-001）需要的元素
# 定位於 2026-12-29 參考 Codegen 錄製結果，並用 Playwright 實際打開網站確認
class CheckoutCompleteLocator:
    # 頁面上的標題文字（Checkout: Complete!）
    # 其他頁面也用 data-test="title"，加上條件：完成頁內容（data-test="checkout-complete-container"）也在畫面上時才算
    title = CoreLocator(name='title',
                        xpath='//*[@data-test="title"][//*[@data-test="checkout-complete-container"]]')
    # 勾勾圖示：網站的 data-test 名稱是 pony-express（圖片本身是勾勾）
    checkmark_image = CoreLocator(name='checkmark_image', xpath='//*[@data-test="pony-express"]')
    # Thank you for your order!
    complete_header = CoreLocator(name='complete_header', xpath='//*[@data-test="complete-header"]')
    back_home_button = CoreLocator(name='back_home_button', xpath='//*[@data-test="back-to-products"]')


class CheckoutCompleteOperator(CorePage[PlaywrightDriver]):
    # ===== 動作 =====
    def click_back_home(self):
        self._driver.find_element(CheckoutCompleteLocator.back_home_button).click()

    # ===== 讀取 =====
    def get_current_url(self):
        return self._driver.page.url

    def get_title_text(self):
        # find_element 會先等標題出現，可以順便確認頁面已載入
        return self._driver.find_element(CheckoutCompleteLocator.title).get_text_content()

    def get_complete_header_text(self):
        return self._driver.find_element(CheckoutCompleteLocator.complete_header).get_text_content()

    def is_checkmark_image_visible(self):
        return self._driver.find_element(CheckoutCompleteLocator.checkmark_image).is_visible()
