Mã: AH-19
Mạch: AH - agent-headhunter
Nối tiếp: AH-18
Người làm: claude
Người soát: codex
Trạng thái: chờ-soát
Vòng: 1/2

## ĐỀ BÀI

Kỳ vọng của user:

"Bản chạy thử sẽ lưu vào đâu? Tính của tôi là ko muốn sinh file rác và ko biết nó nằm ở đâu. Cho phép cậu chạy, nhưng xong thì phải clean. Cái tôi hướng tới ko phải là cho agent nhập vai headhunter ở đây, mà chú trọng cải thiện. Tôi muốn nó làm tốt"

Mục tiêu: Chạy thử phiên đầu trong một bản thử riêng trên Windows thật, theo đúng các lệnh HARNESS bảo agent gọi: dạy nghề, nhận JD, mở run, duyệt và rút bài học. Ghi mọi chỗ vướng, sửa chỗ hỏng rõ ràng kèm phép thử, rồi xoá bản thử.

Ngoài phạm vi: Trang tuyển dụng thật, Chrome đã đăng nhập, dữ liệu ứng viên hoặc client thật.

Kế thừa: AH-16 có run và vòng duyệt. AH-17 có thang tìm nguồn. AH-18 có 53 phép thử offline đạt.

Kịch bản test: Tạo bản thử bằng `python -B -m shared.engine.trial new`. Trong bản thử, đóng vai một headhunter giả và gọi các lệnh theo thứ tự HARNESS, với JD giả. Mỗi lệnh chạy không lỗi, file sinh đúng chỗ, tiếng Việt giữ dấu và lời user được ghi nguyên văn. Sau khi dọn, `git status --short --ignored` ở gốc repo trống như trước khi chạy. Không được có file sinh ra ngoài thư mục bản thử, và không được sót bản thử sau khi xong.

## TODO

- [x] Chụp trạng thái file bị git bỏ qua trước khi chạy.
- [x] Tạo bản thử và chạy phiên đầu theo HARNESS.
- [x] Ghi các chỗ vướng vào AUDIT.
- [x] Sửa chỗ hỏng rõ ràng, thêm phép thử biết đỏ.
- [x] Xoá bản thử và kiểm lại trạng thái sạch.

## AUDIT

Báo cáo của người làm:

Đi lại phiên đầu bằng đúng các lệnh HARNESS bảo agent gọi, trong bản thử `ah19-phien-dau`, trên Windows 11, Python 3.14.2. Dùng một headhunter giả ngành kho vận và một JD giả. Các chỗ vướng tìm được:

1. **Lời xác nhận quá khắt khe và mỗi module một kiểu.** `teach` chỉ nhận đúng 5 chữ. "đúng.", "Đúng rồi", "vâng đúng" và "chính xác" đều bị từ chối. Câu hỏi luật cứng mời user trả lời "đúng, áp dụng mọi client", nhưng câu đó cũng bị từ chối. Có bốn bộ chữ riêng: `memory_io.CONFIRMED`, `run_log.APPROVALS`, `sourcing.YES` và regex của `jd-intake`. Hệ quả: agent dễ tự đổi lời user thành "đúng" cho lọt, phá luật ghi nguyên văn.
2. **Windows PowerShell 5.1 làm hỏng dữ liệu mà không báo.** Gửi JSON qua `powershell.exe` thì "Bình Dương và Đồng Nai" được lưu thành `B?nh D??ng v? ??ng Nai`, gắn nhãn `user-xác-nhận`. PowerShell 7 không bị.
3. **Thông báo lỗi tiếng Việt không đọc được.** stderr trên Windows in thành `Chưa chạy…`.
4. **JD dán vào không tới được `jd-intake`.** `run_log` lưu JD thành `jd.md`, còn `file_reader` báo "Chưa hỗ trợ định dạng .md".
5. **`teach` không lưu nguyên văn lời xác nhận của user.** Luật cứng và bài học thì có lưu.

Đã sửa:

- Thêm `shared/engine/replies.py`, dùng chung cho mọi chỗ nhận `reply`. Module nhận cách nói thường ("Đúng rồi ạ.", "Duyệt nhé chị", "ok làm đi"). Câu có từ lạ, phủ định hoặc dấu hỏi đều bị từ chối. "ok" vẫn không đủ để chốt luật cứng, giữ đúng phép thử cũ. Lời user nêu phạm vi khác `scope` thì bị từ chối.
- Thêm `shared/engine/cli.py`: đọc stdin, stdout và stderr bằng UTF-8, và chặn dữ liệu đã mất dấu kèm hướng dẫn sửa bằng `$OutputEncoding`.
- `file_reader` đọc `.md` và `.markdown` như chữ thuần.
- `teach` và `note` lưu `user_reply` nguyên văn.
- HARNESS thêm cách gửi dữ liệu trên Windows, và dặn agent hỏi lại thay vì tự viết lại lời user.

File đổi: `HARNESS.md`, `shared/engine/{cli.py, replies.py, memory_io.py, run_log.py, run_skill.py, sourcing.py, trial.py, community_pack.py, file_reader.py, ARSENAL.md}`, `skills/{memory-interview, portal-sourcing, jd-intake}/engine/run.py`. Phép thử: thêm `shared/tests/test_replies.py`, thêm vào `test_run_log.py` và `test_memory_interview.py`, sửa `test_memory_io.py` để chép thêm hai module phụ thuộc.

