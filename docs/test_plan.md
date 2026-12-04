# SauceDemo 測試計畫

| 項目 | 內容 |
|---|---|
| 依據 | `docs/PRD.md` v1.2 |
| 測試案例 | `docs/test_cases.xlsx` |
| 更新日期 | 2026-12-04 |

> 測試範圍、優先級與自動化標準以本文件為準；產生測試案例前要先讀本文件。

---

## 1. 測試目的

- 練習「PRD → 測試計畫 → 用 agent 產生 Excel 測試案例」的流程。
- 練習「Codegen 錄製後交給 agent 拆進分層」（testcase → Service → Operator → Locator）。
- LOGIN、MENU 已經完成，內容不再變動。
- E2E（登入 → 加入購物車 → 購物車 → 結帳 → 完成）是最重要的自動化目標。

**收斂原則：Excel 寫完整，自動化只做 E2E 需要的。**

---

## 2. 測試範圍

### 2.1 本次範圍

- 使用 `standard_user` 帳號的正向流程（PRD 2.1），範圍內的邊界情況可以加。
- 模組：LOGIN、INV、CART、CHKINFO、CHKOVR、CHKDONE、MENU、NFR，以及 E2E 主線流程。

### 2.2 不在本次範圍

- PRD 2.2 列出的所有項目（錯誤帳密、異常帳號、結帳欄位驗證、權限檢查、外部網站內容、視覺／多語系／行動裝置／效能）。
- **ITEM 商品詳細頁整個模組（REQ-ITEM-01～05）**：延後到下一期。

---

## 3. 自動化策略

| 類別 | 優先級 | 測試案例 | 自動化 |
|---|---|---|---|
| E2E 主線用到的需求 | P0／P1 | 寫進 Excel | 由 TC-E2E-001 自動化涵蓋，不另寫模組測試；Excel 自動化欄填「E2E」，備註填「由 TC-E2E-001 涵蓋」 |
| 次要功能 | P2 | 寫進 Excel | 不自動化，標手動測試 |
| 已知缺陷 | 依所屬需求 | 寫進 Excel，備註填 BUG 編號 | xfail（`@pytest.mark.xfail`） |
| LOGIN、MENU | 維持現有 Excel | 已完成，不再變動 | 維持現有 Excel |
| 延後 | — | 不寫 | 不自動化 |

- TC-E2E-001 為資料驅動，一組商品跑一次：(1) Sauce Labs Onesie；(2) Sauce Labs Backpack、Sauce Labs Bike Light、Test.allTheThings() T-Shirt (Red)（Item total $55.97、Tax $4.48、Total $60.45）；(3) 全部 6 項商品。

### 3.1 P0／P1 的判斷規則（E2E 主線）

- **P0**：這條需求失敗時，流程中斷、無法完成購買。
- **P1**：其他 E2E 主線需求（流程走得完，但顯示或數值不正確）。

### 3.2 Excel 工作表

- 結帳分成三張工作表：CHKINFO、CHKOVR、CHKDONE；TC 編號對應為 `TC-CHKINFO-xxx`、`TC-CHKOVR-xxx`、`TC-CHKDONE-xxx`。

---

## 4. 需求分類表

### 4.1 E2E 主線（P0／P1，由 TC-E2E-001 自動化涵蓋）

| 模組 | 需求 |
|---|---|
| LOGIN | REQ-LOGIN-02 |
| INV | REQ-INV-01、REQ-INV-02、REQ-INV-07、REQ-INV-08、REQ-INV-10 |
| CART | REQ-CART-01、REQ-CART-04 |
| CHKINFO | REQ-CHKINFO-01、REQ-CHKINFO-02 |
| CHKOVR | REQ-CHKOVR-01、REQ-CHKOVR-02、REQ-CHKOVR-03、REQ-CHKOVR-04、REQ-CHKOVR-05、REQ-CHKOVR-06 |
| CHKDONE | REQ-CHKDONE-01、REQ-CHKDONE-02、REQ-CHKDONE-03 |
| NFR | REQ-NFR-02 |

### 4.2 次要功能（P2，手動）

| 模組 | 需求 |
|---|---|
| INV | REQ-INV-03～06（排序）、REQ-INV-09、REQ-INV-11 |
| CART | REQ-CART-02、REQ-CART-03 |
| CHKINFO | REQ-CHKINFO-03 |
| CHKOVR | REQ-CHKOVR-07 |
| NFR | REQ-NFR-01 |

### 4.3 LOGIN、MENU（已完成，不變動）

- REQ-LOGIN-01～03、REQ-MENU-01～05：維持現有 Excel 的分類（優先級、自動化欄位以 Excel 為準）。
- REQ-MENU-02 的自動化只做購物車頁（TC-MENU-003）；商品詳細頁屬 ITEM 模組（延後），與結帳 3 頁一起列 P2 手動（TC-MENU-010）。

### 4.4 延後（不在本次範圍）

- ITEM 商品詳細頁：REQ-ITEM-01～05。

---

## 5. 批次計畫

| 批次 | 內容 | 狀態 |
|---|---|---|
| 1 | LOGIN + MENU 測試案例；LOGIN 自動化 | 已完成 |
| 2 | INV + CART 測試案例 | 已完成 |
| 3 | CHKINFO + CHKOVR + CHKDONE 測試案例 | 已完成 |
| 4 | E2E + NFR 測試案例（TC-E2E-001 對應主線所有 REQ） | 已完成 |
| 5 | 覆蓋檢查：每條本次範圍內的 REQ 至少對應一筆 TC | 已完成 |
| 6 | Codegen 錄製 E2E 流程，交給 agent 拆進分層 | 未開始 |
| 7 | 寫測試、執行、回填 Excel | 未開始 |
