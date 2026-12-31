# CLAUDE.md

SauceDemo（https://www.saucedemo.com/）自動化測試作品集：pytest + Playwright（UI）+ allure 報告，建立在老師設計的分層框架上。

## 工作原則（最重要）

- 一律用**繁體中文**回覆。
- **只做被要求的事**。框架規範沒有、我也沒要求的設計、結構或功能，先提出來說明，等我同意再改。說明時要分清楚「框架規範」和「Claude 自己的建議」。
- **不可修改底層框架**，要改必須先問我：
  - `page_object/core_page/`、`page_object/playwright_driver/`
  - `common/logger.py`
- 刪除我的程式碼前要先問我。
- 我說「先不要跑測試」時，不要執行測試。
- 只有我要求時才 commit / push。

## 網站特性

- SauceDemo 是純前端的練習網站，**沒有可呼叫的 API**，所有操作（包含前置作業）都用 UI。
- 測試帳號列在登入頁上（例如 `standard_user`、`locked_out_user`、`problem_user`、`performance_glitch_user`、`error_user`、`visual_user`），密碼共用。實際帳號以登入頁顯示的為準。
- 元素大多帶有 `data-test` 屬性（不是 `data-testid`）。
- 購物車等狀態存在瀏覽器裡，換一個新的 browser context 就會重置。

## 機密資料

- SauceDemo 的測試帳密是公開的，但仍**不寫死在程式碼裡**：帳號、密碼放在 `config/token.json`（已加進 `.gitignore`，不可 commit），由 `testcase/conftest.py` 的 `get_token` fixture 讀取。
  - 格式：`{"saucedemo_ui": {"username": "...", "password": "..."}}`
- 登入狀態（storage_state，放在 `.auth/`）不可 commit，新增時要加進 `.gitignore`。
- 一般設定（網址、路徑等）放 `config/config.ini`，可以 commit。
- 之後如果出現真正的機密（例如其他服務的 token），不可放進 config.ini 或 yaml，另外放機密檔並加進 `.gitignore`。
- commit 前要確認沒有夾帶 token 或密碼以外的機密資料。

## 文件與追溯

- PRD 放 `docs/PRD.md`，每條需求有編號，格式 `REQ-功能-序號`，例如 `REQ-LOGIN-01`。
- 測試範圍、優先級與自動化標準以 `docs/test_plan.md` 為準；產生測試案例前要先讀它。
- 測試案例只放 `docs/test_cases.xlsx`，不另外維護 Markdown 版本。
  - 工作表：說明、模組清單、功能測試（所有測試案例都在這張）。
  - 功能測試欄位：模組、TC 編號、標題、對應需求、測試類型（正向／負向／邊界）、優先級（P0／P1）、為什麼要測、步驟、預期結果、自動化（是／否）、對應測試函式、執行狀態（未執行／Pass／Fail／待確認／無法測試）、失敗分類、備註／BUG 編號。
  - TC 編號格式 `TC-功能-序號`，例如 `TC-LOGIN-001`。
- 新增或修改測試案例時，在既有的 Excel 上更新，不要整份重新產生，以免蓋掉已經人工審核過的內容。
- 自動化欄位只填「是／否」：是＝有對應的自動化測試（多筆案例可以共用同一個 E2E 測試函式）；否＝手動測試。
  - 受已知缺陷影響的自動化案例仍填「是」，測試標 xfail，失敗分類填「產品缺陷」，備註填 BUG 編號。
  - 哪些需求要測、哪些不測，以 `docs/test_plan.md` 第 4 節為準。
- 自動化測試的 `@allure.title` 開頭放對應的 TC 編號，例如 `'TC-LOGIN-001 標準帳號登入成功'`。
- 寫完測試後回填 Excel 的「對應測試函式」（只填函式名稱，例如 `test_login_success`）。
- 自動化的執行結果由 `utilities/excel_result_writer.py` 另存到 `results/`（不 commit），不回填 `docs/test_cases.xlsx`；手動測試的結果直接填在 `docs/test_cases.xlsx`。

## 分層架構

