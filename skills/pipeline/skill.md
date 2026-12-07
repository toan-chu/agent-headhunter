# pipeline

Dùng khi user muốn cập nhật tiến độ, quyền sở hữu ứng viên hoặc xem báo cáo tuần.

1. Đọc hồ sơ job và ứng viên liên quan, đối chiếu mốc cũ với cập nhật mới.
2. Ghi tiến độ và sổ quyền sở hữu kèm ngày, nguồn. Đưa tranh chấp cho user.
3. Tóm báo cáo tuần theo đúng khoảng ngày, chỉ ra mục chưa xác nhận.

**Dừng và hỏi user khi** nguồn xung đột, chưa có bằng chứng quyền sở hữu hoặc không rõ tuần nào.

### Công cụ dành cho agent

Dùng `claim` với `client`, `candidate` và `owner` trước khi giới thiệu hồ sơ. Nếu đã có người giữ, dừng để tránh gửi trùng. Dùng `progress` với `job`, `candidate`, `stage` và `confirmed:true` sau khi xác nhận, thêm `on` dạng YYYY-MM-DD hoặc `note` nếu cần. Các mốc là `sourced`, `screening`, `shortlisted`, `interview`, `offer`, `joined`, `closed`. Dùng `list` với `job` để xem tiến độ và `week` với `on` là ngày đầu tuần để xem báo cáo.

