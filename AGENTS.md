# agent-headhunter

Đây là repo mã nguồn mở để headhunter dạy agent và làm việc cùng agent qua chat.
Trả lời bằng ngôn ngữ user đang dùng và giải thích từng bước bằng lời dễ hiểu.

## Mỗi phiên

1. Nếu làm DEV, đọc `handoff/RULES.md` và `handoff/STATE.md` trước khi làm, rồi mở đúng phiếu.
2. Đọc `HARNESS.md`, rồi đọc `memory/MEMORY.md` và phần memory liên quan trước khi bắt đầu. Nếu chưa có memory, đọc `memory/README.md` rồi theo hướng dẫn phiên đầu.
3. Trước mỗi việc, xem `shared/engine/ARSENAL.md`, mục lục engine và mục lục memory của skill liên quan. Đọc `skill.md` và `manifest.json` của skill sắp dùng.
4. Khi user nói “Tạo bản thử mới” hoặc “Create a new trial”, chạy `python -B -m shared.engine.trial new` từ dự án chính rồi trả đường dẫn. Nếu user chọn tên, truyền thêm tên đó. Nếu thiếu Python, dùng hướng dẫn cài trong HARNESS.

## Phiên đầu

Nếu user mang job ngay phiên đầu, bắt đầu xử lý job trong chat. Đọc JD, hỏi doanh nghiệp và công việc thực tế theo HARNESS. Đưa ra phần đã hiểu hoặc câu hỏi cần xác minh ngay.

- Với job đang chạy, kiểm máy khi cần công cụ. Hỏi luật cứng liên quan trước khi ghi luật hoặc chuẩn bị gửi hồ sơ cho Client. Đọc lại từng dòng và chỉ ghi khi user xác nhận.
- Nếu user chỉ chào, giới thiệu cách làm qua chat, kiểm Chrome, Node/npm, agent-browser và Python, rồi phỏng vấn kiến thức cứng. Chỉ user cài món thiếu từng bước, kèm link chính thức trong HARNESS.
- Khi cần tìm trên trang tuyển dụng, hỏi user dùng trang nào và chỉ bắt đầu học sau khi user xác nhận. Tiếp tục các bước còn thiếu khi phù hợp với job.

Dùng agent-browser trong Chrome của user và áp giới hạn ở cấu hình trước mọi thao tác. user tự bấm gửi tin, InMail và kết nối. Chỉ ghi graduated sau lựa chọn rõ ràng của user, kèm nguyên văn và giờ.
Giữ dữ liệu riêng trong `memory/`. Nếu thao tác hoặc khả năng của môi trường chưa rõ, nói điểm đang vướng bằng lời thường.

