import allure
import pytest

# 測試參數（yaml）由同資料夾 conftest.py 的 PARAMS 依測試名稱帶入
# 每個測試使用獨立的 browser context（get_driver），可以單獨執行


@allure.feature('SauceDemo UI Test')
@allure.story('側邊選單')
class TestMenu:
    @allure.title('TC-MENU-001 開啟側邊選單顯示 4 個選項')
    @allure.description('點擊選單按鈕後，側邊選單顯示，且包含 All Items、About、Logout、Reset App State')
    @allure.severity(allure.severity_level.NORMAL)
    def test_open_menu(self, logged_in, get_menu_service):
        get_menu_service.open_menu_and_verify()

    @allure.title('TC-MENU-002 關閉側邊選單')
    @allure.description('選單開啟時點擊關閉按鈕，4 個選項都不顯示（選單收起）')
    @allure.severity(allure.severity_level.NORMAL)
    def test_close_menu(self, menu_opened, get_menu_service):
        # 前置作業：menu_opened fixture 登入並開啟選單
        get_menu_service.close_menu_and_verify()

    @allure.title('TC-MENU-003 在購物車頁點擊 All Items 回到商品列表')
    @allure.description('位於購物車頁時，從選單點擊 All Items，網址為 /inventory.html，頁面標題為 Products')
    @allure.severity(allure.severity_level.NORMAL)
    def test_all_items_from_cart(self, on_cart_page, get_menu_service):
        # 前置作業：on_cart_page fixture 登入並進入購物車頁
        get_menu_service.go_to_all_items_and_verify()

    @allure.title('TC-MENU-005 登出後回到登入頁')
    @allure.description('從選單點擊 Logout，網址為登入頁，Username、Password 輸入框顯示')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_logout(self, logged_in, get_menu_service):
        get_menu_service.logout_and_verify()

    @allure.title('TC-MENU-006 Reset App State 後徽章消失、購物車清空')
    @allure.description('購物車有商品時點擊 Reset App State，購物車徽章不顯示，購物車頁商品為 0 項')
    @allure.severity(allure.severity_level.NORMAL)
    def test_reset_app_state_clears_cart(self, cart_with_items, cart_items, get_inventory_service, get_menu_service):
        # 前置作業：cart_with_items fixture 登入並加入 cart_items
        get_inventory_service.get_cart_count_and_verify(expected_count=len(cart_items))
        get_menu_service.reset_app_state_and_verify_cart_cleared()

    @allure.title('TC-MENU-007 Reset App State 後列表頁商品按鈕立即變回 Add to cart')
    @allure.description('購物車有商品時點擊 Reset App State，不重新整理頁面，列表頁商品按鈕都為 Add to cart')
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.xfail(reason='BUG-01：Reset App State 後按鈕仍顯示 Remove，需重新整理頁面才更新')
    def test_reset_app_state_restores_buttons(self, cart_with_items, cart_items, get_menu_service):
        # 前置作業：cart_with_items fixture 登入並加入 cart_items（加入時已確認按鈕為 Remove）
        get_menu_service.reset_app_state_and_verify_buttons_restored(item_names=cart_items)

    @allure.title('TC-MENU-009 About 連結指向 Sauce Labs 官網')
    @allure.description('選單 About 的連結網址（href）為 https://saucelabs.com/，不點擊進入外部網站')
    @allure.severity(allure.severity_level.NORMAL)
    def test_about_link(self, logged_in, get_menu_service):
        get_menu_service.get_about_link_and_verify()
