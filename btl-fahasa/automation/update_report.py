"""Ghi kết quả chạy tự động (results.json) vào file Test Report Excel.

Cách dùng:
    python update_report.py TestReport_Fahasa_v0.2.xlsx
    -> tạo file TestReport_Fahasa_v0.2_auto.xlsx (không ghi đè file gốc)

Với mỗi mã TC có trong results.json, script tìm dòng có cùng mã ở cột A của các sheet phân hệ
và điền: G = Actual Result, I = Result (Pass/Fail/Untested), J = Test Date, K = ghi chú 'Auto'.
Các ca chạy tay không có trong results.json sẽ được giữ nguyên.
Các số liệu tổng hợp trong file là công thức nên tự cập nhật khi mở bằng Excel.
"""
import json
import os
import sys

import openpyxl

import config

MODULE_PREFIX = ("1.", "2.", "3.", "4.", "5.", "6.")


def main(path):
    with open(config.RESULTS_JSON, encoding="utf-8") as f:
        results = json.load(f)
    wb = openpyxl.load_workbook(path)
    done = set()
    for ws in wb.worksheets:
        if not ws.title.startswith(MODULE_PREFIX):
            continue
        for row in range(9, ws.max_row + 1):
            tid = ws.cell(row, 1).value
            if tid in results:
                r = results[tid]
                if r["result"] == "Untested":   # bị skip: không ghi đè kết quả chạy tay
                    continue
                ws.cell(row, 7).value = r["actual"]
                ws.cell(row, 9).value = r["result"]
                ws.cell(row, 10).value = r["date"]
                note = ws.cell(row, 11).value or ""
                if "Auto" not in note:
                    ws.cell(row, 11).value = (note + " | Auto" if note else "Auto (Selenium)")
                done.add(tid)
    out = os.path.splitext(path)[0] + "_auto.xlsx"
    wb.save(out)
    missing = sorted(set(results) - done)
    print(f"Đã cập nhật {len(done)} ca -> {out}")
    if missing:
        print("Không tìm thấy dòng cho:", ", ".join(missing))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Cách dùng: python update_report.py <file_test_report.xlsx>")
    main(sys.argv[1])
