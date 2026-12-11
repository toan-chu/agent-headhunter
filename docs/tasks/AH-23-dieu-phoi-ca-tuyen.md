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

- [ ] Triển khai theo giao diện đã chốt.
- [ ] Chạy phép thử phù hợp và ghi kết quả.

## Báo cáo

Đang thực hiện.

## Soát

**CHƯA ĐO ĐƯỢC** trước khi triển khai.
