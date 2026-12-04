import pytest

from service.ui_service.cart_service import CartService
from service.ui_service.inventory_service import InventoryService
from service.ui_service.menu_service import MenuService
from utilities.yaml_reader import YamlReader


# ===== Service fixture：目前只有 menu 用，所以放這裡（之後 INV、CART 也要用時再移到上層） =====
@pytest.fixture
def get_menu_service(get_driver, base_url):
    return MenuService(get_driver, base_url)


@pytest.fixture
def get_inventory_service(get_driver):
    return InventoryService(get_driver)


@pytest.fixture
def get_cart_service(get_driver, base_url):
    return CartService(get_driver, base_url)


# ===== 前置作業 =====
@pytest.fixture
def menu_opened(logged_in, get_menu_service):
    # 已登入、位於商品列表頁，側邊選單已開啟（TC-MENU-002）
    get_menu_service.open_menu_and_verify()


@pytest.fixture
def on_cart_page(logged_in, get_cart_service):
    # 已登入、位於購物車頁（TC-MENU-003）
    get_cart_service.open_cart_page_and_verify()


@pytest.fixture
def cart_with_items(logged_in, get_inventory_service, cart_items):
    # 已登入、位於商品列表頁，購物車已加入 cart_items（TC-MENU-006、007）
    # cart_items 由下方 PARAMS 從 yaml 帶入
    for item_name in cart_items:
        get_inventory_service.add_item_to_cart_and_verify(item_name)


# ===== 測試參數：讀 yaml → build_xxx_params() → 由 pytest_generate_tests 依測試名稱帶入 =====
ui_yaml_data = YamlReader('utilities/test_data/ui_test_case.yaml')


# Reset 清空購物車：要先加入的商品從 yaml 的 ui_menu_reset_cart_cases 讀取
def build_menu_reset_cart_params():
    return [pytest.param(c['cart_items'], id=f"{len(c['cart_items'])}項")
            for c in ui_yaml_data.get('ui_menu_reset_cart_cases')]


# Reset 後按鈕狀態：要先加入的商品從 yaml 的 ui_menu_reset_button_cases 讀取
def build_menu_reset_button_params():
    return [pytest.param(c['cart_items'], id=f"{len(c['cart_items'])}項")
            for c in ui_yaml_data.get('ui_menu_reset_button_cases')]


# 測試名稱 → (參數名稱, 參數)
PARAMS = {
    'test_reset_app_state_clears_cart': ('cart_items', build_menu_reset_cart_params()),
    'test_reset_app_state_restores_buttons': ('cart_items', build_menu_reset_button_params()),
}


def pytest_generate_tests(metafunc):
    name = metafunc.function.__name__
    if name in PARAMS:
        metafunc.parametrize(*PARAMS[name])
