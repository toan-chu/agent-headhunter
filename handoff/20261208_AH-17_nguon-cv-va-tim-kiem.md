Mã: AH-17
Mạch: AH - agent-headhunter
Nối tiếp: AH-16
Người làm: codex
Người soát: claude
Trạng thái: chờ-soát
Vòng: 1/2

## ĐỀ BÀI

Kỳ vọng của user:

"user -> tải codex -> nhúng vào harness -> agent awake -> yêu cầu dạy nghề headhunt -> dạy xong -> hỏi nơi đặt JD, hoặc cần làm gì -> nếu user ném vào chat -> thì bỏ vào input -> run -> trace -> user ok -> ra output, user ko duyệt -> hỏi ngược user nên làm gì -> đổi run -> update trace -> đợi duyệt (loop).
IF chưa có memory, Agent phải đề xuất ngay lần đầu. Nếu đã có, thì làm, bước chưa đc dạy hỏi -> cập nhật.
Nói chung là cần viết ra hết những gì 1 trợ lý headhunt có thể cung cấp cho user. Chúng ta chỉ đang bị giới hạn bởi chính trí tưởng tượng của ta."

Mục tiêu: Tìm theo kho CV cục bộ, trang đã xác nhận hoặc truy vấn Boolean đã duyệt. Bắt buộc giới hạn và dừng khi trang yêu cầu xác minh.

Ngoài phạm vi: Dùng dữ liệu hoặc trang tuyển dụng thật trong phép thử.

Kế thừa: Tiếp AH-16.

Kịch bản test: Dùng kho CV và scorecard giả, dùng trình duyệt và đồng hồ giả để kiểm phê duyệt từng bước, khóa cấm, hạn mức, CAPTCHA, cooldown và lỗi chủ động.

## TODO

- [x] Nối kho CV, trang tuyển dụng đã được xác nhận và tìm kiếm Boolean.
- [x] Giới hạn thao tác, dừng khi gặp xác minh và kiểm recipe bằng trình duyệt giả.
- [x] Chạy phép thử offline và đối chiếu cờ trình duyệt chính thức.

## AUDIT

Báo cáo của người làm:

Kho CV ngoài repo đọc tại chỗ, chấm theo scorecard, gộp kết quả DuckDuckGo và portal theo mã hoặc URL. Kiểm đúng trang, tab, recipe và lời duyệt. Quota tách DuckDuckGo và portal, dừng bắt buộc khi yêu cầu xác minh và giảm tốc 24 giờ.

Đã mở tài liệu chính thức: [CDP và pin tab](https://agent-browser.dev/cdp-mode), [Lệnh tab, snapshot, fill và click](https://agent-browser.dev/commands), [Cấu hình](https://agent-browser.dev/configuration), [Profile bền](https://agent-browser.dev/sessions#persistent-profiles). Liệt kê tab trước để tránh tạo tab rỗng trên lần attach đầu. Sau đó pin đúng target đã chọn.

Giãn thao tác nhằm giảm tải, chờ ngẫu nhiên theo các khoảng trong đề bài. Các thao tác tìm dùng fill một lần. Phần gõ và cuộn mô phỏng người dùng để né phát hiện không được triển khai. CAPTCHA và cảnh báo bất thường đều dừng hẳn phiên, chờ user tự xử lý.

~~~text
python -B -m shared.tests.run -v
Ran 53 tests in 4.248s
OK
python -B -m shared.engine.build_arsenal --check
ARSENAL indexes are up to date.
git diff --check
(không có lỗi)
~~~

Thử lỗi chủ động bằng cách để giờ 07:00 đi qua chốt giờ làm trong một tiến trình riêng. test_office_hours_daily_profile_cap_and_break báo AssertionError: SourcingStopped not raised. Phép thử bình thường xanh.

[RUNTIME UNVERIFIED] Chỉ dùng đồng hồ, trình duyệt và kết quả web giả. Chưa đo Chrome đã đăng nhập, trang tuyển thật, độ ổn định của kết quả DuckDuckGo hay giao diện của từng portal.

Giả định kỹ thuật:

[GIẢ ĐỊNH KỸ THUẬT] Recipe mô tả nút bằng vai trò và nhãn chính xác, hoặc đường dẫn HTTPS trong đúng trang. Engine chỉ chuyển các thao tác nghề được cho phép và lưu bằng chứng về lời duyệt từng bước.
Vì sao chọn: Các trang thay đổi giao diện độc lập. Từ chối khi nút hoặc tab không khớp, tránh truyền lệnh tùy ý sang trình duyệt.
Sai thì làm lại: Học lại recipe của trang đổi giao diện. Thay lớp nhận diện tab khi giao diện dòng lệnh đổi, giữ nguyên các chốt duyệt.

-- codex - 2026-12-08 09:39 ICT (UTC+07:00)

Soát:

Kết quả:

## HISTORY

### 2026-12-08

Chạy 53 phép thử offline trên Windows. Không thao tác trên trang tuyển dụng thật.

-- codex - 2026-12-08 09:39 ICT (UTC+07:00)
