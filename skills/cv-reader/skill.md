# cv-reader

Dùng khi user muốn gom và đọc CV trong inbox hoặc một thư mục đã chỉ.

1. Đọc từng file theo định dạng và dùng OCR cho bản scan khi công cụ đã có. Giữ file gốc.
2. Đối chiếu bản ghi theo email hoặc URL LinkedIn chuẩn hóa. Hỏi user khi hai dấu hiệu xung đột.
3. Lưu kết quả riêng và ghi rõ mục nào chưa đọc được.

**Dừng và hỏi user khi** thiếu công cụ cho định dạng, ảnh cần OCR, hoặc email và LinkedIn cho hai kết quả xung đột.

### Công cụ dành cho agent

Mặc định đọc `memory/inbox/`. Bổ sung `{"paths":["đường-dẫn-file-hoặc-thư-mục"]}` khi user đã chỉ chỗ khác. Trả mã hồ sơ và lỗi theo từng file. Nếu thiếu trình đọc, đọc hướng dẫn trả về cho user, rồi mới kiểm tra lại. File và nội dung đọc được lưu riêng. Đối chiếu hồ sơ trùng trước khi gửi cho client.

