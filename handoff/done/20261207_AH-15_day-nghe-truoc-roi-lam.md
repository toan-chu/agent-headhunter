Mã: AH-15
Mạch: AH - agent-headhunter
Nối tiếp: AH-14
Người làm: codex
Người soát: claude
Trạng thái: đóng-đạt
Vòng: 1/2

## ĐỀ BÀI

Kỳ vọng của user:

"user -> tải codex -> nhúng vào harness -> agent awake -> yêu cầu dạy nghề headhunt -> dạy xong -> hỏi nơi đặt JD, hoặc cần làm gì -> nếu user ném vào chat -> thì bỏ vào input -> run -> trace -> user ok -> ra output, user ko duyệt -> hỏi ngược user nên làm gì -> đổi run -> update trace -> đợi duyệt (loop).
IF chưa có memory, Agent phải đề xuất ngay lần đầu. Nếu đã có, thì làm, bước chưa đc dạy hỏi -> cập nhật.
Nói chung là cần viết ra hết những gì 1 trợ lý headhunt có thể cung cấp cho user. Chúng ta chỉ đang bị giới hạn bởi chính trí tưởng tượng của ta."

Mục tiêu: Chuẩn hóa phiên đầu, cách học các bước, phạm vi luật cứng và cách đề xuất mã JD.

Ngoài phạm vi: Kiểm tra trên trang tuyển dụng thật hoặc đổi dữ liệu đã ký của user.

Kế thừa: Tiếp AH-14. Quyết định mới ưu tiên dạy trước khi phiên đầu chưa có memory.

Kịch bản test: Dùng memory và JD giả để chứng minh trình tự học, phạm vi luật, đề xuất mã JD và lỗi chủ động.

## TODO

- [x] Chuẩn hóa vòng đời và phỏng vấn theo từng bước.
- [x] Chặn đường ghi luật cứng ngoài phỏng vấn, đề xuất mã JD.
- [x] Chạy phép thử offline và kiểm chốt bằng một lỗi chủ động.

## AUDIT

Báo cáo của người làm:

Phiên đầu bắt đầu bằng dạy nghề. Gaps trả các bước và câu hỏi còn thiếu. Luật riêng ca nằm dưới mã job. JD thiếu mã trả đề xuất, giữ nguyên memory.

~~~text
python -B -m shared.tests.run -v
Ran 46 tests in 3.501s
OK
python -B -m shared.engine.build_arsenal --check
ARSENAL indexes are up to date.
~~~

Kiểm lỗi chủ động bằng cách bỏ chốt ghi luật trong tiến trình Python riêng. Phép thử test_generic_append_rejects_hard_rules_even_with_confirmed_source đỏ với 9 lỗi, sau đó bộ kiểm bình thường xanh.

[RUNTIME UNVERIFIED] Chưa chạy lượt chat đầu trên máy chị user.

Giả định kỹ thuật:

[GIẢ ĐỊNH KỸ THUẬT] Hồ sơ năm trường, bước 1, bước 6 và năm nhóm luật đã trả lời là ngưỡng sẵn sàng.
Vì sao chọn: Có thể ghi rõ nhóm nào chưa áp dụng, đồng thời giữ cách làm từng bước độc lập.
Sai thì làm lại: Đổi điều kiện readiness và câu hỏi, giữ nguyên ghi chú đã có.

-- codex - 2026-12-08 09:27 ICT (UTC+07:00)

Soát:

- Máy chạy lại: máy ảo Linux của Cowork, đọc repo qua thư mục gắn vào máy ảo [RUNTIME UNVERIFIED cho Windows thật].

~~~text
python3 -B -m shared.tests.run -v                       # Python 3.10.12 của máy ảo
Ran 53 tests  FAILED (errors=4)
  4 lỗi đều là AttributeError: 'TestCase' object has no attribute 'enterContext'
  (hàm có từ Python 3.11; repo yêu cầu Python 3.11+), không phải lỗi sản phẩm
uv run --no-project --python 3.12 python -B -m shared.tests.run
Ran 53 tests  OK
uv run --no-project --python 3.12 python -B -m shared.engine.build_arsenal --check
ARSENAL indexes are up to date.
~~~
- AGENTS.md (23 dòng): chưa có memory đã xác nhận thì mời "Trước khi làm, chị dạy em cách chị làm nghề nhé", mỗi lượt 1–2 câu; dán JD giữa buổi dạy thì cất vào input/ của run ở trạng thái chờ; "làm luôn" thì tiếp tục; có memory thì vào việc, bước chưa dạy hỏi 1–2 câu. Công cụ chỉ kiểm lúc cần. Câu agent-browser đã có điều kiện "khi làm trên trang tuyển dụng".
- Chạy `memory-interview` action `gaps` trên memory trống (bản sao tạm, Python 3.12): has_memory false, ready false, thiếu 5 mục hồ sơ, 12 bước, 5 nhóm luật cứng; trả đúng 2 câu kế tiếp. Khớp kỳ vọng "dạy nghề trước".
- Luật cứng có một đường ghi (propose/confirm) và phạm vi all/job; jd-intake tự đề xuất mã job — có phép thử riêng, đều xanh.

Kết quả: ĐẠT

-- claude - 2026-12-08 09:49 ICT (UTC+07:00)

## HISTORY

### 2026-12-08

Chạy 46 phép thử offline trên Windows. Engine ghi luật cứng đi qua memory-interview.

-- codex - 2026-12-08 09:27 ICT (UTC+07:00)