- 每一層只呼叫「下一層」，不跨層呼叫。
- 新增功能時，每一層各自加上該層負責的部分，不把工作塞到別的層。

### UI：testcase → Service → Operator → Locator → Driver（底層）

| 層 | 負責 | 不負責 |
|---|---|---|
| Locator | 記住元素在哪（`CoreLocator`）；會隨名稱變動的元素（例如依商品名稱找「加入購物車」按鈕）用 `@staticmethod` 帶參數回傳 | 不點擊、不輸入 |
| Operator | 對「單一元素」做「一個動作」：點擊、輸入、選擇、等待、讀文字；給驗證用的 `is_xxx` 回傳 True / False | 不串流程、**不寫 assert** |
| Service | 把多個 Operator 動作串成一個業務動作、用 assert 驗證 | 不寫 xpath |
| testcase | 只呼叫 Service | 不直接呼叫 Operator |

- Locator 和 Operator 依頁面分檔，一頁一個 py 檔，不混在同一個檔案：
  - 登入頁 `login`、商品列表頁 `inventory`、商品詳細頁 `inventory_item`、購物車 `cart`、結帳資料頁 `checkout_info`、結帳確認頁 `checkout_overview`、完成頁 `checkout_complete`、頁首與側邊選單 `header`
- Locator 優先用 `data-test`。沒有 `data-test` 時用 id 或穩定的 CSS；只能用相對位置定位的，容易壞，先註解起來。

### 共用工具（utilities/）
- `config_reader.py`：讀 config.ini（`get_config` fixture 使用）
- `yaml_reader.py`：讀測試資料 yaml（conftest 的 `build_xxx_params()` 使用）
- `allure_helper.py`：`attach_screenshot`，測試裡需要留存畫面時使用
- 需要讀設定、讀 yaml、截圖時用這幾個，不另外重寫一份。

## Service 規則

框架規範：「以業務動詞命名」、「返回業務關心的值，而不是整個 response」。實際寫法：

1. **方法名稱 = `動作_對象_..._and_verify`**（業務動詞開頭、`_and_verify` 結尾）
   - ✅ `login_and_verify`、`add_item_to_cart_and_verify`、`remove_item_from_cart_and_verify`、`sort_items_and_verify`、`checkout_and_verify`
   - ❌ `click_login_button`（這是 Operator 的動作）、`add_item`（只有動作，沒有驗證）
2. **讀取 / 查詢類用 `get_xxx_and_verify`**
   - ✅ `get_cart_count_and_verify`、`get_item_price_and_verify`
   - ❌ `verify_cart_count`、`check_xxx`
3. **動作和驗證寫在同一個方法裡**，做完動作一定會檢查結果，不拆成 `login()` + `verify_login()` 讓測試自己組合。
4. **只給 Service 內部用的方法用底線開頭**，例如 `_verify_inventory_page_opened`；testcase 不呼叫底線開頭的方法。
5. **回傳業務值**，例如購物車數量、商品價格、訂單總金額；後面還需要多個欄位時回傳 model 或 dict。
6. **整段流程**可以用流程名稱命名，例如 `full_purchase_flow`。
7. 每個對外方法都加 `@allure.step`（見 allure 規則）。

## allure 規則

- **testcase**：每個測試都要有 `@allure.feature`、`@allure.story`、`@allure.title`、`@allure.description`、`@allure.severity`。測試裡**不寫** `allure.step`。
  - feature 統一用 `SauceDemo UI Test`。
  - story 用功能區分，例如 `登入`、`商品列表`、`購物車`、`結帳`、`E2E`。
  - severity 對應測試案例優先級：P0 → `CRITICAL`、P1 → `NORMAL`。
- **Service**：步驟寫在方法上，用 `@allure.step('…')` 裝飾器；名稱帶入參數，例如 `'UI 將商品 {item_name} 加入購物車'`；名稱前加 `UI`。
- 需要留存畫面時，在測試裡用 `attach_screenshot` 截圖。
- 測試結束時的截圖（成功、失敗都截）、產生報告已經由 `testcase/conftest.py` 的 hook 自動處理，測試裡不另外寫。
- 失敗時的 Playwright Trace 由 `testcase/conftest.py` 自動存到 `traces/`；內容包含輸入的密碼，不可 commit，也不附加到 allure 報告。
- `pytest.ini` **不加** `--clean-alluredir`，要保留歷次結果。

