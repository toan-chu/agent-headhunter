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

- [x] Triển khai theo giao diện đã chốt.
- [x] Chạy phép thử phù hợp và ghi kết quả.

## Báo cáo

MCP stdio với SDK Python chính thức 2.3.0 phục vụ sáu tool giới hạn theo thao tác ca. Bootstrap tạo thư mục khám phá trong dự án, bảo toàn tệp người dùng chỉnh và tệp thuộc skill khác. Cấu hình MCP được in riêng để người dùng đặt trong chính dự án theo ứng dụng đã chọn.

Khi đã ráp mã, dùng:
- `python -B -m engine.bootstrap codex` hoặc `python -B -m engine.bootstrap claude` để cài các tệp khám phá.
- `python -m pip install -r requirements-mcp.txt` trong môi trường ảo của dự án để bật MCP.
- `python -B -m engine.bootstrap codex --mcp-config` để in đoạn cấu hình cho `.codex/config.toml` của dự án đã tin cậy. Đổi đối số thành `claude` để in JSON cho `.mcp.json`.
- `python -B -m unittest discover -s tests -p test_agent_integration.py` để kiểm phần tích hợp trên dây với SDK đã cài.

Đã chạy trên Python 3.14.4 trong bản sao tạm có module danh mục skill và một ca giả, với MCP client và server thật qua stdio:

~~~text
.....
----------------------------------------------------------------------
Ran 5 tests in 4.460s

OK
Mutation check: disabling the restricted-payload guard caused exactly one test failure.
~~~

Định dạng cấu hình lấy từ [Codex MCP](https://learn.chatgpt.com/docs/extend/mcp?surface=cli) và [Claude Code MCP](https://code.claude.com/docs/en/mcp). Phiên bản gói xác minh qua [PyPI](https://pypi.org/project/mcp/).

## Bổ sung xác nhận trong ứng dụng

- [x] Công cụ `request_case_approval` nhận mã ca, loại cần duyệt và số phiên bản. Lấy nguyên văn lời duyệt từ biểu mẫu do ứng dụng MCP trình cho người dùng.
- [x] Kiểm phiên bản trước khi hỏi và sau khi nhận phản hồi. Engine kiểm lại dưới khóa ghi trước khi duyệt. Khi ứng dụng thiếu hỗ trợ, trả lệnh terminal để người dùng tự xác nhận.
- [x] Kiểm client SDK thật qua stdio ở cả giao thức cũ và bản 2026-07-28. Trường hợp cũ, thay đổi giữa lúc chờ, từ chối, đóng hoặc để trống đều giữ nguyên trạng thái. Ca giả chạy được với engine nghiệp vụ thật qua lần duyệt tiêu chí và lần duyệt danh sách.

Dùng môi trường kiểm thử có MCP SDK 2.3.0. Ruff và mypy kiểm file MCP đạt. Lệnh test đích `python -B -m unittest discover -s tests -p test_agent_integration.py` cho kết quả sau.

~~~text
......
----------------------------------------------------------------------
Ran 6 tests in 8.254s

OK
Mutation check: disabling the criteria version guard failed both stale-version subtests.
~~~

Ứng dụng cần cho phép MCP hiện lời mời xác nhận. Nếu Codex được cấu hình bằng chính sách duyệt chi tiết, `mcp_elicitations` cần được bật để hiện biểu mẫu. Bootstrap cung cấp kết nối dự án, chính sách của ứng dụng do người dùng hoặc quản trị viên quyết định. [MCP Python SDK](https://py.sdk.modelcontextprotocol.io/handlers/elicitation/) · [Cấu hình Codex](https://learn.chatgpt.com/docs/config-file/config-reference)

## Soát

**ĐẠT** cho bootstrap và chuẩn MCP trên ca giả. Luồng ca nghiệp vụ thật và khám phá trong ứng dụng agent được kiểm sau ráp. Chưa có lệnh Claude Code trên máy thử.

### Soát khi ráp · 2026-12-11

**ĐẠT** trong phạm vi đã chạy. Codex CLI thật đã gọi start_case qua máy chủ MCP, trả đúng mã ca và chờ chốt tiêu chí phiên bản 1. Client SDK qua stdio kiểm được duyệt, từ chối, không có biểu mẫu và duyệt sai phiên bản. Bộ cài đã được kiểm cho cấu hình Claude Code. Máy chưa có CLI Claude Code để mở một phiên Claude thật.
