# SauceDemo 自動化測試

針對練習網站 [SauceDemo](https://www.saucedemo.com/) 的 UI 自動化測試作品集，使用 pytest + Playwright + allure。

只測會影響「能不能順利買到、金額對不對」的功能，另含登出與已知缺陷。測試範圍與取捨原因見 [測試計畫](docs/test_plan.md)。

## 文件

| 文件 | 內容 |
|---|---|
| [docs/PRD.md](docs/PRD.md) | 產品需求 |
| [docs/test_plan.md](docs/test_plan.md) | 要測什麼、不測什麼，以及原因 |
| [docs/test_cases.xlsx](docs/test_cases.xlsx) | 18 筆測試案例（自動化 15、手動 3） |

## 分層架構

testcase → Service → Operator → Locator → Driver，每一層只呼叫下一層。

## 安裝

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
```

自行建立 `config/token.json`（不會 commit），帳號密碼見 SauceDemo 登入頁：

```json
{"saucedemo_ui": {"username": "...", "password": "..."}}
```

要自動產生 allure 報告，另外需要安裝 allure 指令；沒有安裝也可以執行測試。

## 執行

```
python -m pytest
```

BUG-01 是網站的已知缺陷，對應的測試顯示 `xfailed` 是正常的。

## 執行後會產生什麼

以下都只存在本機，不會 commit。

| 位置 | 內容 | 什麼時候產生 |
|---|---|---|
| `allure-report/index.html` | 測試報告，含步驟、截圖與 log | 每次 |
| `results/` | 填好執行結果的 Excel，不會修改原本的測試案例 | 每次 |
| `Log/` | 操作紀錄 | 每次 |
| `traces/` | Playwright Trace | **只有失敗時** |

## 測試失敗時：用 Trace 回放過程

Trace 會記錄每一步的畫面、console 訊息和網路請求。測試失敗時會自動存到 `traces/`，檔名是測試函式名稱加上時間。用以下指令打開：

```
playwright show-trace traces\檔名.zip
```

- 測試成功時不會保留 Trace，所以 `traces/` 沒有檔案是正常的。已知缺陷（xfail）也不會保留。
- **Trace 會錄到輸入的帳號密碼。** 不要 commit；傳給別人或上傳到任何網站前，先確認裡面沒有機密資料。
