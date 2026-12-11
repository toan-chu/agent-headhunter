---
name: web-sourcing
description: "Soạn truy vấn tìm ứng viên theo bảng tiêu chí và ghi kết quả có nguồn. Dùng khi kho hồ sơ và trang tuyển dụng đã xác nhận chưa đủ."
---

# web-sourcing

Dùng DuckDuckGo ở bậc thứ ba, sau khi chốt bảng tiêu chí và không có công cụ tuyển dụng phù hợp.

1. Xác nhận góc tam giác và công ty nào được đưa vào tìm.
2. Soạn chuỗi Boolean (ghép điều kiện tìm), trình nguyên văn và chờ duyệt từng chuỗi.
3. Ghi URL, tiêu đề, nguồn, góc và mã ứng viên đã trùng với kho CV. Nếu chưa có bằng chứng về công việc thực tế, hỏi thêm.

**Dừng và hỏi người dùng khi** chưa duyệt truy vấn, chạm giới hạn hoặc trang yêu cầu xác minh.

## Đầu vào và đầu ra

- Đầu vào: Bảng tiêu chí đã chốt, khu vực và công ty trong các góc tam giác.
- Đầu ra: Chuỗi Boolean để duyệt, rồi danh sách URL, góc và mã ứng viên đã biết.

## Công cụ dành cho agent

Chạy `python -B -m engine.run_skill web-sourcing` từ gốc repo với dữ liệu JSON UTF-8 trên stdin.

Gọi `propose` với `run`, `job`, `region` nếu có và `triangle`, ví dụ `{"vendor":["Nhà cung cấp A"],"competitor":["Đối thủ B"]}`. Tuỳ chọn `site` mặc định là `linkedin.com/in`. Đọc từng chuỗi cho user rồi gọi `search` với `run`, `approval_id` và nguyên văn `reply`. Mỗi mã chỉ gửi một chuỗi một lần. Muốn sửa chuỗi, tạo đề xuất mới rồi xin duyệt. Dừng khi báo xác minh hoặc đạt giới hạn. Sau xác minh, mở run mới và gửi nguyên lời `resolved_reply` khi user đã kiểm.
