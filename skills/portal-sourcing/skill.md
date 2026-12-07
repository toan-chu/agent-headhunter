# portal-sourcing

Dùng khi user muốn tìm hoặc lưu hồ sơ trong portal tuyển dụng đã xác nhận.

1. Đọc recipe và trạng thái skill rồi kiểm tab và project.
2. Chỉ xem đúng tab ở trang user đã xác nhận. Bộ đếm tính trước từng lệnh đọc. user tự bấm nếu cần tìm trên giao diện, lưu vào project hoặc gửi.
3. Dừng theo quy tắc hai lỗi giao diện liên tiếp trong HARNESS.

**Dừng và hỏi user khi** chưa thấy tab đúng, thiếu recipe, nút có thể gửi liên hệ, hoặc thao tác đạt trần.

### Công cụ dành cho agent

Gửi `{"site_url":"https://trang-user-da-xac-nhan","action":"snapshot"}`. Có thể dùng `url` hoặc `title` để kiểm tab. Engine dùng Chrome đã đăng nhập của user, kiểm hostname và đếm từng lệnh đọc. Agent hướng dẫn user chọn đúng màn hình khi tab không đúng. Kết quả là nội dung để đọc. Khi cần bấm tìm, lưu vào project hoặc bất kỳ nút gửi nào, chỉ user thao tác.

