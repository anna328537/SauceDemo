# Swag Labs（SauceDemo）產品需求文件（PRD）

## 1. 文件資訊

| 項目 | 內容 |
|---|---|
| 產品名稱 | Swag Labs 線上購物平台（Web 版） |
| 測試目標網站 | https://www.saucedemo.com/ |
| 適用角色 | 一般使用者（測試帳號 `standard_user`，密碼見登入頁） |
| 文件版本 | v1.3 |
| 更新日期 | 2026-12-29 |

### 需求編號規則

- 格式：`REQ-功能-序號`，例如 `REQ-LOGIN-01`
- 功能代碼：

| 代碼 | 功能 | 頁面路徑 |
|---|---|---|
| LOGIN | 登入 | `/` |
| INV | 商品列表 | `/inventory.html` |
| ITEM | 商品詳細頁 | `/inventory-item.html` |
| CART | 購物車 | `/cart.html` |
| CHKINFO | 結帳資訊填寫 | `/checkout-step-one.html` |
| CHKOVR | 結帳總覽 | `/checkout-step-two.html` |
| CHKDONE | 結帳完成 | `/checkout-complete.html` |
| MENU | 側邊選單 | 所有登入後頁面 |

---

## 2. 範圍

### 2.1 本次範圍

- 使用 `standard_user` 帳號的**正向流程**：登入、瀏覽與排序商品、加入與移除購物車、結帳、側邊選單操作（登出、重置狀態）。
- 兩種錯誤處理：密碼錯誤（REQ-LOGIN-04）、First Name 空白（REQ-CHKINFO-04）。

### 2.2 不在本次範圍（列為下一期）

- 帳號錯誤、登入欄位空白時的錯誤訊息
- 異常帳號：`locked_out_user`、`problem_user`、`performance_glitch_user`、`error_user`、`visual_user`
- 結帳資訊其他欄位空白、欄位格式錯誤的驗證
- 未登入直接開啟登入後頁面的權限檢查
- 外部連結內容（例如 About 連到的 Sauce Labs 官網）
- 視覺版面、多語系、行動裝置版面、效能
- ITEM 商品詳細頁整個模組（REQ-ITEM-01～05）

---

## 3. 正向核心流程（Happy Flow）

```text
[登入頁 /]
   │ 輸入帳號密碼，點擊 Login
   ▼
[商品列表頁 /inventory.html]
   │ 排序商品、點擊 Add to cart
   │ 點擊右上角購物車圖示
   ▼
[購物車頁 /cart.html]
   │ 確認商品，點擊 Checkout
   ▼
[結帳資訊頁 /checkout-step-one.html]
   │ 填寫 First Name、Last Name、Zip/Postal Code，點擊 Continue
   ▼
[結帳總覽頁 /checkout-step-two.html]
   │ 核對商品與金額，點擊 Finish
   ▼
[結帳完成頁 /checkout-complete.html]
   │ 點擊 Back Home
   ▼
[商品列表頁 /inventory.html]
```

---

## 4. 功能需求

### 4.1 登入（LOGIN）

| 編號 | 需求 | 驗收條件 |
|---|---|---|
| REQ-LOGIN-01 | 登入頁提供帳號、密碼輸入欄位與登入按鈕 | 頁面顯示 Username 輸入框、Password 輸入框（輸入內容以遮罩顯示）、Login 按鈕 |
| REQ-LOGIN-02 | 使用正確帳號密碼可以登入 | 輸入 `standard_user` 與正確密碼、點擊 Login 後，網址變為 `/inventory.html`，頁面標題顯示 `Products` |
| REQ-LOGIN-03 | 登入後頁首顯示網站名稱 | 頁首顯示 `Swag Labs` |
| REQ-LOGIN-04 | 密碼錯誤時不能登入 | 輸入 `standard_user` 與錯誤密碼、點擊 Login 後，停在登入頁 `/`，顯示 `Epic sadface: Username and password do not match any user in this service` |

### 4.2 商品列表（INV）

商品資料（預設共 6 項）：

| 商品名稱 | 價格 |
|---|---|
| Sauce Labs Backpack | $29.99 |
| Sauce Labs Bike Light | $9.99 |
| Sauce Labs Bolt T-Shirt | $15.99 |
| Sauce Labs Fleece Jacket | $49.99 |
| Sauce Labs Onesie | $7.99 |
| Test.allTheThings() T-Shirt (Red) | $15.99 |

