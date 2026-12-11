# AH-22-luu-va-tiep-tuc-ca

Người làm Codex phụ lưu trữ · Nhánh AH-22-luu-va-tiep-tuc-ca

## Đề bài

> Làm theo PROJECT.md -> cải tổ lại hết cái repo này.
>
> Harness headhunter này dùng để user khác cắm thẳng codex/or any agents vào để chạy và tự hành như 1 headhunter. Cậu chủ động research thêm để hoàn thiện nhé.
>
> xóa hết các folder thừa và làm lun ngay full đi.

Làm sau AH-21. Mở ca mới trong runs/, tiếp tục được từ run/ cũ. Cố định số lượt trong duyệt và giữ quy trình công cụ cục bộ có sẵn. Thêm khóa ghi, lặp lại có an toàn và công cụ quản lý vị trí dữ liệu trong phạm vi ca. Quản lý memory theo chủ đề và mục lục. Bảo toàn dữ liệu người dùng. Hợp đồng bên ngoài là engine.run_log.command(root, action, data), engine.run_skill.run_skill(root, name, payload). Chốt giao diện với AH-23 trước khi viết.

## Phép thử

Ca cũ và mới đọc lại được. Duyệt sai lượt báo lỗi. Dạy lại không tạo giá trị hiện hành trùng. Dữ liệu thử bị Git bỏ qua.

## Việc cần làm

- [x] Triển khai theo giao diện đã chốt.
- [x] Chạy phép thử phù hợp và ghi kết quả.

## Báo cáo

Ca mới tạo tại `runs/` và giữ đường dẫn cũ `run/` cho ca đã có. Trạng thái ca mới có phiên bản, còn giao diện trả mã, lượt và đường dẫn tuyệt đối như cũ. `data_paths` liệt kê nơi lưu từ mã ca. Lượt nháp được kiểm trong cùng khóa ghi khi người gọi truyền `expected_round`. Duyệt đang xuất có thể thử lại đúng lượt. `request_id` giúp thử lại một lần chạy skill đã thành công mà tái sử dụng kết quả và file nháp. Lỗi đọc đầu vào khi tạo ca không để lại ca dở.

Dạy lại một bước hoặc trường hồ sơ thay giá trị hiện hành và đánh dấu giá trị trước đó để giữ dấu vết. Chủ đề được ghi theo đúng nguồn xác nhận và có một mục liên kết trong bộ nhớ. File trong `memory/source/` do người dùng cung cấp được giữ nguyên. Ca mới, ca cũ và dữ liệu cá nhân vẫn nằm ngoài danh sách Git theo dõi.

~~~text
> py -3.14 -B -m tests.run
----------------------------------------------------------------------
Ran 67 tests in 6.829s

OK
> py -3.14 -B -m engine.build_arsenal --check
ARSENAL indexes are up to date.
> git diff --cached --check
> (thử bỏ phép so lượt trên bản xuất tạm)
PASS: removing the round guard makes the review test fail
~~~

Phép thử Windows đã đạt. Bản sao tạm đã dọn. Người gọi cũ có thể tiếp tục dùng `approve` không kèm số lượt. Luồng điều phối mới cần truyền số lượt cho các thao tác nháp, xem, sửa hoặc duyệt.

## Soát

**CHƯA ĐO ĐƯỢC** trước khi triển khai.

### Soát khi ráp · 2026-12-11

**ĐẠT** trong phạm vi đã chạy. AH-22 đã chạy 67/67 riêng. Ca mới và adapter cho run/ cũ nằm trong bộ 79 phép thử. Luồng nghiệm thu đã chặn xác nhận cũ khi đổi lượt. Thư mục run/ rời checkout và Git vẫn bỏ qua dữ liệu cũ.
