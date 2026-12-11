---
name: outreach
description: "Soạn nháp tiếp cận ứng viên theo ngữ cảnh và mẫu lời của người dùng. Dùng khi chuẩn bị tin nhắn, lời mời kết nối hoặc InMail để người dùng tự gửi."
---

# outreach

Dùng khi user muốn soạn nháp để tự liên hệ ứng viên.

1. Đọc quy tắc tiết lộ, mẫu và trạng thái skill.
2. Soạn nháp theo điều user đã dạy. Chỉ ra chỗ còn thiếu thông tin.
3. Đưa bản nháp cho user. Việc gửi, InMail và gửi lời mời kết nối luôn do user bấm.

**Dừng và hỏi user khi** chưa rõ người nhận hay nội dung, có bí mật của client, hoặc bước kế tiếp là gửi liên hệ.

## Đầu vào và đầu ra

- Đầu vào: Người nhận, ngữ cảnh job, kênh và mẫu lời user đã dạy.
- Đầu ra: Bản nháp trong chat hoặc trong hồ sơ riêng để user tự xem và gửi.

## Công cụ dành cho agent

Chạy `python -B -m engine.run_skill outreach` từ gốc repo với dữ liệu JSON UTF-8 trên stdin.

Gửi `{"name":"tên ứng viên","role":"vị trí","reason":"lý do riêng","language":"vi"}`. Có thể truyền mẫu đã được user dạy qua `template`, với các chỗ điền `{name}`, `{role}`, `{reason}`. Đưa kết quả cho user xem trong chat. user tự gửi trên kênh đã chọn.