| 編號 | 需求 | 驗收條件 |
|---|---|---|
| REQ-INV-01 | 顯示所有商品 | 列表顯示 6 項商品，每項包含圖片、名稱、描述、價格與 Add to cart 按鈕 |
| REQ-INV-02 | 商品名稱與價格正確 | 每項商品的名稱與價格與上方商品資料表一致 |
| REQ-INV-03 | 預設依名稱 A 到 Z 排序 | 排序選單預設為 `Name (A to Z)`，商品名稱依字母遞增排列 |
| REQ-INV-04 | 可依名稱 Z 到 A 排序 | 選擇 `Name (Z to A)` 後，商品名稱依字母遞減排列 |
| REQ-INV-05 | 可依價格由低到高排序 | 選擇 `Price (low to high)` 後，商品價格遞增排列（價格相同的商品順序不限） |
| REQ-INV-06 | 可依價格由高到低排序 | 選擇 `Price (high to low)` 後，商品價格遞減排列（價格相同的商品順序不限） |
| REQ-INV-07 | 可將商品加入購物車 | 點擊某商品的 Add to cart 後，該按鈕變為 Remove，右上角購物車徽章數量加 1 |
| REQ-INV-08 | 購物車徽章數量隨加入件數累加 | 依序加入多項商品後，徽章顯示的數字等於已加入的商品數量 |
| REQ-INV-09 | 可在列表頁移除已加入的商品 | 點擊 Remove 後，按鈕變回 Add to cart，徽章數量減 1；數量為 0 時徽章不顯示 |
| REQ-INV-10 | 可進入購物車 | 點擊右上角購物車圖示後，網址變為 `/cart.html` |
| REQ-INV-11 | 可進入商品詳細頁 | 點擊商品名稱或圖片後，進入該商品的詳細頁（網址為 `/inventory-item.html`） |

### 4.3 商品詳細頁（ITEM）

| 編號 | 需求 | 驗收條件 |
|---|---|---|
| REQ-ITEM-01 | 顯示商品詳細資訊 | 頁面顯示的商品名稱、描述、價格，與列表頁該商品一致 |
| REQ-ITEM-02 | 可在詳細頁加入購物車 | 點擊 Add to cart 後，按鈕變為 Remove，徽章數量加 1 |
| REQ-ITEM-03 | 可在詳細頁移除商品 | 點擊 Remove 後，按鈕變回 Add to cart，徽章數量減 1 |
| REQ-ITEM-04 | 可返回商品列表 | 點擊 Back to products 後，網址變為 `/inventory.html` |
| REQ-ITEM-05 | 詳細頁的購物車狀態與列表頁同步 | 在詳細頁加入商品後返回列表頁，該商品按鈕顯示 Remove |

### 4.4 購物車（CART）

| 編號 | 需求 | 驗收條件 |
|---|---|---|
| REQ-CART-01 | 顯示已加入的商品 | 頁面標題為 `Your Cart`；列出的商品名稱、價格與已加入的商品一致，每項數量（QTY）為 1 |
| REQ-CART-02 | 可在購物車移除商品 | 點擊某商品的 Remove 後，該商品從列表消失，徽章數量減 1 |
| REQ-CART-03 | 可返回繼續購物 | 點擊 Continue Shopping 後，網址變為 `/inventory.html`，購物車內容保留 |
| REQ-CART-04 | 可進入結帳 | 點擊 Checkout 後，網址變為 `/checkout-step-one.html` |

### 4.5 結帳資訊填寫（CHKINFO）

| 編號 | 需求 | 驗收條件 |
|---|---|---|
| REQ-CHKINFO-01 | 提供收件人資料欄位 | 頁面標題為 `Checkout: Your Information`；顯示 First Name、Last Name、Zip/Postal Code 輸入框 |
| REQ-CHKINFO-02 | 填寫完整資料可繼續 | 三個欄位都填寫有效內容、點擊 Continue 後，網址變為 `/checkout-step-two.html` |
| REQ-CHKINFO-03 | 可取消結帳 | 點擊 Cancel 後，回到 `/cart.html`，購物車內容保留 |
| REQ-CHKINFO-04 | First Name 空白時不能繼續 | First Name 留空、其他欄位已填寫、點擊 Continue 後，停在 `/checkout-step-one.html`，顯示 `Error: First Name is required` |

### 4.6 結帳總覽（CHKOVR）

| 編號 | 需求 | 驗收條件 |
|---|---|---|
| REQ-CHKOVR-01 | 顯示購買明細 | 頁面標題為 `Checkout: Overview`；列出的商品名稱、數量、價格與購物車一致 |
| REQ-CHKOVR-02 | 顯示付款與配送資訊 | Payment Information 顯示 `SauceCard #31337`；Shipping Information 顯示 `Free Pony Express Delivery!` |
| REQ-CHKOVR-03 | 商品小計正確 | Item total 等於所有已購商品價格加總 |
| REQ-CHKOVR-04 | 稅金正確 | Tax 等於 Item total × 8%，四捨五入到小數點後兩位。例如 Item total $55.97 → 55.97 × 8% = 4.4776 → Tax $4.48 |
| REQ-CHKOVR-05 | 總金額正確 | Total 等於 Item total + Tax |
| REQ-CHKOVR-06 | 可完成訂單 | 點擊 Finish 後，網址變為 `/checkout-complete.html` |
| REQ-CHKOVR-07 | 可取消結帳 | 點擊 Cancel 後，回到商品列表頁 `/inventory.html` |

