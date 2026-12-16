# Tiến độ
Đã triển khai đến v1.0.4. Các kết quả bên dưới được giữ theo thời điểm kiểm thử. Mỗi giai đoạn ghi trạng thái PASS / FAIL / BLOCKED / MANUAL_PENDING, file, lệnh, kết quả, hạn chế và bước kế tiếp.

## 15/12/2026 · Windows 11 build 26300 AMD64
Lệnh test mặc định mỗi bước là `.venv\Scripts\python.exe -m pytest -q` (toàn bộ test hiện có). Không phát phím thật.

### 00 PASS
Workspace ban đầu chỉ có starter kit, git status --short --branch báo không có repository. Python 3.13.14, python -m venv .venv, pip install -r requirements.txt. main.py, src, resources, scripts, tests, pytest.ini và requirements.txt. Smoke import 1 passed. Chuyển 01.

### 01 PASS · MANUAL_PENDING
core/ports.py, services/windows.py, test_windows.py, docs/09-manual.md. 4 passed, kiểm tra ABI x64 và giả lập input/hotkey, rollback. Chưa nhận phím vật lý hoặc thử Notepad/Roblox. Chuyển 02.

### 02 PASS
models/config.py, core/engine.py, test_engine.py. 29 passed. Clock giả, N=1/100, vô hạn, biên thời gian, Start trùng, Stop ở bốn trạng thái, lỗi down/up, mất focus và đóng đích, sleep và không bấm bù. Không suy diễn timing thực. Chuyển 03.

### 03 PASS · MANUAL_PENDING
ui/window.py, capture.py, text.py, models/library.py, tests/conftest.py, test_ui.py. 32 passed, gồm Qt offscreen, capture Esc/hủy/trùng, sidebar, VI/EN, theme, khóa cấu hình và từ chối Active. Chưa đánh giá trực quan DPI trên màn hình thật. Chuyển 04.

### 04 PASS
services/storage.py, core/ports.py, ui/window.py, test_storage.py, test_ui.py. 44 passed. CRUD, đổi hồ sơ, JSON v1, chuyển v0, import sai, ghi atomic khi replace lỗi, fallback, khôi phục thiết lập. Chuyển 05.

### 05 PASS · MANUAL_PENDING
app/__init__.py, app/desktop.py, test_desktop.py. 47 passed. Windows mutex tên ngẫu nhiên, kiểm tra API desktop, giả lập hotkey thành công/thất bại, tray Stop/Exit và cleanup. Chưa đăng ký phím thật hoặc thao tác desktop. Background vô hiệu. Chuyển 06.

### 06 PASS · MANUAL_PENDING
47 → 49 → 51 passed. Hai vòng rà soát, chỉnh capture Space, hotkey riêng theo hồ sơ, bố cục, kiểm tra hủy sau focus, bỏ chu kỳ quá hạn và kiểm thử thử lại key-up. Cập nhật src, tests và docs/09-manual.md. Log chỉ ghi sự kiện vòng đời và lỗi cleanup, không ghi nội dung phím.
- .venv\Scripts\python.exe -m compileall -q main.py src tests và import main, autokeyboard.app.desktop thành công. pip check không báo lỗi.
- Windows().awake() trả True. Windows().choices() bị chặn trong sandbox, kiểm tra lại ngoài sandbox trả list. Không lưu tiêu đề cửa sổ. Ảnh Qt offscreen ban đầu thiếu font. Kết xuất lại với Qt Windows cửa sổ ẩn, kiểm tra VI tối và EN sáng tại build/vi.png và build/en.png.
- Kiểm thử thủ công, CPU/RAM, độ trễ Stop/khởi động, p95 và soak 8 giờ chưa thực hiện. Chuyển 07.

