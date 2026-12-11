# AH-23-dieu-phoi-ca-tuyen

Người làm Codex điều phối · Nhánh AH-23-dieu-phoi-ca-tuyen

## Đề bài

> Làm theo PROJECT.md -> cải tổ lại hết cái repo này.
>
> Harness headhunter này dùng để user khác cắm thẳng codex/or any agents vào để chạy và tự hành như 1 headhunter. Cậu chủ động research thêm để hoàn thiện nhé.
>
> xóa hết các folder thừa và làm lun ngay full đi.

Viết skill headhunt-case và engine.case.dispatch(root: Path, action: str, data: dict) -> dict. Các action start, status, step, review, revise dùng từ MCP và CLI. Action approve dùng từ CLI xác nhận của người dùng. Data chứa run trong mọi action trừ start; step đọc step và chỉ cung cấp mô tả lệnh nghiệp vụ đã giới hạn. CLI python -B -m engine.case nhận JSON UTF-8. Trả status ok, needs_input, needs_review, blocked cùng run, kết quả và việc tiếp. Chuẩn bị demo offline. Lưu kết luận và phiên bản tiêu chí theo ca. Tạo nháp và điều phối skill hiện có. Chặn truy cập nguồn ngoài phạm vi; nguồn nhạy cảm yêu cầu xác nhận bằng người dùng. Chỉnh README và AGENTS cho lối dùng mới.

## Phép thử

Ca giả từ JD đến duyệt có báo cáo tiêu chí, bằng chứng từ hồ sơ giả, bước tiếp theo và nháp tiếp cận. Mở lại phiên tiếp tục đúng ca. Từ chối nguồn ngoài phạm vi.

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

**ĐẠT** trong phạm vi đã chạy. Bản sao sạch mở ca từ JD, tiếp tục ca từ mã, đọc hồ sơ có bằng chứng, nêu trường hợp thiếu hoặc mâu thuẫn, sửa danh sách và chỉ xuất đúng lượt. Thử sửa file sau trình bị chặn. Giữ một báo cáo checklist tiến độ và câu hỏi xác minh cho người dùng.