### 4.7 結帳完成（CHKDONE）

| 編號 | 需求 | 驗收條件 |
|---|---|---|
| REQ-CHKDONE-01 | 顯示訂單完成訊息 | 頁面標題為 `Checkout: Complete!`；顯示勾勾圖示與 `Thank you for your order!` |
| REQ-CHKDONE-02 | 完成訂單後清空購物車 | 右上角購物車徽章不顯示 |
| REQ-CHKDONE-03 | 可返回商品列表 | 點擊 Back Home 後，網址變為 `/inventory.html`，所有商品按鈕顯示 Add to cart |

### 4.8 側邊選單（MENU）

| 編號 | 需求 | 驗收條件 |
|---|---|---|
| REQ-MENU-01 | 可開啟與關閉側邊選單 | 點擊左上角選單按鈕後顯示選單，包含 All Items、About、Logout、Reset App State；點擊關閉按鈕後選單收起 |
| REQ-MENU-02 | 可回到商品列表 | 在任一登入後頁面點擊 All Items，網址變為 `/inventory.html` |
| REQ-MENU-03 | 可登出 | 點擊 Logout 後，回到登入頁 `/`，顯示帳號、密碼欄位 |
| REQ-MENU-04 | 可重置網站狀態 | 購物車有商品時點擊 Reset App State，購物車徽章不顯示、購物車清空，列表頁所有商品按鈕立即變回 Add to cart（**目前有已知缺陷**，見第 6 節） |
| REQ-MENU-05 | 提供 About 連結 | 點擊 About 會連到 Sauce Labs 官網 `https://saucelabs.com/`（只驗證連結網址，不驗證外部網站內容） |

---

## 5. 非功能需求

| 編號 | 需求 | 說明 |
|---|---|---|
| REQ-NFR-01 | 主要互動元素具備穩定的定位屬性 | 輸入框、按鈕、商品名稱、價格等元素具備 `data-test` 屬性，例如 `data-test="username"`、`data-test="add-to-cart-sauce-labs-backpack"` |
| REQ-NFR-02 | 購物車狀態在同一次登入中跨頁保留 | 加入購物車後切換頁面（列表、詳細頁、購物車、結帳），徽章數量與購物車內容維持一致 |

---

## 6. 手動驗證紀錄與已知缺陷

### 6.1 手動驗證紀錄（2026-12-03）

| 對應需求 | 驗證方式 | 結果 |
|---|---|---|
| REQ-CHKOVR-03 ~ 05 | 購買 Backpack（$29.99）、Bike Light（$9.99）、Test.allTheThings() T-Shirt（$15.99）後進入總覽頁 | Item total $55.97、Tax $4.48、Total $60.45，與計算結果一致；4.4776 顯示為 4.48，排除無條件捨去 |
| REQ-CHKOVR-07 | 在總覽頁點擊 Cancel | 回到商品列表頁 |
| REQ-MENU-04 | 購物車有商品時點擊 Reset App State | 徽章消失，但列表頁按鈕仍顯示 Remove，重新整理頁面後才變回 Add to cart |

### 6.1.1 手動驗證紀錄（2026-12-29）

| 對應需求 | 驗證方式 | 結果 |
|---|---|---|
| REQ-LOGIN-04 | 輸入 standard_user 與錯誤密碼 `123`，點擊 Login | 停在登入頁，顯示 `Epic sadface: Username and password do not match any user in this service` |
| REQ-CHKINFO-04 | First Name 留空，Last Name 填 user、Zip 填 12345，點擊 Continue | 停在結帳資訊頁，顯示 `Error: First Name is required` |

### 6.2 已知缺陷

| 編號 | 對應需求 | 缺陷描述 | 重現步驟 | 預期結果 | 實際結果 |
|---|---|---|---|---|---|
| BUG-01 | REQ-MENU-04 | Reset App State 後，列表頁商品按鈕狀態沒有立即更新 | 1. 以 standard_user 登入<br>2. 在列表頁將任一商品加入購物車<br>3. 開啟側邊選單，點擊 Reset App State | 徽章消失，商品按鈕立即變回 Add to cart | 徽章消失，但商品按鈕仍顯示 Remove，需重新整理頁面才更新 |

- 頁面標題、按鈕文字與徽章行為仍以網站實際顯示為準。
