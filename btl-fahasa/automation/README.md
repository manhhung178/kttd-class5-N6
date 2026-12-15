# Kiểm thử tự động website Fahasa (Selenium + pytest)

Bộ script đi kèm file `TestReport_Fahasa_v0.2.xlsx`. Mỗi test gắn mã ca kiểm thử (`@pytest.mark.tc("FHS_SCH_01")`),
chạy xong ghi kết quả vào `results.json`, rồi `update_report.py` điền ngược vào file Excel.

## 1. Cài đặt (Windows)

```bat
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Máy cần có Chrome (hoặc Edge/Firefox). Selenium 4 tự tải driver, không cần tải chromedriver bằng tay.

## 2. Đặt tài khoản test (cho các ca cần đăng nhập)

Dùng tài khoản Fahasa riêng để test. Tài khoản này cần có sẵn 1 địa chỉ mặc định trong Sổ địa chỉ.

```bat
set FHS_USER=09xxxxxxxx
set FHS_PASSWORD=MatKhauTest
```

Nếu không đặt, các ca cần đăng nhập sẽ tự SKIP (ghi "Untested").

## 3. Chạy

```bat
pytest                                   :: chạy toàn bộ
pytest tests\test_m02_timkiem.py         :: chạy 1 phân hệ
pytest -k "SCH or sap_xep"               :: lọc theo tên
set FHS_BROWSER=edge && pytest tests\test_m06_phichucnang.py -k tuong_thich   :: FHS_CMP_01 trên Edge
```

Tùy chọn khác (biến môi trường):

| Biến | Ý nghĩa |
|---|---|
| `FHS_HEADLESS=1` | Chạy ẩn trình duyệt (web có chống bot nên mặc định chạy có giao diện) |
| `FHS_PAUSE_FOR_CAPTCHA=1` | Gặp captcha/Cloudflare thì dừng để bạn tự xử lý, bấm Enter chạy tiếp |
| `FHS_ALLOW_CREATE_ORDER=1` | Cho phép các ca bấm "Xác nhận thanh toán" (**tạo đơn thật**, chờ thanh toán) |

## 4. Ghi kết quả vào Excel

```bat
python update_report.py TestReport_Fahasa_v0.2.xlsx
```

Tạo ra `TestReport_Fahasa_v0.2_auto.xlsx`. Mở bằng Excel thì các bảng thống kê (công thức) tự cập nhật.
Ca Fail có ảnh chụp màn hình trong thư mục `screenshots/`, dùng làm bằng chứng trong Defect Log.

## 5. Ca nào tự động, ca nào chạy tay

| Phân hệ | Tự động | Chạy tay (lý do) |
|---|---|---|
| M01 Tài khoản | LOG_01, 03–07, LGO_01, SEC_02 | REG_xx, FGP_01 (cần OTP qua SMS), LOG_02, LOG_08, PRF_xx |
| M02 Tìm kiếm | CAT_01, 04, 05, SCH_01–03, 05, 06, SRT_01, DET_01 | SCH_04 (đánh giá cảm quan độ trễ), FLT_xx, DET_02, REV_01 |
| M03 Giỏ hàng | CRT_01, 03–07, PRO_02 | PRO_01, 03–06 (cần mã giảm giá đang chạy), CRT_08, 09 |
| M04 Đặt hàng | ORD_09 | Còn lại (tạo / hủy đơn thật) |
| M05 Thanh toán | PAY_10, 11, 16; PAY_02–04, 06–08, 12 (khi bật `FHS_ALLOW_CREATE_ORDER`) | PAY_01, 05, 09, 13, 14, 15, 17 (cần thanh toán thật hoặc chờ hết hạn QR) |
| M06 Phi chức năng | GUI_02, 03, PERF_01, SEC_01, 03, CMP_01 | GUI_01, 04 (nhìn bằng mắt), PERF_02 (PageSpeed), PERF_03 (JMeter) |

## 6. Phạm vi an toàn (ghi vào báo cáo)

- Các ca thanh toán **chỉ kiểm tra tới bước chuyển sang cổng** (đúng cổng, đúng số tiền, HTTPS) rồi dừng. Không nhập thẻ, không trả tiền.
- Khi bật `FHS_ALLOW_CREATE_ORDER=1`, chạy xong phải vào "Đơn hàng của tôi" **hủy toàn bộ đơn test**.
- Không sửa request, không giả callback cổng thanh toán, không chạy tải lớn: đây là hệ thống thật của Fahasa.
- Script kiểm tra link chạy tuần tự, tối đa 60 link, có timeout, nên không gây tải cho máy chủ.

## 7. Khi test báo "Không tìm thấy phần tử ..."

Fahasa có thể đổi giao diện. Mở trang, nhấn F12, chuột phải phần tử → Copy → Copy selector,
rồi thêm selector đó vào **đầu** danh sách tương ứng trong `locators.py`. URL các trang nằm trong `config.py`.
Lần chạy đầu nên chạy từng file để sửa locator dần.
