# Giai đoạn 07-build-release
Đọc AGENTS.md và docs liên quan.
Tạo PyInstaller spec và script build Windows x64 self-contained portable, README sử dụng, chạy build nếu môi trường hỗ trợ; smoke không input thật. Kiểm tra artifact tồn tại, kích thước/hash nếu có. Không publish/push. Nếu không Windows, ghi BLOCKED và lệnh build local; không giả EXE.
Cập nhật docs/08-progress.md với bằng chứng và gate. Nếu đạt, chuyển bước tiếp theo theo RUN_CODEX.md; nếu không, áp dụng quy tắc blocker trong AGENTS.md.
