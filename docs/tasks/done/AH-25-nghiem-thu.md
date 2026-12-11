# AH-25-nghiem-thu

Người làm Codex phụ CI, Codex điều phối nghiệm thu · Nhánh AH-25-nghiem-thu

## Đề bài

> Làm theo PROJECT.md -> cải tổ lại hết cái repo này.
>
> Harness headhunter này dùng để user khác cắm thẳng codex/or any agents vào để chạy và tự hành như 1 headhunter. Cậu chủ động research thêm để hoàn thiện nhé.
>
> xóa hết các folder thừa và làm lun ngay full đi.

Phần độc lập của agent phụ chỉ sửa .github/workflows/, requirements-dev.txt, pyproject.toml và công cụ hook/lệnh quét bí mật nếu cần. Không sửa mã runtime, README hoặc .gitignore; nhắn điều phối khi cần thay. CI trên PR và nhánh chính, Python từ 3.11 với cửa sổ Windows và Linux hợp lý. Test python -B -m tests.run, kiểm python -B -m engine.build_arsenal --check, Ruff lint và mypy theo hệ sinh thái. Kiểm kiểu có phạm vi phù hợp mã mới và các module đã có annotation, để tránh sửa ngoài phạm vi; điều phối sẽ bổ sung loại trừ mẫu nếu có căn cứ. CI có thể cài requirements-mcp.txt để kiểm qua giao thức thật bằng test sau ráp. Thiết lập quét bí mật cho thay đổi trước commit và trên CI với lệnh dùng được ở Windows và Linux. Không cài toàn máy. Không đổi config Git dùng chung, rules nhánh remote hay push. Kiểm versions chính thức và ghi commit cục bộ. Trong worktree riêng các đường dẫn runtime mới có thể chưa tồn tại, kiểm cấu hình cần thiết và báo rõ phần phải kiểm sau ráp.

Điều phối sau đó tự chạy toàn bộ, chạy demo, kiểm với client thật trong khả năng của máy và ghi số đếm thực vào README. Thử làm đỏ một điều kiện duyệt trên bản thử độc lập và dọn. Cập nhật quyết định kiến trúc và tiến độ.

## Phép thử

CI có các bước test, lint, kiểm kiểu và quét bí mật. Trên bản sao sạch chạy được toàn bộ ca mẫu. Nháp mới không lọt duyệt bằng xác nhận cũ.

## Việc cần làm

- [x] Triển khai theo giao diện đã chốt.
- [x] Chạy phép thử cục bộ và ghi kết quả.

## Báo cáo

Windows, Python 3.14.4, bản sao Git sạch của 839251d.

~~~text
> python -B -m tests.run
----------------------------------------------------------------------
Ran 79 tests in 14.057s

OK

> python -B -m engine.build_arsenal --check
ARSENAL indexes are up to date.

> python -B -m ruff check engine skills tests
All checks passed!

> python -B -m mypy
Success: no issues found in 22 source files

> python -B -m pre_commit run gitleaks-history --hook-stage manual
Scan Git history for secrets.............................................Passed

> python -B -m engine.bootstrap both
codex · 17 tệp cập nhật, 0 tệp cũ đã gỡ
claude · 17 tệp cập nhật, 0 tệp cũ đã gỡ

PASS: clean clone -> real MCP -> new session -> criteria approval -> evidence drafts -> stale version blocked -> validated output -> CLI status.
PASS: clean checkout kept Git clean and temporary checkout was removed.
~~~

Khi bỏ kiểm dấu vân tay của nội dung nháp trong một bản xuất tạm, test sửa nháp sau khi trình báo thiếu lỗi kỳ vọng. Sau khi phục hồi, chạy lại đúng test đó đạt. Lệnh thử portal LinkedIn dừng với hướng dẫn tìm thủ công và không mở trình duyệt.


## Soát

**CHƯA ĐO ĐƯỢC** trước khi triển khai.

### Soát khi ráp · 2026-12-11

**ĐẠT** trong phạm vi đã chạy. ĐẠT các phép thử cục bộ, kịch bản MCP, gửi kết quả và dọn bản sao. CHƯA ĐO ĐƯỢC GitHub Actions từ xa, giao diện biểu mẫu trong ứng dụng thật, và thao tác với tài khoản portal đã đăng nhập. Codex CLI chạy được qua MCP, nhưng trình thực thi shell của Codex trong bài thử riêng nhận approval request failed ở cả hai lần. Python CLI chạy độc lập và đọc được cùng ca đã duyệt.
