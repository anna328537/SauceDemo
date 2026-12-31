import pytest

from service.ui_service.checkout_service import CheckoutService
from utilities.yaml_reader import YamlReader


# ===== Service fixture：目前只有 e2e 用，所以放這裡 =====
# get_login_service、get_inventory_service、get_cart_service 在 testcase/conftest.py
@pytest.fixture
def get_checkout_service(get_driver, base_url):
    return CheckoutService(get_driver, base_url)


# ===== 測試參數：讀 yaml → build_xxx_params() → 由 pytest_generate_tests 依測試名稱帶入 =====
ui_yaml_data = YamlReader('utilities/test_data/ui_test_case.yaml')


# 購買主線流程：每組商品、結帳資料與應顯示的金額，從 yaml 的 ui_e2e_purchase_cases 讀取
def build_e2e_purchase_params():
    return [pytest.param(c, id=c['case_name'])
            for c in ui_yaml_data.get('ui_e2e_purchase_cases')]


# 移除一件後再購買：從 yaml 的 ui_e2e_remove_cases 讀取
def build_e2e_remove_params():
    return [pytest.param(c, id=c['case_name'])
            for c in ui_yaml_data.get('ui_e2e_remove_cases')]


# 取消結帳，加買後再購買：從 yaml 的 ui_e2e_cancel_cases 讀取
def build_e2e_cancel_params():
    return [pytest.param(c, id=c['case_name'])
            for c in ui_yaml_data.get('ui_e2e_cancel_cases')]


# 測試名稱 → (參數名稱, 參數)
PARAMS = {
    'test_purchase_flow': ('purchase_case', build_e2e_purchase_params()),
    'test_purchase_after_remove': ('remove_case', build_e2e_remove_params()),
    'test_purchase_after_cancel': ('cancel_case', build_e2e_cancel_params()),
}


def pytest_generate_tests(metafunc):
    name = metafunc.function.__name__
    if name in PARAMS:
        metafunc.parametrize(*PARAMS[name])
