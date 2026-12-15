# AH-26 · Dùng chung hướng dẫn sàng lọc

Người làm Codex · Nhánh AH-26-dung-chung-huong-dan-sang-loc

## Đề bài

> Làm cái ưu tiên trước đi cậu. Cho luồng tạo danh sách dùng chung hướng dẫn sàng lọc đã xác nhận với skill sàng lọc riêng, rồi chạy lại ca StockFlow để kiểm.
>
> Thử xem.

Đọc chung ghi chú sàng lọc hiện hành đã xác nhận qua lớp trí nhớ. Dùng từ đã học để tìm bằng chứng trong CV ở cả hai luồng. Giữ bảng tiêu chí đã duyệt và vòng duyệt hiện tại.

## Phép thử

Dùng CV giả ghi người dự tuyển từng vận hành StockFlow và ghi chú đã xác nhận rằng StockFlow là dấu hiệu của kinh nghiệm WMS. Hai luồng cùng phải dẫn câu trong CV làm bằng chứng. Thêm ghi chú agent tự suy ra cho tiêu chí an toàn và kiểm tra kết quả tiêu chí đó vẫn thiếu bằng chứng.

## Việc cần làm

- [x] Tạo phép thử tái hiện ca StockFlow và xác nhận phép thử báo đỏ trước khi sửa.
- [x] Cho cả hai luồng sử dụng cùng nguồn hướng dẫn sàng lọc đã xác nhận.
- [x] Chạy lại ca và kiểm tra bộ test của repo.

## Báo cáo

Trước khi sửa, phép thử StockFlow nhận Còn thiếu ở tiêu chí WMS của danh sách. Sau khi sửa, skill sàng lọc trả Đạt và danh sách trả Có bằng chứng. Cả hai lấy cùng câu về StockFlow từ CV giả. Tiêu chí an toàn vẫn thiếu bằng chứng vì ghi chú của nó do agent tự suy ra.

~~~text
> py -3.14 -X utf8 -B -m unittest discover -s skills/headhunt-case/tests -k stockflow -v
Trước khi sửa: FAILED (failures=1)

> py -3.14 -X utf8 -B -m unittest discover -s skills/headhunt-case/tests -v
Ran 7 tests in 0.581s
OK

> py -3.14 -X utf8 -B -m unittest discover -s skills/candidate-match/tests -v
Ran 8 tests in 0.251s
OK

> python -B -m tests.run
----------------------------------------------------------------------
Ran 80 tests in 9.667s

OK

> python -B -m engine.build_arsenal --check
ARSENAL indexes are up to date.

> python -B -m ruff check engine skills tests --no-cache
All checks passed!

> python -B -m mypy
Success: no issues found in 22 source files
~~~

## Soát

**ĐẠT** trên Windows với Python 3.14.4. Đã kiểm trước và sau qua điểm vào bình thường của cả hai luồng.
