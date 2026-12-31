# SauceDemo 測試計畫

| 項目 | 內容 |
|---|---|
| 依據 | `docs/PRD.md` v1.3 |
| 測試案例 | `docs/test_cases.xlsx`（18 筆：自動化 15、手動 3） |
| 更新日期 | 2026-12-31 |

> 測試範圍、優先級與自動化標準以本文件為準；產生測試案例前要先讀本文件。

---

## 1. 測試目的

- 練習「PRD → 測試計畫 → 用 agent 產生 Excel 測試案例」的流程。
- 練習「Codegen 錄製後交給 agent 拆進分層」（testcase → Service → Operator → Locator）。
- E2E（登入 → 加入購物車 → 購物車 → 結帳 → 完成）是最重要的自動化目標。

**收斂原則：只測會影響「能不能順利買到、金額對不對」的功能，另含登出與已知缺陷。**

---

## 2. 測試範圍

### 2.1 本次範圍

- 使用 `standard_user` 帳號。
- 模組：登入、購物車、結帳、選單（登出、Reset App State）、E2E。
- 兩種錯誤處理：密碼錯誤（REQ-LOGIN-04）、First Name 空白（REQ-CHKINFO-04）。

### 2.2 不在本次範圍

- PRD 2.2 列出的所有項目。
- 不影響購買與金額的功能，清單與原因見 4.3。

---

## 3. 自動化策略

| 類別 | 自動化欄位 | 做法 |
|---|---|---|
| 購買流程 | 是 | 由 3 條 E2E 涵蓋；多筆案例可以共用同一個測試函式 |
| 登入、登出、Reset | 是 | 各自有獨立的測試 |
| 已知缺陷（BUG-01） | 是 | 測試標 `@pytest.mark.xfail`，備註填 BUG 編號 |
| 其他（TC-LOGIN-002、TC-CART-004、TC-CHK-002） | 否 | 手動測試 |

### 3.1 三條 E2E

| 編號 | 測試函式 | 流程 | 同時涵蓋 |
|---|---|---|---|
| TC-E2E-001 | `test_purchase_flow` | 一般購買；跑 1、3、6 件商品共 3 組 | TC-CART-001、TC-CART-002、TC-CHK-001、TC-CHK-004、TC-CHK-005 |
| TC-E2E-002 | `test_purchase_after_remove` | 移除一件後再購買 | TC-CART-003 |
| TC-E2E-003 | `test_purchase_after_cancel` | 取消結帳，加買後再購買 | TC-CART-005、TC-CHK-003 |

### 3.2 優先級

- **P0**：失敗時無法完成購買、金額錯誤，或帳號有安全風險（登出）。P0 都要自動化。
- **P1**：其他本次要測的案例，可以自動化或手動。

### 3.3 執行結果

- 自動化結果另存到 `results/`，不修改 `docs/test_cases.xlsx`；手動結果直接填在 `docs/test_cases.xlsx`。

---

## 4. 需求分類表

### 4.1 有對應的測試案例

| 模組 | 需求 |
|---|---|
| LOGIN | REQ-LOGIN-02、REQ-LOGIN-04 |
| INV | REQ-INV-07 |
| CART | REQ-CART-01～03 |
| CHKINFO | REQ-CHKINFO-02～04 |
| CHKOVR | REQ-CHKOVR-03～05 |
| CHKDONE | REQ-CHKDONE-01、REQ-CHKDONE-02 |
| MENU | REQ-MENU-03、REQ-MENU-04 |

### 4.2 沒有單獨列案例，由 TC-E2E-001 順便檢查

| 模組 | 需求 |
|---|---|
| INV | REQ-INV-01、REQ-INV-02、REQ-INV-08、REQ-INV-10 |
| CART | REQ-CART-04 |
| CHKINFO | REQ-CHKINFO-01 |
| CHKOVR | REQ-CHKOVR-01、REQ-CHKOVR-02、REQ-CHKOVR-06 |
| CHKDONE | REQ-CHKDONE-03 |
| NFR | REQ-NFR-02 |

### 4.3 本次不測（刻意取捨）

| 需求 | 內容 | 原因 |
|---|---|---|
| REQ-LOGIN-01 | 登入頁欄位與按鈕 | 欄位或按鈕壞了，登入測試就會失敗；密碼遮罩不檢查 |
| REQ-LOGIN-03 | 頁首網站名稱 | 只是顯示文字，不影響購買 |
| REQ-INV-03～06 | 商品排序 | 不影響能否購買與金額 |
| REQ-INV-09 | 在列表頁移除商品 | 移除功能由購物車頁的 TC-CART-003 檢查 |
| REQ-INV-11 | 進入商品詳細頁 | 商品詳細頁延後到下一期 |
| REQ-ITEM-01～05 | 商品詳細頁 | 延後到下一期 |
| REQ-CHKOVR-07 | 在總覽頁取消結帳 | 取消結帳由結帳資料頁的 TC-CHK-003 檢查 |
| REQ-MENU-01 | 開啟與關閉選單 | 登出、Reset 測試都會先開選單；關閉與選項是否齊全不檢查 |
| REQ-MENU-02 | All Items 回到商品列表 | 不影響購買 |
| REQ-MENU-05 | About 連結 | 不影響購買 |
| REQ-NFR-01 | 元素具備穩定的定位屬性 | 寫自動化時已確認並使用，不另外測 |

---

## 5. 批次計畫

| 批次 | 內容 | 狀態 |
|---|---|---|
| 1～5 | 產生 46 筆測試案例與覆蓋檢查；LOGIN、MENU 自動化 | 已完成 |
| 6 | Codegen 錄製 E2E 流程，交給 agent 拆進分層 | 已完成 |
| 7 | TC-E2E-001 寫測試並執行 | 已完成 |
| 8 | 測試案例精簡為 18 筆並重新編號；刪除範圍外的測試 | 已完成 |
| 9 | 新增 TC-E2E-002、TC-E2E-003 | 已完成 |
