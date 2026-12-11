# ADR-01 · Agent, bộ chạy và quyền duyệt

## Bối cảnh

Headhunter cần dùng agent quen thuộc, giao ca bằng lời thường và đọc tiếp trạng thái khi mở chat mới. Repo đã có công cụ Python và quy trình duyệt từng lượt trước khi ghi kết quả.

## Quyết định

Giữ Python và lưu ca theo thư mục cục bộ. Agent Skills mô tả cách làm, còn lệnh terminal và máy chủ MCP cục bộ dùng chung bộ chạy. Agent có thể tiếp tục bằng mã ca trong workspace người dùng đã mở. Bộ cài tạo thư mục khám phá skill theo ứng dụng từ một bộ nguồn.

Người dùng chốt đúng phiên bản bảng tiêu chí rồi duyệt đúng lượt shortlist. Lệnh duyệt đọc trực tiếp từ terminal hoặc từ biểu mẫu do client MCP hiển thị. Khi mở lượt duyệt, engine ghi dấu vân tay nội dung. Sửa tệp sau khi trình cần mở lượt mới. Các thao tác liên hệ và quyết định tuyển vẫn do người dùng thực hiện. [Agent Skills](https://agentskills.io/specification) · [MCP Elicitation](https://modelcontextprotocol.io/specification/latest/client/elicitation)

## Phương án đã cân nhắc

Dịch vụ riêng sẽ phải triển khai tài khoản, phân quyền và xử lý dữ liệu trên máy chủ. Bộ chạy cục bộ dùng được với hồ sơ do người dùng chỉ định và giữ đường dùng có sẵn. Tích hợp chỉ bằng hướng dẫn chat sẽ khó khôi phục ca và kiểm lại quyền duyệt. Vì vậy, ca và quyết định chờ được lưu có cấu trúc chung cho terminal và MCP.
