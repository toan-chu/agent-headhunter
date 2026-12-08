# cv-reader

Dùng để đọc CV trong kho bên ngoài repo hoặc để đọc tài liệu user vừa đưa trong chat.

1. Ở bậc đầu tìm nguồn, dùng đường dẫn kho CV user đã xác nhận trong hồ sơ làm việc. Đọc tại chỗ và giữ nguyên file gốc. Với file dán hoặc đính kèm trong chat, dùng bản đầu vào riêng trong run.
2. Đọc từng file theo định dạng và dùng OCR khi cần đọc ảnh. Tạo chỉ mục trong `memory/candidates/`. Gộp theo email hoặc URL hồ sơ đã chuẩn hóa và hỏi user khi có dấu hiệu xung đột.
3. Với JD đã chốt, xếp hồ sơ theo bằng chứng trong bảng tiêu chí. Ghi rõ mục chưa đọc được và góc tam giác đã xác định.

### Công cụ dành cho agent

Gọi `{"action":"source","job":"ma-job","run":"ma-run"}` để đọc kho đã xác nhận và trả danh sách xếp hạng. Có thể truyền `corners` theo mã ứng viên để bổ sung các góc đã kiểm. Khi user chỉ giao file hoặc muốn nhập lẻ, dùng `paths` và `run`. Trả mã hồ sơ và lỗi theo từng file. Nếu chưa có kho hoặc thiếu công cụ đọc một định dạng, hỏi đúng thư mục hoặc chỉ món cần cài.

