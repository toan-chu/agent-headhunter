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

- [ ] Triển khai theo giao diện đã chốt.
- [ ] Chạy phép thử phù hợp và ghi kết quả.

## Báo cáo

Đang thực hiện.

## Soát

**CHƯA ĐO ĐƯỢC** trước khi triển khai.
