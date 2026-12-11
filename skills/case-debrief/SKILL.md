---
name: case-debrief
description: "Rút kinh nghiệm sau ca tuyển, xin xác nhận bài học và chuẩn bị gói chia sẻ đã ẩn danh nếu người dùng yêu cầu. Dùng khi tổng kết ca hoặc cập nhật cách làm."
---

# case-debrief

Dùng khi user muốn rút kinh nghiệm từ một ca hoặc chuẩn bị gói chia sẻ.

1. Rút bài học và đưa user xem. Ghi ngày, nguồn và cập nhật mục lục.
2. Nếu user muốn chia sẻ, ẩn danh cả nội dung, tên file và siêu dữ liệu, rồi cho user xem trước. Khi được duyệt, tạo ZIP trong memory/share/.
3. Nếu share.email_to có địa chỉ, mở email nháp mailto và báo user tự kéo ZIP vào thư vì mailto không đính kèm được. Nếu địa chỉ trống, trả đường dẫn ZIP và chờ user điền địa chỉ khi cần nháp.

**Dừng và hỏi user khi** còn dữ liệu có thể nhận diện, user chưa duyệt bản xem trước hoặc chưa có địa chỉ để mở nháp.

## Đầu vào và đầu ra

- Đầu vào: Ghi chú ca, bài học đề xuất và địa chỉ chia sẻ tùy chọn trong cấu hình riêng.
- Đầu ra: Bài học trong memory/. Nếu user duyệt chia sẻ, một ZIP riêng và email nháp mailto nếu có địa chỉ.

## Công cụ dành cho agent

Chạy `python -B -m engine.run_skill case-debrief` từ gốc repo với dữ liệu JSON UTF-8 trên stdin.

Dùng `lesson` cùng nội dung và `confirmed:true` sau khi đọc lại bài học. Dùng `preview` với `manifest`, `notes` là bảng tên file → nội dung và `remove` là danh sách định danh cần lọc. Hiển thị manifest và các ghi chú cho user. Khi user duyệt đúng bản đó, gửi lại dữ liệu với `action:"share"`, `approved:true` và `preview_id` đã nhận. Nếu có địa chỉ nhận, thêm `open_draft:true` để mở riêng bản nháp khi user muốn. user tự đính kèm ZIP và bấm gửi.
