[English](README.md) | **Tiếng Việt**

<h1 align="center">
  <img src="docs/images/keyboard.png" width="56" alt=""><br>
  Auto Keyboard
</h1>

<p align="center">Tự nhấn và nhả một phím theo chu kỳ bạn chọn. Tự tạm dừng khi bạn chuyển khỏi cửa sổ đích.</p>

<p align="center">
  <a href="https://github.com/chungcb4444-alt/AutoKeyboard/releases/download/v1.0.4/AutoKeyboard.exe"><img src="docs/images/exe-vi.svg" alt="Tải bản EXE" width="168"></a>
  &nbsp;
  <a href="https://github.com/chungcb4444-alt/AutoKeyboard/releases/download/v1.0.4/AutoKeyboard-v1.0.4-Windows-x64.zip"><img src="docs/images/zip-vi.svg" alt="Tải bản ZIP" width="168"></a>
</p>

<p align="center">
  <a href="https://github.com/chungcb4444-alt/AutoKeyboard/releases/tag/v1.0.4">v1.0.4</a> &nbsp;·&nbsp; Windows 10/11 x64 &nbsp;·&nbsp; Chạy trực tiếp &nbsp;·&nbsp; Không cần cài Python
</p>

![Auto Keyboard ở chế độ tối, đặt nhấn A năm lần, mỗi lần cách nhau một giây](docs/images/editor-vi.png)

## Tải và mở ứng dụng

Ứng dụng mở hồ sơ đã lưu gần nhất và chờ bạn bắt đầu. Nhấn <kbd>F6</kbd> để bật hoặc dừng. Giữ <kbd>F12</kbd> để dừng khẩn cấp.