### 07 PASS build và smoke · MANUAL_PENDING nghiệm thu
AutoKeyboard.spec, scripts/build.ps1, app/smoke.py, app/__init__.py, README.md. Chạy `.\scripts\build.ps1` với PyInstaller 6.22.3. 51 passed, main.py --smoke-test và EXE --smoke-test trả 0. Cửa sổ ẩn, adapter giả, lưu VI → EN và nạp lại trong thư mục tạm, menu khay và không tự chạy. Nhật ký phân tích PyInstaller trong build/AutoKeyboard/warn-AutoKeyboard.txt liệt kê module tùy chọn và import nền tảng, không gặp lỗi import trong smoke.

- `dist\AutoKeyboard.exe` · 38.636.586 byte
- SHA-256 `2E756B745DB4D85695A6266A9257E3E92B1D27E0C403F1B636CFE8E4DFD7E857`
- Không có lỗi tự động chặn. Chưa kiểm tra máy sạch không Python, Windows 10, đăng ký hotkey vật lý, gửi phím, khóa/sleep thật, tray thật, Notepad, Roblox hoặc hiệu năng. Làm tiếp theo docs/09-manual.md nếu được phép. Chưa phát hành.

### 15/12/2026 · 1.0.1 · Sửa đăng ký phím tắt
FAIL bản 1.0.0 khi đăng ký F12 trên Windows, mã 1409. Kiểm tra tạm bằng HWND ẩn, F6, F7, F8, F9, F10, F11 đăng ký và hủy thành công. F12 dành cho debugger. Sửa services/windows.py, app/desktop.py, core/engine.py, ui/window.py, phiên bản và test_engine.py, test_emergency.py. Không dùng RegisterHotKey cho F12. Worker chỉ kiểm tra trạng thái hiện tại của F12 trong phiên, không đọc lịch sử hay ghi nội dung. Giữ F12 cho tới khi dừng, có thể bỏ lỡ lần chạm quá ngắn. Các phím điều khiển đăng ký lỗi vẫn chặn chạy và báo phím cùng mã Windows.
PASS compileall, import và pytest -q (60 passed). Kiểm tra desktop thật với adapter phát phím giả, hồ sơ hiện có, đăng ký F6, theo dõi phiên, Start enabled, không cảnh báo, không tự chạy. .\scripts\build.ps1 PASS cả smoke nguồn và EXE. dist\AutoKeyboard-1.0.1.exe 38.638.650 byte SHA256 21AC9EB1847D8B4497BBDA8CA75ECABF176018E3AE66EFEEC7B317A51189BC75. Đã mở EXE mới, xác nhận một cửa sổ hiển thị và hoạt động. Bản gốc dist\AutoKeyboard.exe giữ nguyên. MANUAL_PENDING cho thao tác thật F6, giữ F12, Notepad, chuyển focus và các mục còn lại của 07.

### 1.0.2 · Gửi theo vị trí phím
Người dùng xác nhận 1.0.1 gõ được chữ trong Notepad nhưng chưa thấy tác dụng khi Roblox ở foreground. Không kết luận nguyên nhân. Bổ sung tùy chọn scan_code mặc định tắt cho từng Task, đọc được JSON cũ. Sửa models/config.py, services/storage.py và windows.py, core/ports.py và engine.py, ui/window.py, phiên bản, scripts/build.ps1 và kiểm thử.
- Lần đầu 69 passed, 1 failed. MapVirtualKeyW trả 0x4B cho cả mũi tên trái và Num 4. Giữ cờ extended cho nhóm điều hướng, thêm kiểm tra phân biệt Numpad. Lệnh compileall, import và pytest -q trong .venv PASS 74 bài, kiểm thử gói SendInput bằng adapter giả. Xem build/vi-1.0.2.png.
- .\scripts\build.ps1 PASS 74 bài và smoke nguồn, EXE. dist\1.0.2\AutoKeyboard.exe 38.639.277 byte, SHA256 495FBA4D1CD5A47E71EE910127F55A28AA05C47BF7A44735B74453AC9F9FC124.
- MANUAL_PENDING cho phím thật trên 1.0.2. Không mở game, không tự gửi phím, chưa xác nhận tương thích Roblox.

