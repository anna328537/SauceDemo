import pytest

from utilities.yaml_reader import YamlReader

# ===== 測試參數：讀 yaml → build_xxx_params() → 由 pytest_generate_tests 依測試名稱帶入 =====
ui_yaml_data = YamlReader('utilities/test_data/ui_test_case.yaml')


# 密碼欄遮罩：輸入的文字從 yaml 的 ui_login_password_mask_cases 讀取
def build_login_password_mask_params():
    return [pytest.param(c['mask_text']) for c in ui_yaml_data.get('ui_login_password_mask_cases')]


# 測試名稱 → (參數名稱, 參數)
PARAMS = {
    'test_login_page_elements': ('mask_text', build_login_password_mask_params()),
}


def pytest_generate_tests(metafunc):
    name = metafunc.function.__name__
    if name in PARAMS:
        metafunc.parametrize(*PARAMS[name])
