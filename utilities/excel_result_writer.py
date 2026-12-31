from datetime import datetime
from pathlib import Path

from openpyxl import load_workbook

SHEET_NAME = '功能測試'
E2E_MODULE = 'E2E'


# 決定一個測試函式的結果；同一個函式跑多組資料時，只要有一組失敗就算失敗
# outcomes：passed、failed、xfailed（已知缺陷，仍算 Fail）、error（前置作業失敗，測試沒有真正執行）
def get_function_status(outcomes):
    if 'failed' in outcomes or 'xfailed' in outcomes:
        return 'Fail'
    if 'error' in outcomes:
        return '無法測試'
    if 'passed' in outcomes:
        return 'Pass'
    return None


# 讀取測試案例 Excel → 填入自動化結果 → 另存新檔，不修改原本的檔案
# function_outcomes：{測試函式名稱: {結果, ...}}
# 回傳新檔案的路徑；這次執行的測試都不在 Excel 內時回傳 None
def write_result_file(source_path, output_dir, function_outcomes):
    workbook = load_workbook(source_path)
    sheet = workbook[SHEET_NAME]
    # 依標題名稱找欄位，之後調整欄位順序也不用改程式
    columns = {cell.value: cell.column for cell in sheet[1]}

    function_rows = {}
    for row in range(2, sheet.max_row + 1):
        name = sheet.cell(row, columns['對應測試函式']).value
        if sheet.cell(row, columns['自動化']).value == '是' and name in function_outcomes:
            function_rows.setdefault(name, []).append(row)
    if not function_rows:
        return None

    for name, rows in function_rows.items():
        status = get_function_status(function_outcomes[name])
        if status is None:
            continue
        for row in rows:
            row_status = status
            # 多筆案例共用一個 E2E 且失敗時，不知道是哪一段出錯：只有 E2E 案例填 Fail，其他填待確認
            if status == 'Fail' and len(rows) > 1 and sheet.cell(row, columns['模組']).value != E2E_MODULE:
                row_status = '待確認'
            sheet.cell(row, columns['執行狀態']).value = row_status

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    source_path = Path(source_path)
    output_path = output_dir / f'{source_path.stem}_{datetime.now():%Y%m%d_%H%M%S}_結果.xlsx'
    workbook.save(output_path)
    return output_path
