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

- [x] Triển khai theo giao diện đã chốt.
- [x] Chạy phép thử phù hợp và ghi kết quả.

## Báo cáo

Đã gom mã dùng chung vào engine/, phép thử chung vào tests/ và mã riêng vào scripts/ của từng skill. 11 skill hiện có dùng SKILL.md làm nguồn mô tả. Mô tả thuận tiện cho danh mục cục bộ được đặt trên một dòng; mô tả có dấu được mã hóa UTF-8. Danh mục không cần đọc tài liệu còn lại của skill hoặc chạy mã. Skill học nghề tiếp tục cập nhật memory trực tiếp khi ca đang chờ học. Lệnh tạo bản thử chuyển vào runs/_trials/ và vẫn bỏ qua dữ liệu người dùng cũ. Git tiếp tục bỏ qua run/ để phần lưu trữ có thể đọc ca cũ.

~~~text
> py -3.14 -B -m tests.run
----------------------------------------------------------------------
Ran 62 tests in 14.190s

OK
> py -3.14 -B -m engine.build_arsenal --check
ARSENAL indexes are up to date.
> git diff --cached --check
> (kiểm đổi sai tên skill trong bản xuất tạm)
PASS: changing a skill name makes the scaffold check fail
~~~

Đã kiểm trên Windows với Python 3.14. Chờ kiểm môi trường Linux sau khi ráp CI. [Agent Skills](https://agentskills.io/specification)

## Soát

**CHƯA ĐO ĐƯỢC** trước khi triển khai.

### Soát khi ráp · 2026-12-11

**ĐẠT** trong phạm vi đã chạy. AH-21 đã chạy 62/62 riêng. Khi ráp, danh mục có 12 skill gồm skill điều hành ca. Mở bằng Codex và tạo startup cho Claude Code đã được đối chiếu trên bản sao sạch.
