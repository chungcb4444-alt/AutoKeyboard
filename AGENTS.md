# Quy tắc bắt buộc
- Trả lời tiếng Việt; Python + PySide6, Windows 10/11 x64. Đọc README, docs và prompt giai đoạn liên quan; không đọc lại file không đổi.
- Kiểm tra thư mục, git status và nhánh nếu có Git. Không sửa công việc có sẵn của người dùng; không commit/push/merge/reset hoặc xóa dữ liệu. Không cần tạo repo từ xa.
- Chỉ làm phạm vi v1.0; không thêm dependency nếu không giải thích. Không yêu cầu quyền admin, không can thiệp game, DLL, driver, bộ nhớ hoặc vượt Anti-Cheat. Không tự mở game hay gửi phím thật khi chưa có người giám sát.
- Test tự động dùng adapter giả; không gửi phím thật vào desktop. Không coi mock là bằng chứng tương thích Roblox. Không tự động hóa game nếu quy định không cho phép.
- Mỗi giai đoạn: đọc prompt, triển khai, chạy test, sửa lỗi trong phạm vi (tối đa 2 vòng sửa), ghi kết quả vào docs/08-progress.md rồi tự chuyển bước nếu đạt. Không bỏ qua lỗi, không sửa test chỉ để pass.
- Nếu thiếu Windows/GUI hoặc quyền chạy, ghi BLOCKED cho kiểm thử tương ứng; tiếp tục phần độc lập nếu an toàn. Nếu lỗi chặn phụ thuộc, dừng phần phụ thuộc. Không báo PASS khi chưa chạy.
- Không tự bật tác vụ lúc mở app; dừng an toàn và nhả phím do tool giữ. Không ghi nội dung bàn phím, không telemetry.
- Báo cáo cuối: file thay đổi, lệnh test, PASS/FAIL/BLOCKED, artifact thực có, hạn chế và việc cần người dùng làm. Không tự phát hành.
