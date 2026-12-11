# AH-21-chuan-hoa-skill

Người làm Codex phụ chuẩn hóa công cụ · Nhánh AH-21-chuan-hoa-skill

## Đề bài

> Làm theo PROJECT.md -> cải tổ lại hết cái repo này.
>
> Harness headhunter này dùng để user khác cắm thẳng codex/or any agents vào để chạy và tự hành như 1 headhunter. Cậu chủ động research thêm để hoàn thiện nhé.
>
> xóa hết các folder thừa và làm lun ngay full đi.

Chuyển shared/engine sang engine/, shared/tests sang tests/, và từng skills/<tên>/engine sang scripts/. Đổi skill.md thành SKILL.md qua tên trung gian để Git trên Windows nhận chữ hoa. Thêm metadata chuẩn Agent Skills và giữ mô tả đầu vào, đầu ra, điểm dừng. Bỏ manifest.json riêng của skill sau khi đưa các hợp đồng hữu dụng vào SKILL.md. Giữ manifest của gói community.

Tạo engine/skill_catalog.py với discover_skills(root: Path) -> list[dict[str, str]], mỗi mục có name và description lấy từ SKILL.md. Không cần phụ thuộc ngoài cho metadata giới hạn của repo. Chỉnh run_skill để kiểm entry script theo danh mục, không dùng bảng tên skill ở run_log để quyết định skill có được chạy. Chỉ skill hiện có script thì mới được gọi như công cụ; SKILL.md điều phối sau này có thể chỉ gồm hướng dẫn. Duy trì các skill hiện tại và cập nhật đường dẫn Python, test, hướng dẫn vận hành, mục lục sinh tự động. Bổ sung __init__.py khi có ích cho import và test.

Cập nhật trial sang runs/_trials/ và sửa .gitignore, fixture tương ứng. Giữ dữ liệu thật ở run/ cũ được bỏ qua. Không đổi nơi tạo ca thật hay logic nghiệp vụ trong phần này. Dọn .gitkeep thừa ở thư mục đã có tệp. Đưa tài liệu REF-headhunt-process vào skills/headhunt-case/references/; điều phối sẽ thêm SKILL.md cùng thư mục này. Giữ README và AGENTS đổi đường dẫn cần thiết là đủ, điều phối sẽ viết quy trình mới sau khi ráp.

Chạy python -B -m tests.run, python -B -m engine.build_arsenal --check và git diff --check. Trả commit cục bộ. Không push.

## Phép thử

Toàn bộ 61 phép thử mốc chạy dưới đường dẫn mới. Từng skill có tên đúng và siêu dữ liệu khám phá được. Trial không chép dữ liệu thật.

## Việc cần làm

- [ ] Triển khai theo giao diện đã chốt.
- [ ] Chạy phép thử phù hợp và ghi kết quả.

## Báo cáo

Đang thực hiện.

## Soát

**CHƯA ĐO ĐƯỢC** trước khi triển khai.
