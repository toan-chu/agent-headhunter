---
name: cv-reader
description: "Đọc CV cục bộ từ file hoặc kho hồ sơ người dùng chỉ định, phát hiện hồ sơ trùng và ghi lỗi theo từng file. Dùng khi nhập CV hoặc tìm ứng viên trong kho được phép."
---

# cv-reader

Dùng để đọc CV trong kho bên ngoài repo hoặc để đọc tài liệu user vừa đưa trong chat.

1. Ở bậc đầu tìm nguồn, dùng đường dẫn kho CV user đã xác nhận trong hồ sơ làm việc. Đọc tại chỗ và giữ nguyên file gốc. Với file dán hoặc đính kèm trong chat, dùng bản đầu vào riêng trong run.
2. Đọc từng file theo định dạng và dùng OCR khi cần đọc ảnh. Tạo chỉ mục trong `memory/candidates/`. Gộp theo email hoặc URL hồ sơ đã chuẩn hóa và hỏi user khi có dấu hiệu xung đột.
3. Với JD đã chốt, xếp hồ sơ theo bằng chứng trong bảng tiêu chí. Ghi rõ mục chưa đọc được và góc tam giác đã xác định.

**Dừng và hỏi người dùng khi** thiếu công cụ cho định dạng, ảnh cần OCR, hoặc email và LinkedIn cho hai kết quả xung đột.

## Đầu vào và đầu ra

- Đầu vào: PDF, DOCX, DOC, XLSX, ảnh scan, EML hoặc MSG từ thư mục user chỉ định.
- Đầu ra: Hồ sơ ứng viên riêng trong memory/candidates/ và danh sách file chưa đọc được.

## Công cụ dành cho agent

Chạy `python -B -m engine.run_skill cv-reader` từ gốc repo với dữ liệu JSON UTF-8 trên stdin.

Gọi `{"action":"source","job":"ma-job","run":"ma-run"}` để đọc kho đã xác nhận và trả danh sách xếp hạng. Có thể truyền `corners` theo mã ứng viên để bổ sung các góc đã kiểm. Khi user chỉ giao file hoặc muốn nhập lẻ, dùng `paths` và `run`. Trả mã hồ sơ và lỗi theo từng file. Nếu chưa có kho hoặc thiếu công cụ đọc một định dạng, hỏi đúng thư mục hoặc chỉ món cần cài.
