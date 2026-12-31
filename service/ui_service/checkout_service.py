import allure

from page_object.pages.cart.cart_operator_page import CartOperator
from page_object.pages.checkout_complete.checkout_complete_operator_page import CheckoutCompleteOperator
from page_object.pages.checkout_info.checkout_info_operator_page import CheckoutInfoOperator
from page_object.pages.checkout_overview.checkout_overview_operator_page import CheckoutOverviewOperator
from page_object.pages.header.header_operator_page import HeaderOperator
from page_object.pages.inventory.inventory_operator_page import InventoryOperator
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


# 結帳流程的 UI 操作：結帳資料頁 → 結帳確認頁 → 完成頁 → Back Home（對應 TC-E2E-001 步驟 6～9）
# 結帳 3 頁屬於同一個業務流程，所以合成一個 Service（2026-12-29 決定）
# 命名規則：動作_對象_..._and_verify；只給 Service 內部用的方法用底線開頭
class CheckoutService:
    # 網站固定顯示的文字（依 PRD 驗收條件）
    CART_TITLE = 'Your Cart'
    CART_PATH = 'cart.html'
    OVERVIEW_TITLE = 'Checkout: Overview'
    OVERVIEW_PATH = 'checkout-step-two.html'
    PAYMENT_INFO = 'SauceCard #31337'
    SHIPPING_INFO = 'Free Pony Express Delivery!'
    COMPLETE_TITLE = 'Checkout: Complete!'
    COMPLETE_PATH = 'checkout-complete.html'
    COMPLETE_HEADER = 'Thank you for your order!'
    INVENTORY_TITLE = 'Products'
    INVENTORY_PATH = 'inventory.html'
    ADD_TO_CART_TEXT = 'Add to cart'

    def __init__(self, driver: PlaywrightDriver, base_url):
        self.base_url = base_url
        self.cart_operator = CartOperator(driver)
        self.checkout_info_operator = CheckoutInfoOperator(driver)
        self.checkout_overview_operator = CheckoutOverviewOperator(driver)
        self.checkout_complete_operator = CheckoutCompleteOperator(driver)
        self.inventory_operator = InventoryOperator(driver)
        self.header_operator = HeaderOperator(driver)

    @allure.step('UI 填寫結帳資料 {first_name} {last_name} {postal_code} 並點擊 Continue')
    def fill_checkout_info_and_verify(self, first_name, last_name, postal_code):
        # TC-E2E-001 步驟 6（REQ-CHKINFO-02）：要在結帳資料頁呼叫
        # 進入結帳確認頁，回傳頁面標題文字
        self.checkout_info_operator.input_first_name(first_name)
        self.checkout_info_operator.input_last_name(last_name)
        self.checkout_info_operator.input_postal_code(postal_code)
        self.checkout_info_operator.click_continue()
        title = self.checkout_overview_operator.get_title_text()
        self._verify_url(self.OVERVIEW_PATH, self.checkout_overview_operator.get_current_url())
        assert title == self.OVERVIEW_TITLE, f'頁面標題應為 {self.OVERVIEW_TITLE}，實際為 {title}'
        return title

    @allure.step('UI 在結帳資料頁點擊 Cancel 回到購物車')
    def cancel_checkout_and_verify(self, expected_count):
        # TC-E2E-003（REQ-CHKINFO-03）：要在結帳資料頁呼叫
        # 回到購物車頁，徽章數字仍等於 expected_count；回傳頁面標題文字
        self.checkout_info_operator.click_cancel()
        title = self.cart_operator.get_title_text()
        self._verify_url(self.CART_PATH, self.cart_operator.get_current_url())
        assert title == self.CART_TITLE, f'頁面標題應為 {self.CART_TITLE}，實際為 {title}'
        count = int(self.header_operator.get_cart_badge_text())
        assert count == expected_count, f'購物車徽章應為 {expected_count}，實際為 {count}'
        return title

    @allure.step('UI 讀取結帳總覽並確認明細與金額')
    def get_order_summary_and_verify(self, expected_items, item_total, tax, total):
        # TC-E2E-001 步驟 7（REQ-CHKOVR-01～05、REQ-NFR-02）：要在結帳確認頁呼叫
        # expected_items：[{'name': 商品名稱, 'price': '$7.99'}, ...]
        # item_total、tax、total：畫面上的金額文字，例如 '$7.99'
        # 回傳 {'items': [...], 'item_total': ..., 'tax': ..., 'total': ...}
        self.checkout_overview_operator.get_title_text()  # 會等標題出現，代表頁面已載入
        names = self.checkout_overview_operator.get_item_names()
        prices = self.checkout_overview_operator.get_item_prices()
        quantities = self.checkout_overview_operator.get_item_quantities()
        items = [{'name': name, 'price': price} for name, price in zip(names, prices)]
        assert sorted(items, key=lambda item: item['name']) == sorted(expected_items, key=lambda item: item['name']), \
            f'結帳明細應為 {expected_items}，實際為 {items}'
        assert quantities == ['1'] * len(expected_items), f'每項商品 QTY 應為 1，實際為 {quantities}'

        payment_info = self.checkout_overview_operator.get_payment_info_text()
        assert payment_info == self.PAYMENT_INFO, f'Payment Information 應為 {self.PAYMENT_INFO}，實際為 {payment_info}'
        shipping_info = self.checkout_overview_operator.get_shipping_info_text()
        assert shipping_info == self.SHIPPING_INFO, \
            f'Shipping Information 應為 {self.SHIPPING_INFO}，實際為 {shipping_info}'

        count = int(self.header_operator.get_cart_badge_text())
        assert count == len(expected_items), f'購物車徽章應為 {len(expected_items)}，實際為 {count}'

        # 金額文字包含標籤，例如 Item total: $7.99
        subtotal_text = self.checkout_overview_operator.get_subtotal_text()
        assert subtotal_text == f'Item total: {item_total}', f'Item total 應為 {item_total}，實際為 {subtotal_text}'
        tax_text = self.checkout_overview_operator.get_tax_text()
        assert tax_text == f'Tax: {tax}', f'Tax 應為 {tax}，實際為 {tax_text}'
        total_text = self.checkout_overview_operator.get_total_text()
        assert total_text == f'Total: {total}', f'Total 應為 {total}，實際為 {total_text}'
        return {'items': items, 'item_total': item_total, 'tax': tax, 'total': total}

    @allure.step('UI 點擊 Finish 完成訂單')
    def finish_order_and_verify(self):
        # TC-E2E-001 步驟 8（REQ-CHKOVR-06、REQ-CHKDONE-01、02）：要在結帳確認頁呼叫
        # 進入完成頁，顯示勾勾圖示與感謝訊息，購物車徽章不顯示；回傳感謝訊息文字
        self.checkout_overview_operator.click_finish()
        title = self.checkout_complete_operator.get_title_text()
        self._verify_url(self.COMPLETE_PATH, self.checkout_complete_operator.get_current_url())
        assert title == self.COMPLETE_TITLE, f'頁面標題應為 {self.COMPLETE_TITLE}，實際為 {title}'
        assert self.checkout_complete_operator.is_checkmark_image_visible(), '勾勾圖示沒有顯示'
        header_text = self.checkout_complete_operator.get_complete_header_text()
        assert header_text == self.COMPLETE_HEADER, f'完成訊息應為 {self.COMPLETE_HEADER}，實際為 {header_text}'
        assert self.header_operator.is_cart_badge_hidden(), '完成訂單後購物車徽章仍顯示'
        return header_text

    @allure.step('UI 點擊 Back Home 回到商品列表')
    def back_home_and_verify(self):
        # TC-E2E-001 步驟 9（REQ-CHKDONE-03）：要在完成頁呼叫
        # 回到商品列表頁，所有商品按鈕都為 Add to cart；回傳頁面標題文字
        self.checkout_complete_operator.click_back_home()
        title = self.inventory_operator.get_title_text()
        self._verify_url(self.INVENTORY_PATH, self.inventory_operator.get_current_url())
        assert title == self.INVENTORY_TITLE, f'頁面標題應為 {self.INVENTORY_TITLE}，實際為 {title}'
        button_texts = self.inventory_operator.get_item_button_texts()
        assert button_texts and all(text == self.ADD_TO_CART_TEXT for text in button_texts), \
            f'商品按鈕應都為 {self.ADD_TO_CART_TEXT}，實際為 {button_texts}'
        return title

    # ===== 只給 Service 內部用 =====
    def _verify_url(self, path, current_url):
        expected_url = f'{self.base_url}{path}'
        assert current_url == expected_url, f'網址應為 {expected_url}，實際為 {current_url}'
