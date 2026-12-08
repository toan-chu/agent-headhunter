Mã: AH-16
Mạch: AH - agent-headhunter
Nối tiếp: AH-15
Người làm: codex
Người soát: claude
Trạng thái: chờ-soát
Vòng: 1/2

## ĐỀ BÀI

Kỳ vọng của user:

"user -> tải codex -> nhúng vào harness -> agent awake -> yêu cầu dạy nghề headhunt -> dạy xong -> hỏi nơi đặt JD, hoặc cần làm gì -> nếu user ném vào chat -> thì bỏ vào input -> run -> trace -> user ok -> ra output, user ko duyệt -> hỏi ngược user nên làm gì -> đổi run -> update trace -> đợi duyệt (loop).
IF chưa có memory, Agent phải đề xuất ngay lần đầu. Nếu đã có, thì làm, bước chưa đc dạy hỏi -> cập nhật.
Nói chung là cần viết ra hết những gì 1 trợ lý headhunt có thể cung cấp cho user. Chúng ta chỉ đang bị giới hạn bởi chính trí tưởng tượng của ta."

Mục tiêu: Lưu từng việc vào run riêng, duyệt đúng lượt và chỉ học bài học đã xác nhận.

Ngoài phạm vi: Dùng dữ liệu hoặc trang tuyển dụng thật trong phép thử.

Kế thừa: Tiếp AH-15.

Kịch bản test: Chạy hai lượt offline, từ chối lượt đầu, chấp nhận lượt sau, xác nhận bài học và kiểm Git ignore.

## TODO

- [x] Tạo run với đầu vào, nháp, trace, duyệt và xác nhận bài học.
- [x] Nối các skill vận hành vào run và cập nhật cấu trúc repo.
- [x] Kiểm thử hai lượt và dữ liệu riêng.

## AUDIT

Báo cáo của người làm:

Run riêng lưu đầu vào, nháp theo lượt, trace có múi giờ, bản đã duyệt và bài học đã xác nhận. Cả mười skill vận hành nhận mã run qua một cửa vào. Bản thử có run riêng. Hệ thống kiểm đã thấy đúng lượt 2, phản hồi nguyên văn, bài học có liên kết trace và dữ liệu private bị Git bỏ qua.

~~~text
python -B -m shared.tests.run -v
Ran 48 tests in 3.204s
OK
python -B -m shared.engine.build_arsenal --check
ARSENAL indexes are up to date.
git diff --check
(không có lỗi)
~~~

[RUNTIME UNVERIFIED] Chưa chứng thực vòng chat tự nhiên trên máy chị user.

Giả định kỹ thuật:

[GIẢ ĐỊNH KỸ THUẬT] Các skill nhận trường run qua cửa vào chung. Những lời gọi cũ dùng trực tiếp giữ hành vi cũ.
Vì sao chọn: Thay đổi luồng làm việc trong chat mà vẫn đọc được hồ sơ và kịch bản đã có.
Sai thì làm lại: Chuyển các lời gọi trực tiếp sang một run bắt buộc và cập nhật phép thử tích hợp.

-- codex - 2026-12-08 09:30 ICT (UTC+07:00)

Soát:

Kết quả:

## HISTORY

### 2026-12-08

Chạy 48 phép thử offline trên Windows.

-- codex - 2026-12-08 09:30 ICT (UTC+07:00)
