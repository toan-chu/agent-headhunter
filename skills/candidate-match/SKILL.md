---
name: candidate-match
description: "Đối chiếu một hoặc nhiều hồ sơ ứng viên với bảng tiêu chí tuyển dụng đã chốt, trích bằng chứng và đề xuất câu hỏi xác minh. Dùng khi sàng lọc hoặc giải thích thứ tự hồ sơ."
---

# candidate-match

Dùng khi user muốn xem một nhóm hồ sơ theo yêu cầu job.

1. Đọc JD, tiêu chí hiện có và trạng thái skill.
2. Đối chiếu từng tiêu chí với kinh nghiệm cụ thể, phần ứng viên trực tiếp làm và kết quả nếu có. Ghi Đạt, Chưa đủ bằng chứng hoặc Không đạt, rồi hỏi để xác minh điều còn thiếu.
3. Trong learning, đưa mẫu nhỏ để user sửa cách đối chiếu và ghi điều học được.

**Dừng và hỏi user khi** thiếu tiêu chí, dữ liệu mâu thuẫn hoặc user cần tự quyết định hồ sơ.

## Đầu vào và đầu ra

- Đầu vào: JD đã xác nhận, hồ sơ ứng viên và tiêu chí user đã dạy.
- Đầu ra: Bảng ba mức theo từng tiêu chí, dòng bằng chứng, phần trực tiếp làm, kết quả, câu hỏi xác minh và thứ tự gợi ý.

## Công cụ dành cho agent

Chạy `python -B -m engine.run_skill candidate-match` từ gốc repo với dữ liệu JSON UTF-8 trên stdin.

Gửi `{"job":"ma-job","candidate":"mã CV đã đọc"}` hoặc cung cấp `text` của CV. Để xếp nhiều hồ sơ, gửi `candidates` là danh sách các mục có mã `candidate` và `text` nếu chưa có hồ sơ đã lưu. Đọc thứ tự `ranking`, ưu tiên số tiêu chí bắt buộc đạt rồi mới đến tổng trọng số đã đạt. Dùng kết quả từng tiêu chí để giải thích thứ tự, cùng câu hỏi cần hỏi thêm.

Các từ tương đương giúp nhận diện phần việc. Để ghi từ tương đương, dùng memory-io ghi vào `me/screening.md` với nguồn `user-xác-nhận` và nội dung là chuỗi JSON `{"criterion":"đúng tên tiêu chí","terms":["dấu hiệu tương đương"]}`. Dòng liệt kê kỹ năng và câu tự nhận như “có hiểu biết về” chỉ giúp đặt câu hỏi kiểm thêm. Đào tạo hoặc cấu hình công cụ là dấu hiệu liên quan khi tiêu chí cần người trực tiếp vận hành. Với bảng đã lưu từ bản cũ, đưa qua jd-intake để bổ sung bối cảnh và xác nhận lại.
