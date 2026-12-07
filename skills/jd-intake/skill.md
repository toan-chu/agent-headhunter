# jd-intake

Dùng khi user đưa yêu cầu tuyển mới hoặc bổ sung thông tin cho một job.

1. Nghiên cứu doanh nghiệp trước khi chốt tiêu chí. Dùng nguồn đã có qua `client-research` hoặc hỏi user công ty bán gì, cho ai và vị trí thực sự làm gì. Khi memory trống, dùng câu hỏi ở HARNESS mục 2.
2. Đọc JD và ghi chú ca. Đối chiếu công việc thực tế với JD, cho user xem bối cảnh, các điểm lệch, giả định và bảng tiêu chí.
3. Xin xác nhận rõ về đúng bảng vừa xem. Ghi `user` nếu user tự xác nhận hoặc `client qua user` nếu user chuyển lại lời của client. Giữ nguyên câu xác nhận và giờ có múi giờ.

**Dừng và hỏi user khi** thiếu mã job, nội dung bắt buộc hoặc có chỉ dẫn mâu thuẫn.

### Công cụ dành cho agent

Gửi `{"job":"ma-job","jd":"nội dung JD","title":"tên vị trí"}` hoặc truyền `jd_path` nếu user đã chỉ file. Skill tạo nháp từ gạch đầu dòng yêu cầu và ưu tiên. Với JD khác bố cục, cung cấp `criteria` gồm `label`, `required`, tùy chọn `weight` và `terms`. Tách mỗi đầu việc cần kiểm thành một tiêu chí.

Chỉ gửi `confirmed:true` sau khi trình bản chốt và nhận lời xác nhận rõ, ví dụ “Tôi xác nhận bảng tiêu chí này” hoặc “I confirm this scorecard”. Gửi kèm:

- `business_context` gồm `offering` (bán gì), `customers` (cho ai), `actual_work` (vị trí thực sự làm gì), `jd_differences` (danh sách điểm lệch), `source` (URL hoặc `user kể`) và `assumptions` (danh sách điểm còn giả định). Dùng `[]` khi đã kiểm và không có mục nào trong danh sách.
- `confirmation` gồm `by` là `user` hoặc `client qua user`, `reply` là nguyên câu xác nhận và `at` là giờ ISO 8601 kèm múi giờ, ví dụ `2026-12-07T15:00:00+07:00`. Nếu câu trả lời mơ hồ, đọc lại bảng và hỏi xác nhận rõ.

Trước khi mở rộng hướng tìm, xác minh phí và quyền giới thiệu với user. Truyền `engagement.fee_confirmed` hoặc `engagement.submission_rights_confirmed` là `true` chỉ khi điều khoản tương ứng đã được xác nhận riêng. Skill trả `engagement_reminder` cho điều còn thiếu. Chốt bảng công việc và chốt thỏa thuận dịch vụ là hai quyết định.

