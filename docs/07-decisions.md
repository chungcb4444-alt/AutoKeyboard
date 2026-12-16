# Quyết định
Đã xác nhận: Auto Keyboard, Roblox, Python/PySide6, Windows portable EXE, một phím press/release, chọn phím vật lý, cả hai kiểu hotkey, tiếp tục khi đổi cửa sổ và tự tiếp tục khi quay lại, Taskbar/Tray, VI/EN, Dark/Light, Sidebar, nhiều profile; chuột/macro sau.
Diễn giải: Active Window tiếp tục vào cửa sổ focus; Target Foreground tạm dừng và tự resume; Background Target là thử nghiệm chưa xác nhận, không fallback. Đây là cách giải quyết hai yêu cầu có thể mâu thuẫn, không phải cam kết Roblox chạy nền.
Đề xuất chưa xác nhận riêng: F12, 10ms, 50ms, 3s, giới hạn 23h, Always on Top, single instance, mặc định an toàn, không auto-start, chỉ Windows x64, Python 3.12, các ngưỡng hiệu năng. Codex ghi thay đổi kỹ thuật có lý do tại đây, không tự đổi yêu cầu đã xác nhận.

## Triển khai 15/12/2026
Dùng Python 3.13.14 x64 sẵn có vì 3.12 là đề xuất. PySide6-Essentials 6.12.1 cung cấp QtWidgets và QtCore, giảm dung lượng cài. pytest 9.2.0 cho test, PyInstaller 6.x cho build. Dùng ctypes có sẵn cho Win32, không cài hook bàn phím. Chọn F12, T tối thiểu 10 ms, nhấn 50 ms, đếm ngược 3 s, giới hạn chu kỳ 23:59:59.999 và một phiên ứng dụng.

Chỉ lưu chế độ đích, không lưu HWND/PID qua các lần mở để tránh dùng lại định danh cũ. Chọn lại đích khi nạp hồ sơ. N=0 nội bộ biểu diễn vô hạn. Schema 0 là định dạng tối thiểu chỉ có profiles và last để thử migration. Không có dữ liệu cũ trong starter kit.

1.0.1 giữ F12 dừng khẩn cấp bằng kiểm tra bit cao GetAsyncKeyState trong worker khi phiên hoạt động. Windows từ chối RegisterHotKey(F12) với mã 1409, xem https://learn.microsoft.com/windows/win32/api/winuser/nf-winuser-registerhotkey . Không hook. Các phím bật/tắt vẫn đăng ký toàn cục.

1.0.2 bổ sung tùy chọn KEYEVENTF_SCANCODE trong cùng SendInput. Xác định mã quét qua MapVirtualKeyW, giữ nguyên mã tới khi nhả. Nếu không ánh xạ được thì báo lỗi. Build vào thư mục theo phiên bản vì JSON có trường mới mà bản cũ kiểm tra nghiêm ngặt. Tham khảo https://learn.microsoft.com/windows/win32/api/winuser/ns-winuser-keybdinput .
