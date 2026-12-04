from page_object.core_page.core_element import CoreLocator
from page_object.core_page.core_page import CorePage
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


# 頁首與側邊選單（所有登入後頁面共用）
# 目前只放登入驗證需要的元素，側邊選單等做 MENU 模組時再加
class HeaderLocator:
    # 頁首的網站名稱（Swag Labs）
    # 沒有 data-test 屬性，改用穩定的 class；限定在 data-test="primary-header" 裡，
    # 避免抓到登入頁同樣顯示 Swag Labs 的 login_logo
    app_logo = CoreLocator(name='app_logo', xpath='//*[@data-test="primary-header"]//*[@class="app_logo"]')


class HeaderOperator(CorePage[PlaywrightDriver]):
    def get_app_logo_text(self):
        return self._driver.find_element(HeaderLocator.app_logo).get_text_content()
