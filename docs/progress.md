# Tiến độ

Cập nhật 2026-12-15 · Codex

## Vừa xong

- AH-26. Luồng tạo danh sách dùng hướng dẫn sàng lọc đã xác nhận giống skill sàng lọc riêng. Ca StockFlow và bộ 80 phép thử đã đạt trên Windows. [Bằng chứng](tasks/done/AH-26-dung-chung-huong-dan-sang-loc.md).
- V0.2.0 đã gộp vào main qua pull request #1. Chuyển PROJECT.md vào AGENTS.md, dọn handoff/ và shared/, giữ khả năng mở ca ở run/ cũ.
- 12 skill chuẩn. Bộ chạy chung nhận ca, lưu trạng thái, đối chiếu bằng chứng, chờ duyệt và theo dõi tiến độ. Cài được skill discovery cho Codex và Claude Code.
- Bản sao sạch Windows đạt 79 phép thử, lint, kiểm kiểu và quét bí mật. Codex CLI thật đã mở ca qua MCP. Client MCP chuẩn đã thử cả ca tới xuất kết quả.
- Bằng chứng ở [AH-25](tasks/done/AH-25-nghiem-thu.md). Tất cả phiếu triển khai nằm trong [tasks/done](tasks/done/).

## Chưa đo

- Máy không có phiên Claude Code để thử thật. Chưa kiểm biểu mẫu trong ứng dụng và portal có tài khoản thật.
- Codex CLI trên Windows mở ca qua MCP nhưng lối gọi shell từ Codex ở phiên thử không tương tác bị chặn ở quyền thực thi. Python CLI chạy độc lập.

## Bẫy đã biết

- PowerShell 5.1 cần $OutputEncoding UTF-8 để truyền JSON. Nếu python mở Microsoft Store, dùng py -3.14 đang có trên máy.
- Tạo ca thật dùng runs/. Thư mục run/ cũ chỉ cần giữ khi có ca cũ. Các thư mục runtime bị Git bỏ qua.