### Theo dõi kiểm thử thủ công 1.0.2
Người dùng báo chưa thấy tác dụng trong Roblox. Đã xác minh đúng EXE 1.0.2 đang mở, hồ sơ lưu trên đĩa dùng cách gửi cũ, lặp vô hạn và cửa sổ hiện hành. Không suy diễn chế độ của phiên chưa lưu. Log chỉ ghi startup, chưa xác minh bộ đếm hay focus thời điểm gửi vì cửa sổ thu nhỏ. Chưa xác nhận tương thích. Cần đối chiếu bộ đếm và kết quả trong Notepad có giám sát, giới hạn số lần. Không tự gửi phím hoặc thao tác trong game.

### 16/12/2026 · 1.0.3 · Chỉnh giao diện từ 1.0.2
- Chỉnh src/autokeyboard/ui/window.py và ui/text.py, cập nhật phiên bản trong src/autokeyboard/__init__.py và thêm kiểm thử trong tests/integration/test_ui.py. Danh sách thả xuống đồng màu, mũi tên gọn, ẩn cột số thứ tự và ô góc, thanh trạng thái chỉ còn thời gian và trạng thái. Cửa sổ mặc định 930 × 530. Bộ đếm nội bộ, số lần lặp, lưu trữ và bộ phát phím giữ nguyên.
- Windows 11 x64, Python 3.13.14. .venv/Scripts/python.exe -m compileall -q main.py src tests PASS. .venv/Scripts/python.exe -m pytest -q ban đầu 74 PASS. Hai bài mới bấm chọn ngay khi mở popup bị lỗi. Đối chiếu với QComboBox mặc định ở 0, 30, 250 và 500 ms, cả hai đều chọn được ở 500 ms. Bổ sung khoảng chờ theo doubleClickInterval trong mô phỏng, giữ nguyên tiêu chí chọn và đóng. 76 PASS. Đã xem ảnh Windows ẩn hai chủ đề tại build/ui-1.0.3/ và kiểm tra chọn mục Qt offscreen VI/EN. Không gửi phím thật.
- scripts/build.ps1 PASS 76 test và smoke nguồn, EXE. dist/1.0.3/AutoKeyboard.exe 38.640.507 byte. SHA-256 E295EA6D5E6F2695FE5FE123E405C17A24216AEE421320A42EC830C7321B0A0E. Đã sao chép và đối chiếu library.json với 1.0.2. Bản cũ giữ nguyên. MANUAL_PENDING kiểm tra hiển thị trực tiếp ở DPI khác.

### 16/12/2026 · 1.0.4 · English mặc định
- Cập nhật src/autokeyboard/models/library.py, __init__.py của gói, app/smoke.py, tests/integration/test_ui.py và tests/unit/test_storage.py. Dùng English cho hồ sơ cài đặt mới và ghi nhớ ngôn ngữ người dùng chọn.
- compileall PASS. pytest -q lần đầu 76 PASS, 1 FAIL vì kiểm thử tiếng Việt vẫn ở trang Cài đặt sau Apply. Sửa bước điều hướng của cả hai ngôn ngữ. Chạy lại 77 PASS. scripts/build.ps1 chạy 77 test và smoke nguồn, EXE PASS với dữ liệu tạm, xác nhận Ready khi mở mới và Sẵn sàng khi nạp lại lựa chọn tiếng Việt. Không gửi phím thật.
- dist/1.0.4/AutoKeyboard.exe 38.642.118 byte, SHA-256 2D8B7103E3BB5DEC2A17416267E6A5E4B2C42223E9F2899B7215ED1929FAE212. Sao chép và đối chiếu hồ sơ từ 1.0.3, giữ bản cũ.

