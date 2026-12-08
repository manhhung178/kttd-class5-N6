# Week 11 — Team W3: Page Object Model

Website thực hành: https://the-internet.herokuapp.com. Theo sheet **Phân công & Output**, dòng 8, 17, 26, 35, 44 và 51 của `Phan_cong_GitHub_T6-T11_v3.xlsx`.

## Phạm vi
- Đăng nhập `/login`, `/secure`: hợp lệ, đăng xuất, sai mật khẩu (2 test).
- T6 `/add_remove_elements/`, `/challenging_dom`: thêm/xóa, locator ổn định sau refresh, xử lý NoSuchElementException (2 test).
- T7 `/javascript_alerts`, `/context_menu`: alert, confirm OK/Cancel, prompt nhập/hủy, chuột phải (6 test).
- T8 `/infinite_scroll`, `/floating_menu`: kiểm tra dữ liệu tăng, menu vẫn trong viewport, URL và ảnh trang/phần tử (2 test).
- T9 `/entry_ad`, `/disappearing_elements`: đóng/mở lại modal; Gallery có thể xuất hiện hoặc không (2 test).
- T10 `/drag_and_drop`: đổi chỗ A/B rồi khôi phục, có fallback sự kiện HTML5 (1 test).

Tổng cộng **15 trường hợp kiểm thử dự kiến**, 11 màn hình/đường dẫn (bao gồm /secure). Các trang ví dụ của website độc lập, không yêu cầu đăng nhập trước khi vào T6–T10; vì vậy từng test mở trang trực tiếp và dùng phiên trình duyệt mới.

## Chạy trên Windows (PowerShell, Python 3.10+ và Chrome đã cài)
Giải nén ZIP, mở Terminal tại thư mục `Week11_W3`.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest --collect-only -q
.\.venv\Scripts\python.exe run_three.py
```

Muốn nhìn Chrome khi chạy: `.\.venv\Scripts\python.exe run_three.py --headed`.
Selenium Manager tự lấy driver tương thích nếu có Internet. Nếu cần dùng driver đã tải, đặt `$env:CHROMEDRIVER = 'C:\path\chromedriver.exe'` trước khi chạy. Nếu Chrome ở vị trí khác, đặt `CHROME_BINARY`. Có thể thay website bằng `--base-url http://localhost:9292` nếu chạy bản The Internet cục bộ.

Trên macOS/Linux: `python3 -m venv .venv`, `.venv/bin/python -m pip install -r requirements.txt`, `.venv/bin/python run_three.py`.

## Báo cáo và nghiệm thu
`run_three.py` chạy ba phiên pytest liên tiếp, mỗi phiên dùng thư mục riêng trong `reports/<timestamp>/run_1`, `run_2`, `run_3`. Mỗi phiên xuất `report.html`, `results.xml`, ảnh T8/T10 và ảnh lỗi nếu có. `summary.csv` ghi kết quả thực tế; script chỉ trả mã 0 khi cả ba lần có đủ 15 test, không fail/error/skip. Không truyền tùy chọn lọc test cho lần nghiệm thu.

Mở `report.html` bằng trình duyệt; điền số liệu thực tế vào DOCX. Nếu có lỗi, đọc traceback, kiểm tra selector trong DevTools và sửa tập trung ở `locators.py`; chạy lại đủ ba phiên. Gallery thay đổi ngẫu nhiên nên test chấp nhận cả hai trạng thái hợp lệ; không ép trang phải có cả hai trạng thái trong một số lần refresh cố định.

## GitHub (thực hiện tại repository của team)
Sao chép mã nguồn vào nhánh `week-11` trong repo hiện có, không ghi đè code tuần trước. Dùng `git switch week-11` nếu nhánh đã tồn tại, nếu chưa có dùng `git switch -c week-11`. Sau khi kiểm thử và rà soát nội dung, `git add .`, `git commit -m "Week 11 W3 - Page Object Model"`, `git push -u origin week-11`. Không đưa mật khẩu thật, môi trường ảo hoặc dữ liệu riêng lên GitHub.

## Tình trạng bàn giao
Đã kiểm tra cú pháp Python bằng compileall. Chưa kiểm thử trình duyệt vì môi trường tạo file không có Selenium/pytest-html/chromedriver và không phân giải được tên miền website; chưa có báo cáo HTML hoặc ảnh chạy thật. Selector và kết quả mong đợi cần xác minh khi chạy. Đây là mã triển khai mới dựa trên phân công, không phải bản refactor trực tiếp repo tuần 6–10 (chưa được cung cấp). Không có kết quả PASS giả. 

Tham khảo: https://selenium-python.readthedocs.io/page-objects.html ; https://github.com/saucelabs/the-internet ; https://the-internet.herokuapp.com/ .
