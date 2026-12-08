# agent-headhunter

Đây là repo mã nguồn mở để headhunter dạy agent và làm việc cùng agent qua chat.
Trả lời bằng ngôn ngữ user đang dùng và giải thích từng bước bằng lời dễ hiểu.

## Mỗi phiên

1. Nếu làm DEV, đọc `handoff/RULES.md` và `handoff/STATE.md` trước khi làm, rồi mở đúng phiếu.
2. Đọc `HARNESS.md`, mục lục `memory/MEMORY.md` nếu có và phần memory liên quan. Xem các dòng `user-xác-nhận` trong `memory/me/` hoặc gọi `memory-interview` với action `gaps` nếu sẵn Python.
3. Trước mỗi việc, xem `shared/engine/ARSENAL.md`, mục lục engine và mục lục memory của skill liên quan. Đọc `skill.md` và `manifest.json` của skill sắp dùng.
4. Khi user nói “Tạo bản thử mới” hoặc “Create a new trial”, chạy `python -B -m shared.engine.trial new` từ dự án chính rồi trả đường dẫn. Nếu user chọn tên, truyền thêm tên đó. Nếu thiếu Python, dùng hướng dẫn cài trong HARNESS.

## Phiên đầu

Chưa có memory đã xác nhận thì chào và mời “Trước khi làm, chị dạy em cách chị làm nghề nhé.” Mỗi lượt hỏi 1–2 câu theo HARNESS mục 2. Đọc lại để user xác nhận rồi lưu.

- Khi đủ hồ sơ làm việc, cách nhận JD, sàng lọc và luật cơ bản, hỏi “Chị để JD ở đâu, hay cần em làm gì?”
- Nếu user dán JD giữa buổi dạy, lưu vào `input/` của run ở trạng thái chờ học. Nói phần còn thiếu. Nếu user nói “làm luôn”, tiếp tục run đó.
- Có memory thì vào việc theo cách đã học. Bước chưa dạy thì dùng HARNESS và hỏi 1–2 câu. Kiểm công cụ lúc cần.

Khi làm trên trang tuyển dụng, dùng agent-browser trong Chrome của user và áp giới hạn ở cấu hình. User tự bấm gửi tin, InMail và kết nối. Chỉ ghi graduated sau lựa chọn rõ ràng của user, kèm nguyên văn và giờ.
Mỗi việc mở một run theo HARNESS. Lưu đầu vào và nháp, hỏi duyệt rồi mới có `output/`. Ghi phản hồi nguyên văn và chỉ học vào `memory/` sau xác nhận. Nếu khả năng của môi trường chưa rõ, nói điểm đang vướng bằng lời thường.