## 16/12/2026 · Chuẩn bị phát hành v1.0.4
1. Kiểm kê kho ban đầu không có .git, không có nhánh hoặc remote. Giữ src, main.py, docs, prompts, tests, resources, scripts, spec và cấu hình. Đã dọn 55 tệp sinh tự động gồm 36 tệp bytecode, 5 tệp cache pytest, 14 tệp trung gian PyInstaller, cùng scripts/.gitkeep và tests/unit/.gitkeep đã hết vai trò. Giữ .venv, ảnh đối chiếu cũ, dữ liệu và các bản EXE đã có. Không đưa chúng vào Git.
2. Bổ sung .gitignore, giữ cấu trúc import và các tệp đánh dấu gói, bỏ import replace không dùng trong test_storage.py. Không thay mã ứng dụng.
3. README.md và README.vi.md hướng dẫn sử dụng và phát triển. Người dùng xác nhận v1.0.4 hoạt động với Roblox trong điều kiện riêng. Chưa xác nhận chạy nền, không tự thử game.
4. CHANGELOG.md tổng hợp v1.0.0–1.0.4 từ nhật ký. Cập nhật mặc định English và mô tả đồng hồ trong docs/03-ui-design.md.
5. Windows 11 x64, Python 3.13.14. Dùng .venv/Scripts/python.exe chạy pip check, compileall -q main.py src tests, import 16 module, pytest -q (77 PASS). scripts/build.ps1 chạy lại 77 PASS, smoke nguồn và EXE PASS. Dùng adapter giả cho gửi phím, hotkey, dừng khẩn cấp và khay, Qt offscreen cho UI. Không gửi phím thật hay mở game. Kiểm tra trên máy sạch, Windows 10 và soak vẫn MANUAL_PENDING.
6. PyInstaller 6.22.3 tạo bản riêng trong dist/1.0.4-20261216-090251-181. Kiểm tra PE x64 GUI, asInvoker, Python đi kèm, phiên bản nhúng 1.0.4 và SHA-256 của bản ổn định không thay đổi. ZIP đã kiểm tra CRC, danh sách bốn tệp và từng byte với bản gốc.
   - AutoKeyboard.exe · 38.640.722 byte · SHA-256 758dbfc764e17b435bec8f3ef5fec5005914d0b621ceb38ba61df92242379b04
   - AutoKeyboard-v1.0.4-Windows-x64.zip · 38.346.693 byte · SHA-256 4b4018b2f395e398df81f48e719c03221ee6994cf98fe47bcfe690e24c54e699
7. Không có gh trên PATH. Xác minh tài khoản qua kết nối GitHub và API dùng Git Credential Manager. Đã tạo kho riêng tư chungcb4444-alt/AutoKeyboard theo yêu cầu công bố của chủ dự án, kiểm tra trước khi đưa mã lên thấy 0 nhánh, 0 tag và 0 release.
8. PASS · [Auto Keyboard v1.0.4](https://github.com/chungcb4444-alt/AutoKeyboard/releases/tag/v1.0.4) đã phát hành ngày 16/12/2026 trong kho Private. GitHub xác nhận tag v1.0.4 trỏ tới [8b6c5d7](https://github.com/chungcb4444-alt/AutoKeyboard/commit/8b6c5d7b69e4cd2e2cbdc1d969d75fad75d90089), release không còn là bản nháp, đúng hai tệp đính kèm và hai SHA-256 như mục 6.
- Đã kiểm tra 58 tệp stage, quy tắc loại trừ, nội dung diff và mẫu bí mật. Chuẩn hóa LF qua .gitattributes, bỏ dòng trống thừa ở cuối tệp, xác minh cây cú pháp không đổi và chạy lại pytest 77 PASS. Sau build đã dọn thêm 54 tệp cache và trung gian sinh lại. Không thay đổi hành vi ứng dụng. Commit ghi kết quả sau phát hành chỉ cập nhật nhật ký, giữ nguyên tag.
