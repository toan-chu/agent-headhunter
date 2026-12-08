# portal-sourcing

Dùng ở bậc thứ hai khi user đã xác nhận trang tuyển dụng, phạm vi và quyền sử dụng.

1. Nhờ user tự đăng nhập và để đúng một tab. Dùng hồ sơ Chrome đã mở hoặc hồ sơ riêng do engine giữ dưới .local/.
2. Dạy từng bước được quan sát rồi trình đúng thao tác để user duyệt. Graduate chỉ mở quyền tự chạy các bước đã học.
3. Thao tác được phép gồm điều hướng, điền và gửi tìm kiếm, lọc, mở hồ sơ, lưu ứng viên trong run hoặc dùng nút lưu vào dự án đã được xác nhận. User tự thực hiện gửi tin, InMail, kết nối, thanh toán, đăng nhập, đổi cài đặt.
4. Ghi nguồn và góc tam giác. Khi thấy CAPTCHA, đòi xác minh hoặc báo truy cập bất thường, dừng và chuyển lại cho user.

### Công cụ dành cho agent

- Luôn truyền mã `run` và `site_url`. Dùng `snapshot`, `url` hoặc `title` để xem tab. Với cấu hình `connection:profile`, dùng `prepare-profile` với `reply` sau khi user xác nhận muốn mở cửa sổ đăng nhập.
- Dùng `teach` sau khi đọc lại thao tác, gồm `step` (mã), `operation`, `reply` và trường theo loại thao tác. `navigate` cần `url` chính xác. `fill-search`, `submit-search`, `filter`, `save-to-project` cần `role` và `label` đúng như trên tab. `open-profile`, `save-profile`, `save-to-project` cần `profile_prefix`.
- Dùng `propose` với mã `step` và `text` cho ô tìm, hoặc `url` và `corner` cho hồ sơ. Dùng `execute` với cùng nội dung, `approval_id` và nguyên văn `reply` lúc learning. Recipe đã Graduate có thể gọi `execute` trực tiếp. Dùng đường dẫn recipe được trả về để lưu lựa chọn Graduate qua `memory_io status` theo HARNESS.
- Khi `state:stopped`, giải thích nội dung `message`. Sau yêu cầu xác minh, chờ user tự kiểm và mở run mới với `resolved_reply` nguyên văn. Nhịp và giới hạn áp dụng bất kể hiện hay ẩn.

