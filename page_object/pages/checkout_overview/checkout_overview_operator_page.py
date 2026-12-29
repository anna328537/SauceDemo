from page_object.core_page.core_element import CoreLocator
from page_object.core_page.core_page import CorePage
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


# 結帳確認頁 /checkout-step-two.html
# 目前只放 E2E（TC-E2E-001）需要的元素
# 定位於 2026-12-29 參考 Codegen 錄製結果，並用 Playwright 實際打開網站確認
class CheckoutOverviewLocator:
    # 頁面上的標題文字（Checkout: Overview）
    # 其他頁面也用 data-test="title"，加上條件：結帳總覽（data-test="checkout-summary-container"）也在畫面上時才算
    title = CoreLocator(name='title',
                        xpath='//*[@data-test="title"][//*[@data-test="checkout-summary-container"]]')

    # ===== 商品明細（多筆）=====
    # 這頁的商品也用 data-test="inventory-item"（和購物車頁相同），所以限定在結帳總覽裡
    item_names = CoreLocator(
        name='item_names',
        xpath='//*[@data-test="checkout-summary-container"]//*[@data-test="inventory-item"]//*[@data-test="inventory-item-name"]')
    item_prices = CoreLocator(
        name='item_prices',
        xpath='//*[@data-test="checkout-summary-container"]//*[@data-test="inventory-item"]//*[@data-test="inventory-item-price"]')
    item_quantities = CoreLocator(
        name='item_quantities',
        xpath='//*[@data-test="checkout-summary-container"]//*[@data-test="inventory-item"]//*[@data-test="item-quantity"]')

    # ===== 付款、配送與金額 =====
    payment_info = CoreLocator(name='payment_info', xpath='//*[@data-test="payment-info-value"]')
    shipping_info = CoreLocator(name='shipping_info', xpath='//*[@data-test="shipping-info-value"]')
    # 金額文字包含標籤，例如 Item total: $7.99、Tax: $0.64、Total: $8.63
    subtotal_label = CoreLocator(name='subtotal_label', xpath='//*[@data-test="subtotal-label"]')
    tax_label = CoreLocator(name='tax_label', xpath='//*[@data-test="tax-label"]')
    total_label = CoreLocator(name='total_label', xpath='//*[@data-test="total-label"]')

    finish_button = CoreLocator(name='finish_button', xpath='//*[@data-test="finish"]')


class CheckoutOverviewOperator(CorePage[PlaywrightDriver]):
    # ===== 動作 =====
    def click_finish(self):
        self._driver.find_element(CheckoutOverviewLocator.finish_button).click()

    # ===== 讀取 =====
    def get_current_url(self):
        return self._driver.page.url

    def get_title_text(self):
        # find_element 會先等標題出現，可以順便確認頁面已載入
        return self._driver.find_element(CheckoutOverviewLocator.title).get_text_content()

    # 多筆元素：框架的 find_element 只回傳單一元素，所以透過 driver 提供的 page 讀出全部文字
    # 不等待：要先呼叫 get_title_text 確認頁面已載入
    def get_item_names(self):
        return self._get_all_texts(CheckoutOverviewLocator.item_names)

    def get_item_prices(self):
        return self._get_all_texts(CheckoutOverviewLocator.item_prices)

    def get_item_quantities(self):
        return self._get_all_texts(CheckoutOverviewLocator.item_quantities)

    def get_payment_info_text(self):
        return self._driver.find_element(CheckoutOverviewLocator.payment_info).get_text_content()

    def get_shipping_info_text(self):
        return self._driver.find_element(CheckoutOverviewLocator.shipping_info).get_text_content()

    def get_subtotal_text(self):
        return self._driver.find_element(CheckoutOverviewLocator.subtotal_label).get_text_content()

    def get_tax_text(self):
        return self._driver.find_element(CheckoutOverviewLocator.tax_label).get_text_content()

    def get_total_text(self):
        return self._driver.find_element(CheckoutOverviewLocator.total_label).get_text_content()

    def _get_all_texts(self, locator: CoreLocator):
        texts = self._driver.page.locator(f'xpath={locator.get_locator()}').all_text_contents()
        return [text.strip() for text in texts]
