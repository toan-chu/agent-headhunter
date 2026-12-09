Cập nhật: 2026-12-09 09:22 ICT (UTC+07:00) - bởi claude

## Việc đang mở

AH-19 - người làm claude - chờ-soát - vòng 1/2

## Hôm qua

claude chạy thử phiên đầu trong bản thử riêng trên Windows thật (AH-19). Tìm được 5 lỗi: lời xác nhận thường ngày bị từ chối, PowerShell 5.1 lưu chữ mất dấu mà không báo, lỗi tiếng Việt không đọc được, JD dán vào dạng `.md` không tới `jd-intake`, và `teach` không lưu nguyên văn lời user.
Đã sửa cả 5 lỗi kèm phép thử biết đỏ. Hiện có 61/61 phép thử đạt trên Python 3.14.2. Bản thử đã xoá, repo không còn file bị git bỏ qua.
Thay đổi AH-19 đã commit trên máy, chưa push. GitHub vẫn ở `22cf5ed`.
AH-15 đến AH-18 đã đóng-đạt và đã commit trong `22cf5ed`.

## Vừa đóng

AH-15 - đóng-đạt - 2026-12-08
AH-16 - đóng-đạt - 2026-12-08
AH-17 - đóng-đạt - 2026-12-08
AH-18 - đóng-đạt - 2026-12-08
AH-13 - đóng-đạt - 2026-12-07
AH-14 - đóng-đạt - 2026-12-07
AH-01 - đóng-huỷ - 2026-12-07
AH-12 - đóng-huỷ - 2026-12-07
AH-02 đến AH-11 - đóng-đạt - 2026-12-07

## Đang treo, cần user

Câu hỏi kỳ vọng: AGENTS và skill đang cố định cách xưng "chị dạy em", trong khi user có thể là anh. Agent nên hỏi cách xưng hô ở phiên đầu, hay giữ "chị/em" cho mọi người?

## Bẫy đã biết

Windows PowerShell 5.1 gửi dữ liệu vào Python bằng ASCII. Đặt `$OutputEncoding = [System.Text.UTF8Encoding]::new($false)` hoặc dùng `pwsh`. Engine đã chặn dữ liệu mất dấu.
Phép thử dòng lệnh phải bỏ PYTHONIOENCODING và PYTHONUTF8, nếu không lỗi mã hoá của Windows bị che.
Khi truyền danh sách đường dẫn vào Git, dùng byte và NUL để tránh đổi xuống dòng trên Windows.
Phép thử offline dùng trình duyệt giả, chưa đo kết nối Chrome đang đăng nhập, chat lần đầu trong Codex thật hoặc macOS.
Trình đọc DOC, MSG và OCR cần công cụ tùy chọn. Hướng dẫn cài xuất hiện khi máy thiếu công cụ.

## Báo lỗi giả

Tháng này: 0 lần
