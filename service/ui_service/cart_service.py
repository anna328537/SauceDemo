import allure

from page_object.pages.cart.cart_operator_page import CartOperator
from page_object.pages.header.header_operator_page import HeaderOperator
from page_object.playwright_driver.playwright_driver import PlaywrightDriver


# 購物車頁的 UI 操作
# 目前只放 MENU 前置作業（位於購物車頁）需要的方法，其他等做 CART 模組時再加
class CartService:
    CART_TITLE = 'Your Cart'
    CART_PATH = 'cart.html'

    def __init__(self, driver: PlaywrightDriver, base_url):
        self.base_url = base_url
        self.cart_operator = CartOperator(driver)
        self.header_operator = HeaderOperator(driver)

    @allure.step('UI 點擊購物車圖示進入購物車頁')
    def open_cart_page_and_verify(self):
        # 回傳頁面標題文字
        self.header_operator.click_cart_link()
        title = self.cart_operator.get_title_text()
        expected_url = f'{self.base_url}{self.CART_PATH}'
        current_url = self.cart_operator.get_current_url()
        assert current_url == expected_url, f'網址應為 {expected_url}，實際為 {current_url}'
        assert title == self.CART_TITLE, f'頁面標題應為 {self.CART_TITLE}，實際為 {title}'
        return title
