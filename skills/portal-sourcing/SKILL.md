---
name: portal-sourcing
description: "Làm theo công thức đã xác nhận trên trang tuyển dụng được phép, lưu nguồn hồ sơ và dừng khi hết quyền hoặc gặp xác minh. Dùng khi cần tìm ứng viên qua trang tuyển dụng được chỉ định."
---

# portal-sourcing

Dùng ở bậc thứ hai khi người dùng đã xác nhận trang, phạm vi và phương thức tự động được trang cho phép. Với LinkedIn, soạn truy vấn hoặc bộ lọc để người dùng tự thực hiện rồi nhập các hồ sơ được chọn. [Chính sách phần mềm của LinkedIn](https://www.linkedin.com/help/linkedin/answer/a1341387)

1. Nhờ user tự đăng nhập và để đúng một tab. Dùng hồ sơ Chrome đã mở hoặc hồ sơ riêng do engine giữ dưới .local/.
2. Dạy từng bước được quan sát rồi trình đúng thao tác để user duyệt. Graduate chỉ mở quyền tự chạy các bước đã học.
3. Thao tác được phép gồm điều hướng, điền và gửi tìm kiếm, lọc, mở hồ sơ, lưu ứng viên trong run hoặc dùng nút lưu vào dự án đã được xác nhận. User tự thực hiện gửi tin, InMail, kết nối, thanh toán, đăng nhập, đổi cài đặt.
4. Ghi nguồn và góc tam giác. Khi thấy CAPTCHA, đòi xác minh hoặc báo truy cập bất thường, dừng và chuyển lại cho user.

**Dừng và hỏi người dùng khi** chưa thấy tab đúng, thiếu recipe, nút có thể gửi liên hệ, hoặc thao tác đạt trần.

## Đầu vào và đầu ra

- Đầu vào: Job, portal, phiên Chrome có đăng nhập và project user chỉ định.
- Đầu ra: Hồ sơ tìm được, nguồn, góc tam giác và số thao tác trong run.

## Công cụ dành cho agent

Chạy `python -B -m engine.run_skill portal-sourcing` từ gốc repo với dữ liệu JSON UTF-8 trên stdin.

- Luôn truyền mã `run` và `site_url`. Dùng `snapshot`, `url` hoặc `title` để xem tab. Với cấu hình `connection:profile`, dùng `prepare-profile` với `reply` sau khi user xác nhận muốn mở cửa sổ đăng nhập.
- Dùng `teach` sau khi đọc lại thao tác, gồm `step` (mã), `operation`, `reply` và trường theo loại thao tác. `navigate` cần `url` chính xác. `fill-search`, `submit-search`, `filter`, `save-to-project` cần `role` và `label` đúng như trên tab. `open-profile`, `save-profile`, `save-to-project` cần `profile_prefix`.
- Dùng `propose` với mã `step` và `text` cho ô tìm, hoặc `url` và `corner` cho hồ sơ. Dùng `execute` với cùng nội dung, `approval_id` và nguyên văn `reply` lúc learning. Recipe đã Graduate có thể gọi `execute` trực tiếp. Dùng đường dẫn recipe được trả về để lưu lựa chọn Graduate qua `memory_io status` theo HARNESS.
- Khi `state:stopped`, giải thích nội dung `message`. Sau yêu cầu xác minh, chờ user tự kiểm và mở run mới với `resolved_reply` nguyên văn. Nhịp và giới hạn áp dụng bất kể hiện hay ẩn.
