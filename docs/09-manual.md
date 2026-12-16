# Kiểm thử có giám sát · MANUAL_PENDING
Chỉ người dùng thực hiện trên desktop thử nghiệm, đóng tài liệu nhạy cảm. Dừng ngay nếu kết quả khác dự kiến.

1. Mở Notepad trống và Auto Keyboard bằng tài khoản thường. Xác minh không tự chạy. Chọn E bằng bàn phím, thử Hủy và Esc, thử phím trùng F6, F12. Chọn lại E, T 1 giây, nhấn 50 ms, 3 lần, chờ 3 giây.
2. Chọn đúng cửa sổ Notepad. Start và đưa Notepad lên trước. Mong đợi ba ký tự, bộ đếm 3 và tự dừng. Lặp lại, đổi focus giữa hai lần bấm, kiểm tra tạm dừng và tiếp tục, đóng đích phải dừng. Thử F12 trong đếm ngược, khi nhấn và khi tạm dừng. Kiểm tra không kẹt phím.
3. Thử chế độ cửa sổ hiện hành chỉ với hai tài liệu thử trống, xác nhận cảnh báo rồi đổi focus. Kiểm tra F6 giữ lâu, chế độ F6/F7 riêng, xung đột đăng ký, khóa máy và sleep phải dừng. Thử thu nhỏ, hiện, dừng, thoát qua khay và đóng X.
4. Roblox chỉ kiểm tra foreground khi quy định cho phép và có người giám sát. Nếu không nhận thì dừng và ghi nhận. Không thử chạy nền hoặc vượt bảo vệ. Số đếm chỉ cho biết adapter gửi thành công.


5. Đặt riêng hotkey theo hồ sơ, chuyển qua lại và thử nhập JSON sai. Thử một phiên thứ hai, xác nhận không tự khởi chạy khi mở lại, sau khóa màn hình hoặc sau lỗi. Kiểm tra VI/EN, sáng/tối, tab và DPI 100–150%, luôn trên cùng, taskbar và tray.
6. Đo trên máy thử có giám sát và ghi CPU, RAM, phiên bản Windows, thời gian mở EXE, độ trễ dừng và p95 sai số chu kỳ 1000 ms theo docs/05. Chỉ chạy soak 8 giờ khi có thời gian và sự đồng ý. Ghi riêng từng kết quả, ngày, cấu hình máy và lỗi.
7. Trên Windows 10/11 x64 sạch không có Python, mở EXE từ thư mục cho phép ghi, lưu một hồ sơ thử, đóng và mở lại. Kiểm tra dữ liệu khôi phục và trạng thái Sẵn sàng. Thử đường dẫn chỉ đọc để kiểm tra thông báo LocalAppData. Không chấp nhận phát hành nếu chưa nghiệm thu.
