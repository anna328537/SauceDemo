import allure

# 測試參數（yaml）由同資料夾 conftest.py 的 PARAMS 依測試名稱帶入
# 每個測試使用獨立的 browser context（get_driver），可以單獨執行


@allure.feature('SauceDemo UI Test')
@allure.story('登入')
class TestLogin:
    @allure.title('TC-LOGIN-001 登入頁顯示帳號、密碼欄位與 Login 按鈕')
    @allure.description('登入頁顯示 Username、Password 輸入框與 Login 按鈕；密碼欄輸入內容以遮罩顯示（type="password"）')
    @allure.severity(allure.severity_level.NORMAL)
    def test_login_page_elements(self, get_login_service, mask_text):
        get_login_service.open_login_page_and_verify()
        get_login_service.input_password_and_verify(text=mask_text)

    @allure.title('TC-LOGIN-002 standard_user 登入成功並進入商品列表頁')
    @allure.description('輸入 standard_user 與正確密碼、點擊 Login 後，網址為 /inventory.html，頁面標題為 Products')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_login_success(self, get_login_service, get_token):
        # 登入就是這個測試的主測，所以寫在測試本體，不用 logged_in fixture
        account = get_token['saucedemo_ui']
        get_login_service.login_and_verify(username=account['username'], password=account['password'])

    @allure.title('TC-LOGIN-003 登入後頁首顯示網站名稱 Swag Labs')
    @allure.description('以 standard_user 登入後，頁首顯示 Swag Labs')
    @allure.severity(allure.severity_level.NORMAL)
    def test_header_title(self, logged_in, get_login_service):
        # 前置作業：logged_in fixture 用 UI 登入
        get_login_service.get_header_title_and_verify()
