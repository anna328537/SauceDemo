import json
import shutil
import subprocess
from pathlib import Path

import allure
import pytest
from playwright.sync_api import sync_playwright

from page_object.playwright_driver.playwright_driver import PlaywrightDriver
from service.ui_service.cart_service import CartService
from service.ui_service.inventory_service import InventoryService
from service.ui_service.login_service import LoginService
from utilities.config_reader import ConfigReader


@pytest.fixture(scope='session')
def get_config():
    # 一般設定（網址等），可以 commit
    return ConfigReader('config/config.ini')


@pytest.fixture(scope='session')
def get_token():
    # 機密（UI 帳號密碼），放在 config/token.json，已加進 .gitignore，不可 commit
    # 格式：{"saucedemo_ui": {"username": "...", "password": "..."}}
    token_path = Path(__file__).resolve().parents[1] / 'config' / 'token.json'
    if not token_path.exists():
        raise FileNotFoundError(f'找不到機密檔：{token_path}，請依上方格式自行建立')
    with open(token_path, encoding='utf-8') as f:
        return json.load(f)


# ===== UI 共用 fixture：多個測試資料夾（login、menu…）都會用到，所以放最上層 =====
@pytest.fixture(scope='session')
def base_url(get_config):
    # 網址屬於環境設定，放在 config/config.ini 的 [saucedemo_ui]
    return get_config.get('saucedemo_ui', 'base_url')


@pytest.fixture(scope='session')
def get_browser():
    # 整次執行只開一個瀏覽器；每個測試在裡面開自己的 browser context（get_driver）
    # headless=False：本機執行時可以在螢幕上看到測試畫面（CI 要改 headless，見 TODO.md）
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        yield browser
        browser.close()


@pytest.fixture
def get_driver(request, get_browser, base_url):
    # function scope：每個測試都有獨立的 browser context（購物車等狀態不會互相影響），從登入頁開始
    driver = PlaywrightDriver(get_browser, base_url)
    # 掛在這個測試（request.node）身上，測試失敗時 pytest_runtest_makereport 才拿得到 driver 自動截圖
    request.node._driver_for_screenshot = driver
    try:
        yield driver
    finally:
        driver.close()


@pytest.fixture
def get_login_service(get_driver, base_url):
    return LoginService(get_driver, base_url)


@pytest.fixture
def get_inventory_service(get_driver):
    # menu、e2e 都會用到（2026-12-29 從 testcase/menu/conftest.py 移上來）
    return InventoryService(get_driver)


@pytest.fixture
def get_cart_service(get_driver, base_url):
    # menu、e2e 都會用到（2026-12-29 從 testcase/menu/conftest.py 移上來）
    return CartService(get_driver, base_url)


@pytest.fixture
def logged_in(get_login_service, get_token):
    # 前置作業：用 UI 以 standard_user 登入，停在商品列表頁
    # 給「登入不是主測」的測試用（例如 TC-LOGIN-003、MENU）；帳密由 get_token 從 config/token.json 讀取
    account = get_token['saucedemo_ui']
    get_login_service.login_and_verify(username=account['username'], password=account['password'])

# ===== UI 測試失敗時自動截圖，附到 allure 報告） =====
# pytest_runtest_makereport 是 pytest 的 hook：每個測試的 setup、call（測試本體）、teardown 跑完都會呼叫一次
# 測試檔不用改任何一行，只要是有用到 get_driver 的 UI 測試，失敗時就會自動截圖
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    # 原本只處理「測試本體」失敗；這裡多加 setup 失敗也截圖：前置條件失敗（例如 fixture 登入失敗）也截圖
    # 不看 teardown：teardown 時 get_driver 已經把分頁關掉了，截不到圖
    if report.when not in ("setup", "call"):
        return
    if not report.failed:
        return
    # 補完缺口 1：driver 由 get_driver fixture 掛在 item（這個測試）身上
    # 沒有用到 get_driver 的測試拿到 None，就不截圖
    driver = getattr(item, "_driver_for_screenshot", None)
    if driver:
        try:
            # 補完缺口 2：PlaywrightDriver.screenshot 一定要傳 path、回傳的不是圖片內容，
            # 所以改用 Playwright 原生的 page.screenshot()：不傳 path 時直接回傳圖片內容（bytes），不用存檔
            # （不改底層 PlaywrightDriver，只透過它提供的 page 屬性）
            screenshot = driver.page.screenshot()
            allure.attach(screenshot, name="screenshot_on_failure", attachment_type=allure.attachment_type.PNG)
        except Exception as e:
            # 截圖本身失敗（例如瀏覽器已經關了）不能影響測試結果，只印出原因
            print("Screenshot failed:", e)

def _find_allure_cmd():
    # 用 scoop 安裝的 allure：優先直接用真正的 allure.bat
    # 原因：shutil.which 找到的是 scoop 的捷徑檔 scoop/shims/allure.cmd，捷徑檔裡寫死了 allure.bat 的完整路徑；
    # 使用者資料夾名稱是中文時，Windows 的 cmd（cp950）讀捷徑檔會把中文路徑讀錯，出現「系統找不到指定的路徑」
    # 直接呼叫 allure.bat 時，路徑由 Python 傳進去，中文不會讀錯
    scoop_allure = Path.home() / "scoop" / "apps" / "allure" / "current" / "bin" / "allure.bat"
    if scoop_allure.exists():
        return str(scoop_allure)
    # 不是用 scoop 安裝的（例如 npm、手動安裝），就照一般方式從 PATH 找
    return shutil.which("allure")


# ===== 測試全部跑完後，自動產生 allure 報告 =====
# pytest 只會把結果寫進 allure-results（pytest.ini 的 --alluredir），不會自動產生報告
# 沒有重新 allure generate 的話，allure-report/index.html 會一直是舊的那份
# 所以在整次執行結束時（pytest_sessionfinish）自動執行：
#   allure generate allure-results -o allure-report --clean --single-file
# 產生後直接打開 allure-report/index.html 就是這次的結果
# trylast=True：排在其他 plugin（包含 allure 自己）之後才執行，確保結果都寫完了才產生報告
@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus):
    # 之後如果用 pytest-xdist 平行執行，每個 worker 也會呼叫這個 hook；只讓主程序產生一次報告
    if hasattr(session.config, "workerinput"):
        return
    # 有些執行方式不會寫 allure 結果（例如 --collect-only 只收集測試），這時不用產生報告
    results_dir = session.config.getoption("allure_report_dir", default=None)
    if not results_dir or session.config.getoption("collectonly"):
        return
    # 找不到 allure 指令（電腦沒裝 allure CLI）就只提示，不影響測試結果
    allure_cmd = _find_allure_cmd()
    if allure_cmd is None:
        print("\n[allure] 找不到 allure 指令，略過自動產生報告")
        return
    try:
        subprocess.run([allure_cmd, "generate", results_dir, "-o", "allure-report", "--clean", "--single-file"],
                       check=True, capture_output=True, timeout=180)
        print("\n[allure] 報告已產生：allure-report/index.html")
    except Exception as e:
        # 產生報告失敗也不能讓測試變成失敗，只印出原因
        print("\n[allure] 自動產生報告失敗：", e)