~~~text
python -B -m shared.tests.run
Ran 61 tests in 7.390s
OK
python -B -m shared.engine.build_arsenal --check
ARSENAL indexes are up to date.
git diff --check
(không có lỗi)
~~~

Thử lỗi chủ động, mỗi lần làm hỏng một chỗ rồi khôi phục:

~~~text
1) bỏ đọc .md                 -> test_run_log        FAILED (errors=1)
2) bỏ UTF-8 cho stderr        -> test_replies        FAILED (errors=1)
3) bỏ chặn dấu ?              -> test_replies        FAILED (failures=3)
4) bỏ kiểm phạm vi luật       -> memory-interview    FAILED (failures=1)
5) bỏ lưu lời user khi dạy    -> memory-interview    FAILED (failures=1)
khôi phục                     -> toàn bộ             OK
~~~

Chạy lại trong bản thử thứ hai `ah19-sau-sua` có mã mới, gửi qua `powershell.exe` 5.1:

~~~text
A) không đặt $OutputEncoding -> "Chưa chạy được memory-interview. Chữ có dấu đã bị đổi thành dấu ?..."; memory/me không được tạo
B) có $OutputEncoding UTF-8, reply "Đúng rồi ạ." -> lưu "Bình Dương và Đồng Nai", "user_reply": "Đúng rồi ạ."
C) luật cứng reply "đúng, áp dụng mọi client", scope all -> saved memory/me/hard-rules.md
D) jd.md -> jd-intake ra 2 tiêu chí -> review -> "Duyệt nhé" -> approved -> "Đúng rồi, lưu đi" -> lưu bài học
~~~

Dọn: xoá `handoff/archive/chay-thu/`. `git status --short --ignored` không còn dòng `!!`, không còn `__pycache__`, và `handoff/archive/` chỉ còn `.gitkeep` như trước khi chạy.

Lệch so với đề bài: không.

Chưa sửa, đề xuất phiếu sau:

- Dạy lại cùng một trường sinh dòng trùng trong `me/profile.md`.
- Engine không tạo `memory/MEMORY.md`, nên mục lục hoàn toàn trông vào agent nhớ tự viết.
- Phiên đầu có 12 câu bắt buộc, tức khoảng 6 đến 12 lượt chat trước khi user được giao việc.
- Xưng hô chưa thống nhất: câu hỏi hồ sơ gọi "Chị", câu luật cứng gọi "Bạn", lời đọc lại xưng "Tôi". AGENTS cố định "chị dạy em" dù user có thể là "anh". Đã ghi câu hỏi kỳ vọng vào STATE.

[RUNTIME UNVERIFIED] Chưa chạy trong một phiên Codex thật, nơi agent tự chọn shell. Chưa đo macOS.

Giả định kỹ thuật:

[GIẢ ĐỊNH KỸ THUẬT] Lời xác nhận hợp lệ khi mọi từ đều thuộc danh sách từ khẳng định, từ đệm (ạ, nhé, rồi…) hoặc từ chỉ đối tượng (bản này, bảng tiêu chí…), có ít nhất một từ khẳng định và không có dấu hỏi.
Vì sao chọn: Danh sách cho phép không để lọt câu như "đúng một nửa" hay "đúng nhưng…", điều mà danh sách cấm dễ bỏ sót. User vẫn nói được như thường ngày.
Sai thì làm lại: Thêm hoặc bớt từ trong `replies.py` và bảng thử trong `test_replies.py`.

[GIẢ ĐỊNH KỸ THUẬT] Nhận diện dữ liệu mất dấu bằng mẫu `chữ?chữ` hoặc `??chữ` trong đầu vào toàn ASCII, bỏ qua URL và chuỗi `\u`.
Vì sao chọn: PowerShell 5.1 thay mọi chữ ngoài ASCII bằng `?`, nên dữ liệu bị hỏng luôn toàn ASCII. Tiếng Việt gần như luôn có dấu giữa từ.
Sai thì làm lại: Nới hoặc siết mẫu `_LOST_ACCENT` trong `cli.py` và bảng thử.

-- claude - 2026-12-09 09:21 ICT (UTC+07:00)

## HISTORY

### 2026-12-09

Failure: Lần chạy đầu trong bản thử vấp 5 lỗi ở trên. Hai lần script phụ của claude hỏng do Python dùng cp1252 khi bị pipe, không phải lỗi sản phẩm.
Báo lỗi giả: không
Lessons: Mọi phép thử trước dùng đúng chữ "đúng" và "duyệt", nên không thấy cách user thật trả lời. Phép thử chạy dòng lệnh phải bỏ PYTHONIOENCODING để lộ lỗi mã hoá của Windows.

-- claude - 2026-12-09 09:21 ICT (UTC+07:00)

## Soát khi chuyển cấu trúc

**ĐẠT** ở kịch bản kiểm đường lệnh cũ của AH-20. Phiên đầu mới đã có ca mẫu riêng ở AH-25. Giữ lại báo cáo lịch sử đã ký ở trên.
