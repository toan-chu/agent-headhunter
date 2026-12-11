# AH-24-ket-noi-agent

Người làm Codex phụ tích hợp · Nhánh AH-24-ket-noi-agent

## Đề bài

> Làm theo PROJECT.md -> cải tổ lại hết cái repo này.
>
> Harness headhunter này dùng để user khác cắm thẳng codex/or any agents vào để chạy và tự hành như 1 headhunter. Cậu chủ động research thêm để hoàn thiện nhé.
>
> xóa hết các folder thừa và làm lun ngay full đi.

Chỉ sửa engine/mcp_server.py, engine/bootstrap.py, requirements-mcp.txt và tests/test_agent_integration.py. Điều phối sinh ARSENAL.md và cập nhật README sau. Dùng SDK MCP Python chính thức, tra phiên bản ổn định hiện hành trước khi cài, cài trong thư mục tạm hoặc môi trường cục bộ, không hệ thống. Tạo MCP stdio chạy bằng python -B -m engine.mcp_server từ repo, workspace rễ do cấu hình server và không do từng lời gọi. Expose list_skills dùng engine.skill_catalog.discover_skills(root), start_case/status/step/review/revise chuyển tiếp vào engine.case.dispatch(root, action, data). Nhận dict data có schema tối thiểu, giới hạn action trong server. Không expose approve, shell, tuỳ ý file hay rễ workspace và không truyền reply xác nhận thay người dùng. Bắt lỗi nghiệp vụ, tránh đưa nội dung riêng hoặc traceback không cần thiết ra phản hồi. Không bắt buộc dùng MCP để vận hành.

Bootstrap python -B -m engine.bootstrap hỗ trợ codex, claude hoặc cả hai, tạo bộ khám phá tại .agents/skills hoặc .claude/skills từ thư mục skills/ đã chuẩn. Sao chép chỉ SKILL.md và references/assets nếu có; script chạy từ rễ repo theo hướng dẫn của skill. Tách trong bootstrap công cụ cấp dự án và hướng dẫn cấu hình MCP theo tài liệu chính thức. Không sửa cấu hình cá nhân toàn máy. Cài lại giữ nội dung ngoài danh sách do bootstrap quản lý. Không tự ghi đè tệp người dùng đã sửa; báo cách xử lý rõ. Đường dẫn Windows có dấu cách phải hoạt động. Có thể kiểm bằng fixture chuẩn với import engine.case/skill_catalog chậm hoặc mock vì hai file đó đang làm. Test cuối sau ráp dùng client MCP thật qua stdio và khám phá skill. Ghi lệnh cấu hình thực và kết quả. Chỉ commit cục bộ, không push.

## Phép thử

Bootstrap chạy lặp, không phá skill người dùng và đặt đúng thư mục. Client MCP thật khám phá được các tool và trả kết quả có cấu trúc; không tìm thấy công cụ duyệt hay shell.

## Việc cần làm

- [ ] Triển khai theo giao diện đã chốt.
- [ ] Chạy phép thử phù hợp và ghi kết quả.

## Báo cáo

Đang thực hiện.

## Soát

**CHƯA ĐO ĐƯỢC** trước khi triển khai.
