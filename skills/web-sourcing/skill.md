# web-sourcing

Dùng khi user muốn tìm trên một nguồn web mình đã xác nhận dùng.

1. Đọc job, phạm vi và recipe của nguồn.
2. Dùng cách tìm user dạy, gồm từ khóa hoặc Boolean nếu đã học. Áp giới hạn trước khi thao tác.
3. Ghi link, nguồn và điểm liên quan cho kết quả có bằng chứng.

**Dừng và hỏi user khi** nguồn chưa được xác nhận, chạm giới hạn, bị yêu cầu đăng nhập hoặc chưa có cách dùng đã học.

### Công cụ dành cho agent

Dùng `{"query":"\"cụm từ\" OR thuật-ngữ -từ-loại"}` sau khi user xác nhận DuckDuckGo trong hồ sơ riêng. Một lần gọi tính một lượt. Engine trả tiêu đề và link, user hoặc agent xem kết quả phù hợp trong phạm vi đã thống nhất. Nếu kết quả rỗng, nói không lấy được kết quả hữu ích và xác nhận lại câu tìm trước khi thử tiếp.