1. Truy cập [GitHub Releases](https://github.com/chungcb4444-alt/AutoKeyboard/releases/tag/v1.0.4), mở **Assets**.
2. Tải **AutoKeyboard.exe** nếu chỉ cần ứng dụng. Gói **AutoKeyboard-v1.0.4-Windows-x64.zip** có thêm hai hướng dẫn và mã kiểm tra EXE. Giải nén trước khi chạy.
3. Đặt EXE trong thư mục có quyền ghi. Đối chiếu SHA-256 với ghi chú phát hành bằng lệnh PowerShell `Get-FileHash .\AutoKeyboard.exe -Algorithm SHA256`.
4. Mở **AutoKeyboard.exe** bằng tài khoản Windows thông thường. Khi chạy, ứng dụng không yêu cầu cài Python, quyền quản trị, tài khoản riêng hoặc Internet. Chỉ mở được một phiên. Nếu đã mở, hãy kiểm tra thanh tác vụ hoặc khay hệ thống.

## Thử lần đầu với tài liệu trống

1. Mở tài liệu trống trong Notepad. Đóng các tài liệu nhạy cảm và giữ máy ở trạng thái mở khóa.
2. Trong **Auto Keyboard**, bấm **Chọn phím** (Choose key) rồi nhấn **A** trên bàn phím thật. Hộp thoại tự đóng khi nhận phím hợp lệ. Bấm **Hủy** hoặc **X** để giữ phím cũ. Có thể chọn Esc.
3. Đặt **Nhấn** 50 ms, **Chu kỳ** 1 giây, **Số lần** 5 và **Đếm ngược** 3 giây.
4. Chọn **Cửa sổ đích có focus** (Target foreground), bấm **Làm mới** rồi chọn cửa sổ Notepad. Mỗi khi nạp lại hồ sơ, hãy chọn lại cửa sổ đích.
5. Bấm **Bắt đầu** hoặc nhấn **F6** rồi đưa Notepad lên trước. Kết quả dự kiến là năm lần nhấn, cách nhau một giây. Muốn dừng sớm, nhấn lại **F6** hoặc **giữ F12** đến khi tác vụ dừng.
6. Kiểm tra trạng thái và thời gian chạy. Bấm **Lưu** trước khi chuyển hồ sơ hoặc áp dụng cài đặt khác để giữ cấu hình tác vụ.

## Phím, thời gian và cửa sổ nhận

- Chọn một chữ cái, chữ số, phím chức năng, điều hướng hoặc phím số Numpad được hỗ trợ. Bật Num Lock để nhập số từ Numpad. Khả năng phân biệt trái/phải phụ thuộc Windows. Chưa hỗ trợ Enter riêng của Numpad, tổ hợp phím, chuột hoặc macro.
- **Gửi theo vị trí phím (Scan code)** dùng mã quét của Windows. Ký tự nhận được có thể khác khi đổi bố cục bàn phím. Tắt tùy chọn để dùng mã phím ảo. Cả hai cách đều tạo sự kiện bằng phần mềm.
- Chu kỳ tính từ lúc bắt đầu nhấn đến lần nhấn kế tiếp. Nhập giờ, phút, giây và mili giây, từ 10 ms đến 23:59:59.999. Thời gian nhấn tối thiểu 1 ms và phải ngắn hơn chu kỳ. Thời gian thực tế có thể chênh lệch.
- **Số lần** nhận số nguyên dương. **Vô hạn** tiếp tục cho đến khi dừng. Lần nhấn đầu diễn ra sau khi đếm ngược.

| Nơi nhận phím | Cách hoạt động |
| --- | --- |
| Cửa sổ đích có focus | Chỉ gửi khi cửa sổ đã chọn đang nhận nhập liệu. Chuyển đi sẽ tạm dừng, quay lại sẽ tiếp tục, đóng đích sẽ dừng. |
| Cửa sổ hiện hành | Sau khi xác nhận, phím đi theo cửa sổ đang nhận nhập liệu. Chuyển sang trình duyệt hay tài liệu có thể khiến phím nhập vào đó. |

Vẫn có thể gửi nhầm khi đổi cửa sổ đúng lúc nhấn. Chỉ dùng khi được phép, có người giám sát và dừng trước khi làm việc với dữ liệu nhạy cảm. Chưa hỗ trợ gửi vào cửa sổ chạy nền.

## Phím tắt và tùy chọn

| Hồ sơ | Cài đặt |
| :---: | :---: |
| [![Danh sách hồ sơ và chu kỳ ở chế độ sáng](docs/images/profiles-vi.png)](docs/images/profiles-vi.png) | [![Ngôn ngữ, phím tắt và khay hệ thống](docs/images/settings-vi.png)](docs/images/settings-vi.png) |

| Mặc định | Tác dụng |
| --- | --- |
| <kbd>F6</kbd> | Bật hoặc dừng tác vụ |
| <kbd>F6</kbd> / <kbd>F7</kbd> | Bắt đầu / dừng khi bật hai phím riêng |
| Giữ <kbd>F12</kbd> | Dừng khẩn cấp khi đếm ngược, đang chạy hoặc tạm dừng |

Mở **Cài đặt** để chọn hai phím riêng hoặc đặt phím tắt riêng cho hồ sơ hiện tại. Bấm nút phím tắt, nhấn phím thật rồi bấm **Áp dụng**. Tránh trùng phím tác vụ hoặc phím tắt của ứng dụng khác. Nếu đăng ký lỗi, đổi phím bị trùng rồi áp dụng lại. F12 có thể đồng thời tác động lên cửa sổ đang mở. Bấm quá nhanh có thể không được nhận.

- **Hồ sơ** cho phép tạo, chỉnh sửa, sao chép, đổi tên, xóa, nhập và xuất JSON. Cần giữ ít nhất một hồ sơ. Hồ sơ nhập phải có tên riêng.
- Tiếng Anh là mặc định. Vào **Settings → Language**, chọn **Tiếng Việt** hoặc **English** rồi bấm **Apply**. Ứng dụng ghi nhớ lựa chọn. Đổi giao diện sáng hoặc tối ở thanh bên.
- Có thể bật luôn trên cùng và thu nhỏ vào khay hệ thống. Menu khay có **Hiện**, **Dừng** và **Thoát**. Đóng cửa sổ chính sẽ dừng tác vụ và thoát.

## Dữ liệu và giới hạn

Ứng dụng lưu hồ sơ và cài đặt trong `data\library.json` cạnh EXE. Nếu thư mục không ghi được, ứng dụng thông báo và chuyển sang `%LOCALAPPDATA%\AutoKeyboard\data`. Sao lưu thư mục dữ liệu trước khi nâng cấp. Khi ứng dụng đã đóng, chỉ sao chép thư viện sang bản mới nếu không ghi đè hồ sơ cần giữ. Nhật ký xoay vòng `app.log` ghi sự kiện mở, đóng và lỗi khi thoát, không ghi nội dung bàn phím.

Chủ dự án đã xác nhận v1.0.4 hoạt động với Roblox trong điều kiện thử của mình. Chưa xác minh các trải nghiệm, cấu hình hoặc phiên bản khác. Không hỗ trợ Roblox chạy nền. Windows báo gửi thành công chưa đủ để kết luận ứng dụng đích đã nhận. Công cụ không vượt cơ chế bảo vệ. Nếu ứng dụng đích từ chối, hãy dừng lại. Khóa máy hoặc cho máy ngủ sẽ dừng tác vụ. Cần tự bắt đầu lại.

## Phát triển từ mã nguồn

<details>
<summary>Cài đặt Python, kiểm thử và đóng gói EXE portable</summary>

Dùng Python 64 bit trên Windows. Môi trường đóng gói dùng Python 3.13.14, PySide6 Essentials 6.12.1, pytest 9.2.0 và PyInstaller 6.22.3. Tại thư mục gốc của dự án, mở PowerShell để cài thư viện và chạy ứng dụng.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Đóng ứng dụng trước khi đóng gói. Kiểm thử tự động dùng bộ phát phím giả. Smoke test dùng dữ liệu tạm và không gửi phím.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe main.py --smoke-test
.\scripts\build.ps1
```

Script chạy kiểm thử, tạo EXE một tệp bằng `AutoKeyboard.spec`, kiểm tra khởi động EXE và in SHA-256. Tệp đầu ra là `dist\1.0.4\AutoKeyboard.exe`. Nếu thư mục đã tồn tại, script tạo thư mục cùng cấp có thêm dấu thời gian.

| Đường dẫn | Nội dung |
| --- | --- |
| `main.py`, `src/autokeyboard/` | Điểm khởi chạy, ứng dụng, giao diện, bộ xử lý tác vụ, mô hình và dịch vụ Windows |
| `tests/`, `pytest.ini` | Kiểm thử đơn vị và tích hợp |
| `scripts/`, `AutoKeyboard.spec`, `requirements.txt` | Công cụ đóng gói và thư viện |
| `docs/` | [Kiến trúc](docs/architecture.md) và [kiểm thử, xác minh bản phát hành](docs/testing.md) |

</details>

## Báo lỗi

Xem [lịch sử phiên bản](CHANGELOG.md) rồi [tạo báo lỗi](https://github.com/chungcb4444-alt/AutoKeyboard/issues/new). Ghi phiên bản Windows, phiên bản ứng dụng, chế độ cửa sổ, trạng thái Scan code, cách tái hiện, kết quả mong đợi, kết quả thực tế và mã lỗi nếu có. Cho biết kết quả thử với Notepad. Che dữ liệu cá nhân trong ảnh. Không đính kèm thư viện hồ sơ, token hay tài liệu riêng tư.
