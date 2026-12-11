# AH-20 · Chuyển cấu trúc điều phối

Người làm Codex · Nhánh `AH-20-chuyen-cau-truc` · Hoàn tất

## Đề bài

> D:\\\_toan\\\_build\agent-headhunter
>
> Làm theo PROJECT.md -> cải tổ lại hết cái repo này.
>
> Harness headhunter này dùng để user khác cắm thẳng codex/or any agents vào để chạy và tự hành như 1 headhunter. Cậu chủ động research thêm để hoàn thiện nhé.

Chuyển tài liệu điều phối sang khuôn mới trong `PROJECT.md`. Giữ các lệnh, hướng dẫn vận hành, vị trí dữ liệu, cách người dùng duyệt và kết quả chạy hiện tại để làm mốc cải tổ kế tiếp. Thực hiện thay đổi nghiệp vụ và định dạng runtime theo các phiếu ở [thiết kế](../design.md).

## Phép thử

Trên bản sao sạch, chạy `py -3.14 -B -m shared.tests.run` và kiểm mục lục bằng `py -3.14 -B -m shared.engine.build_arsenal --check`. Tạo trial, mở một ca thử, lưu JD Markdown giả có dấu, gọi `jd-intake`, mở lượt duyệt, thử lời từ chối, rồi dùng lời duyệt rõ. Kiểm rằng thư mục kết quả chỉ xuất hiện sau khi duyệt, nhật ký lưu lời duyệt nguyên văn và thư mục thử được dọn. Tìm các tham chiếu tài liệu cũ đang dùng trước khi bỏ tệp, rồi kiểm lại sau chuyển.

## Việc cần làm

- [x] Kiểm nhánh chính với remote và tạo nhánh riêng.
- [x] Đo mốc test, mục lục công cụ và luồng chạy chính.
- [x] Đọc tài liệu điều phối cũ và lập bảng chuyển.
- [x] Hoàn thiện AGENTS.md, chuyển tài liệu và sửa tham chiếu.
- [x] Chạy lại mốc và soát thay đổi. Bảng chuyển và kết quả ở phiếu này để đưa vào pull request.

| File cũ | Nội dung còn dùng | Chỗ mới |
| --- | --- | --- |
| `PROJECT.md`, `AGENTS.md`, `handoff/RULES.md` | Luật dự án và khởi động phiên vận hành. | `AGENTS.md` theo mẫu mới. Giữ nội dung vận hành của phiên bản hiện tại trong hướng dẫn vận hành, thêm lối đọc theo vai trò. |
| `CLAUDE.md` | Nạp cùng bản hướng dẫn. | `CLAUDE.md` ở gốc. |
| `handoff/STATE.md` | Việc đang mở, điểm còn chờ và bẫy PowerShell, kiểm tra trên máy thật. | `docs/progress.md`. Kết quả lịch sử nằm trong phiếu tương ứng. |
| `handoff/MAP.md` | Sơ đồ chạy và ranh giới dữ liệu. | Hiện trạng trong `docs/design.md`. Quyết định dùng lại và lý do ghi vào `docs/decisions/`. |
| `handoff/handoff-standard-v2.0.md` | Quy tắc còn hiệu lực đã nằm trong mẫu mới hoặc quy ước riêng. | `AGENTS.md`. Bản chuẩn cũ tra theo lịch sử Git. |
| `handoff/20261209_AH-19_chay-thu-phien-dau.md` | Phiếu đang chờ soát, bằng chứng lần thử, các điểm chưa kiểm. | `docs/tasks/AH-19-chay-thu-phien-dau.md`, giữ báo cáo đã ký. |
| `handoff/done/`, `handoff/shots/` | Phiếu đã đóng và chỗ lưu bằng chứng cần dùng. | `docs/tasks/done/`, `docs/shots/`, giữ nội dung đã ký. |
| `handoff/docs/REF-headhunt-process.md`, `handoff/docs/NOTE-huong-dan-chay-thu.md` | Căn cứ nghiệp vụ và đường dẫn mở hướng dẫn. | Chặng đầu giữ tham chiếu nghiệp vụ và đưa đường dẫn mở hướng dẫn về README. Chuyển căn cứ nghiệp vụ vào tài liệu tham khảo của skill điều phối khi chuẩn hóa skill. |
| `handoff/archive/chay-thu/` | Đường dẫn runtime cho bản thử, bỏ qua trong Git. | Giữ tương thích trong AH-20. Đường dẫn mới và cách đọc dữ liệu cũ nằm ở chặng cải tổ. |
| `HARNESS.md`, `README.md`, `README.vi.md`, `run/README.md`, `memory/README.md` | Cách dùng hiện tại, quyền người dùng và phân bố dữ liệu. | Giữ tài liệu ở vị trí người dùng đang dùng, sửa liên kết điều phối nếu có. |

## Báo cáo

Mốc Windows tại 288d702, đang cùng commit với `origin/main`.

~~~text
> py -3.14 --version
Python 3.14.4

> py -3.14 -B -m shared.tests.run
----------------------------------------------------------------------
Ran 61 tests in 5.087s

OK

> py -3.14 -B -m shared.engine.build_arsenal --check
ARSENAL indexes are up to date.
~~~

Kịch bản chạy trong bản xuất `git archive` dùng các lệnh `shared.engine.trial new`, `shared.engine.run_log new`, `shared.engine.run_skill jd-intake`, `shared.engine.run_log review` và `shared.engine.run_log approve` với dữ liệu giả.

~~~text
PASS: trial new -> run_log new -> jd-intake -> review -> refusal -> approved; UTF-8 trace preserved
~~~

Bản xuất và trial tạm đã được dọn tự động. Lệnh `python` theo cấu hình hiện tại mở bí danh Microsoft Store nên mốc dùng trình chạy `py -3.14`.

## Soát

**ĐẠT**. Sau chuyển, bộ test vẫn đạt 61 phép thử, mục lục đồng bộ và bản xuất sạch của cây Git chạy đúng kịch bản mốc. Nhánh chưa được gửi lên GitHub.

~~~text
> py -3.14 -B -m shared.tests.run
----------------------------------------------------------------------
Ran 61 tests in 4.986s

OK
> py -3.14 -B -m shared.engine.build_arsenal --check
ARSENAL indexes are up to date.
PASS: trial new -> run_log new -> jd-intake -> review -> refusal -> approved; UTF-8 trace preserved
~~~
