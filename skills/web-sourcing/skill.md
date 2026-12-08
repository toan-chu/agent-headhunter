# web-sourcing

Dùng DuckDuckGo ở bậc thứ ba, sau khi chốt bảng tiêu chí và không có công cụ tuyển dụng phù hợp.

1. Xác nhận góc tam giác và công ty nào được đưa vào tìm.
2. Soạn chuỗi Boolean (ghép điều kiện tìm), trình nguyên văn và chờ duyệt từng chuỗi.
3. Ghi URL, tiêu đề, nguồn, góc và mã ứng viên đã trùng với kho CV. Nếu chưa có bằng chứng về công việc thực tế, hỏi thêm.

### Công cụ dành cho agent

Gọi `propose` với `run`, `job`, `region` nếu có và `triangle`, ví dụ `{"vendor":["Nhà cung cấp A"],"competitor":["Đối thủ B"]}`. Tuỳ chọn `site` mặc định là `linkedin.com/in`. Đọc từng chuỗi cho user rồi gọi `search` với `run`, `approval_id` và nguyên văn `reply`. Mỗi mã chỉ gửi một chuỗi một lần. Muốn sửa chuỗi, tạo đề xuất mới rồi xin duyệt. Dừng khi báo xác minh hoặc đạt giới hạn. Sau xác minh, mở run mới và gửi nguyên lời `resolved_reply` khi user đã kiểm.