## 測試寫法

- **主測和前置作業都用 UI。**
  - 主測 = 這個測項真正要驗證的操作。
  - 前置作業 = 主測之前要先準備好的狀態，例如「已登入」、「購物車已有商品」，寫在 fixture 裡，透過 Service 用 UI 完成。
  - 例如「購物車移除商品」：登入、加入商品是前置作業（fixture）；移除商品是主測（測試本體）。
  - 例如「登入」：要測的就是登入，所以登入寫在測試本體，不放進 fixture。
- 另外保留少量從頭到尾一路操作的 E2E 流程（登入 → 加入購物車 → 購物車 → 填寫結帳資料 → 確認訂單 → 完成），確認真實使用者的完整操作串得起來。
- 每個測試不依賴其他測試，可以單獨執行（E2E 這種刻意依序執行的多步驟流程除外）。
- 每個測試使用獨立的 browser context，狀態不會互相影響，不需要另外清理資料。
- 會因為網站已知缺陷而失敗的測試（例如 `problem_user`、`error_user` 的異常行為），用 `@pytest.mark.xfail(reason='…')` 標示並寫明原因，不要為了讓測試通過而修改預期結果。

## fixture 放置位置

- **前置作業（set up）寫在 conftest.py 的 fixture 裡**，不寫在測試本體，也不寫進 Service。測試本體只寫主測。
- fixture 透過 Service 完成前置作業，不直接呼叫 Operator。
- **誰用就放在誰旁邊**：只有某類測試用的 fixture，放在最靠近它的資料夾的 conftest.py。
- 多個資料夾都要用的（例如已登入的頁面）才放最上層 `testcase/conftest.py`。

## 測試資料

- 測試資料放在 yaml，不寫死在測試裡；yaml 裡一筆資料 = 跑一次測試。
- 測試參數由該測試資料夾的 conftest.py 帶入，測試檔不寫 `@pytest.mark.parametrize`：
  1. conftest 讀 yaml，用 `build_xxx_params()` 函式整理成 `pytest.param` 清單
  2. 在 `PARAMS` 對照表登記「測試名稱 → (參數名稱, `build_xxx_params()`)」
  3. 由 conftest 的 `pytest_generate_tests` 依測試名稱帶入
  - 新增要帶參數的測試時，記得到 `PARAMS` 登記，否則測試會因為找不到參數而報錯。
  - 函式命名：`build_` + 測試主題 + `_params`，主題要看得出是哪份資料，跟 yaml 的 key 對應。
  - ✅ `build_login_params()`（對應 `ui_login_cases`）、`build_checkout_params()`（對應 `ui_checkout_cases`）
  - ❌ `build_params()`（看不出是哪份資料）、`login_params()`（沒有動詞，像變數）、`get_xxx_params()`（跟 Service 的 `get_xxx` 混淆）
- 讀 yaml、把資料整理成測試參數的程式碼，放在該測試資料夾的 conftest.py（例如 `cart/` 的放 `cart/conftest.py`），不寫在測試檔裡。
- 網址等環境設定放在 `config/config.ini`，並包成 fixture 提供（fixture 裡用 `get_config` 讀取）；不寫死在程式碼裡，也不在 conftest 最上方寫成常數。
  - ✅ `def base_url(get_config): return get_config.get('saucedemo_ui', 'base_url')`
  - ❌ `BASE_URL = "https://..."`
- 所有測試資料放 `ui_test_case.yaml`、key 以 `ui_` 開頭。不另外開新的 yaml 檔。
- 每個 key 上方用註解寫「給哪個測試用、一筆代表什麼」。

## 執行

- 改完程式後，只跑受影響的測試確認，不要每次都跑全部。


## 工作紀錄
- 每日紀錄在 worklog/YYYY-MM-DD.md，保留 21 天，較舊的移到 worklog/archive/
- 開工用 /start-day，收工用 /end-day
