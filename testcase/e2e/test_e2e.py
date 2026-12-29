import allure

# 測試參數（yaml）由同資料夾 conftest.py 的 PARAMS 依測試名稱帶入
# E2E 是刻意依序執行的多步驟流程：從登入開始一路操作到完成訂單，所以登入寫在測試本體，不放進 fixture
# 每組資料使用獨立的 browser context（get_driver），購物車一開始為空


@allure.feature('SauceDemo UI Test')
@allure.story('E2E')
class TestE2E:
    @allure.title('TC-E2E-001 標準使用者完成購買主線流程')
    @allure.description('登入 → 確認商品列表 → 加入商品 → 購物車 → 填寫結帳資料 → 確認明細與金額 → Finish → '
                        'Back Home → 購物車為 0 項；一組商品跑一次')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_purchase_flow(self, purchase_case, get_token, get_login_service, get_inventory_service,
                           get_cart_service, get_checkout_service):
        account = get_token['saucedemo_ui']
        cart_items = purchase_case['cart_items']
        checkout_info = purchase_case['checkout_info']

        # 1～2. 登入，確認商品列表
        get_login_service.login_and_verify(username=account['username'], password=account['password'])
        get_inventory_service.get_inventory_items_and_verify()

        # 3. 依序加入商品，每加入一項確認徽章數字
        for added_count, item in enumerate(cart_items, start=1):
            get_inventory_service.add_item_to_cart_and_verify(item['name'])
            get_inventory_service.get_cart_count_and_verify(expected_count=added_count)

        # 4～5. 購物車 → 結帳資料頁
        get_cart_service.open_cart_page_and_verify()
        get_cart_service.get_cart_items_and_verify(expected_items=cart_items)
        get_cart_service.go_to_checkout_and_verify(expected_count=len(cart_items))

        # 6～9. 填寫結帳資料 → 確認明細與金額 → 完成訂單 → 回到商品列表
        get_checkout_service.fill_checkout_info_and_verify(**checkout_info)
        get_checkout_service.get_order_summary_and_verify(expected_items=cart_items,
                                                          item_total=purchase_case['item_total'],
                                                          tax=purchase_case['tax'],
                                                          total=purchase_case['total'])
        get_checkout_service.finish_order_and_verify()
        get_checkout_service.back_home_and_verify()

        # 10. 再進購物車，確認為 0 項
        get_cart_service.open_cart_page_and_verify()
        get_cart_service.get_cart_items_and_verify(expected_items=[])
