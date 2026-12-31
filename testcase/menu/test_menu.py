import allure
import pytest

# 測試參數（yaml）由同資料夾 conftest.py 的 PARAMS 依測試名稱帶入
# 每個測試使用獨立的 browser context（get_driver），可以單獨執行


@allure.feature('SauceDemo UI Test')
@allure.story('側邊選單')
class TestMenu:
    @allure.title('TC-MENU-001 登出後回到登入頁')
    @allure.description('從選單點擊 Logout，網址為登入頁，Username、Password 輸入框顯示')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_logout(self, logged_in, get_menu_service):
        get_menu_service.logout_and_verify()

    @allure.title('TC-MENU-002 Reset App State 後徽章消失、購物車清空')
    @allure.description('購物車有商品時點擊 Reset App State，購物車徽章不顯示，購物車頁商品為 0 項')
    @allure.severity(allure.severity_level.NORMAL)
    def test_reset_app_state_clears_cart(self, cart_with_items, cart_items, get_inventory_service, get_menu_service):
        # 前置作業：cart_with_items fixture 登入並加入 cart_items
        get_inventory_service.get_cart_count_and_verify(expected_count=len(cart_items))
        get_menu_service.reset_app_state_and_verify_cart_cleared()

    @allure.title('TC-MENU-003 Reset App State 後列表頁商品按鈕立即變回 Add to cart')
    @allure.description('購物車有商品時點擊 Reset App State，不重新整理頁面，列表頁商品按鈕都為 Add to cart')
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.xfail(reason='BUG-01：Reset App State 後按鈕仍顯示 Remove，需重新整理頁面才更新')
    def test_reset_app_state_restores_buttons(self, cart_with_items, cart_items, get_menu_service):
        # 前置作業：cart_with_items fixture 登入並加入 cart_items（加入時已確認按鈕為 Remove）
        get_menu_service.reset_app_state_and_verify_buttons_restored(item_names=cart_items)
