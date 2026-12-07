# outreach

Dùng khi user muốn soạn nháp để tự liên hệ ứng viên.

1. Đọc quy tắc tiết lộ, mẫu và trạng thái skill.
2. Soạn nháp theo điều user đã dạy. Chỉ ra chỗ còn thiếu thông tin.
3. Đưa bản nháp cho user. Việc gửi, InMail và gửi lời mời kết nối luôn do user bấm.

**Dừng và hỏi user khi** chưa rõ người nhận hay nội dung, có bí mật của client, hoặc bước kế tiếp là gửi liên hệ.

### Công cụ dành cho agent

Gửi `{"name":"tên ứng viên","role":"vị trí","reason":"lý do riêng","language":"vi"}`. Có thể truyền mẫu đã được user dạy qua `template`, với các chỗ điền `{name}`, `{role}`, `{reason}`. Đưa kết quả cho user xem trong chat. user tự gửi trên kênh đã chọn.

