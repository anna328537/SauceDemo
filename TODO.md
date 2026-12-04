# 長期待辦

## Codegen 練習
- [ ] 用 1～2 個流程練習 Codegen（例如結帳 E2E），其他流程交給 agent
  - 指令：playwright codegen --target python-pytest --test-id-attribute=data-test https://www.saucedemo.com/
  - 錄好的檔案放 recordings/，檔名不要用 test_ 開頭
- [ ] 比較同一個流程：Codegen 錄的定位器 vs agent 找的定位器有什麼差別，寫進 README
- [ ] 練習完後，把「Codegen 適用時機」寫進 skill，當作選用工具（不是必要步驟）

## CI（GitHub Actions）
- [ ] 把密碼存進 GitHub Secrets，在 workflow 裡產生 config/token.json（不要在 log 印出內容）
- [ ] 確認 CI 用 headless 模式執行瀏覽器
