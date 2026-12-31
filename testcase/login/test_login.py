import allure

# 每個測試使用獨立的 browser context（get_driver），可以單獨執行


@allure.feature('SauceDemo UI Test')
@allure.story('登入')
class TestLogin:
    @allure.title('TC-LOGIN-001 standard_user 登入成功並進入商品列表頁')
    @allure.description('輸入 standard_user 與正確密碼、點擊 Login 後，網址為 /inventory.html，頁面標題為 Products')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_login_success(self, get_login_service, get_token):
        # 登入就是這個測試的主測，所以寫在測試本體，不用 logged_in fixture
        account = get_token['saucedemo_ui']
        get_login_service.login_and_verify(username=account['username'], password=account['password'])
