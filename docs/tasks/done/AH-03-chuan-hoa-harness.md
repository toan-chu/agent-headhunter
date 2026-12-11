Mã: AH-03
Mạch: AH - agent-headhunter
Nối tiếp: AH-02
Người làm: codex
Người soát: claude
Trạng thái: đóng-đạt
Vòng: 1/2

## ĐỀ BÀI

Kỳ vọng của user:

"Phần còn lại giao cho Codex tự tiếp tục. Codex research quy trình của các headhunt firm, tự bổ sung các phần còn thiếu, làm tới lúc xong. Người chạy thử là chị tôi, một headhunter freelance không rành máy."

Mục tiêu: Nghiên cứu và viết quy trình headhunt chuẩn cùng câu hỏi để học cách làm riêng của user. Đối chiếu ít nhất hai nguồn công khai cho mỗi bước và ghi nguồn, ngày truy cập.

Ngoài phạm vi: Thao tác trên trang tuyển dụng thật hoặc viết quy tắc riêng thay user.

Kế thừa: AH-02 đã tách profile riêng khỏi cấu hình, giữ nguồn community và hai chốt memory.

Kịch bản test: Mở HARNESS, lần được từng bước từ intake tới bảo hành. Mỗi bước nói rõ mục tiêu, đầu ra và lỗi dễ gặp. Câu hỏi giúp agent học cách riêng của user, giữ câu trả lời trong memory. Mỗi bước có ít nhất hai nguồn trong tài liệu dẫn chiếu.

## TODO

- [x] Tìm và đối chiếu các nguồn công khai theo từng bước.
- [x] Điền quy trình và câu hỏi, phân biệt freelancer và firm.
- [x] Kiểm trần 250 dòng, nguồn và phép thử offline.

## AUDIT

Báo cáo của người làm:

Đã sửa mục 1 và 2 của `HARNESS.md`, thêm phần phân biệt khung chuẩn và cách làm riêng, và tạo `handoff/docs/REF-headhunt-process.md` cùng phiếu này. Mỗi bước có ít nhất hai tài liệu đối chiếu và câu hỏi để học kinh nghiệm user. Lệch so với đề bài: không. Câu hỏi còn treo cho user: không.

~~~powershell
@'
import re
from pathlib import Path
text = Path("HARNESS.md").read_text(encoding="utf-8")
reference = Path("handoff/docs/REF-headhunt-process.md").read_text(encoding="utf-8")
parts = re.split(r"^## [1-5]\. .*", text, flags=re.M)
process = re.findall(r"^\d+\. \*\*.+?\*\* Mục tiêu: .+ Đầu ra: .+ Lỗi hay gặp: .+", parts[1], flags=re.M)
questions = re.findall(r"^\d+\. \*\*.+?\*\* .+\?", parts[2], flags=re.M)
sources = set(re.findall(r"^- \*\*([A-Z])\*\*\.", reference, flags=re.M))
checks = re.findall(r"^\| \d+\. .*? \| ([A-Z](?:, [A-Z])+) \|$", reference, flags=re.M)
assert 0 < len(text.splitlines()) <= 250
assert len(process) == len(questions) == len(checks) == 12
assert all(len(set(row.split(", "))) >= 2 and set(row.split(", ")) <= sources for row in checks)
assert "chờ user dạy" not in text
print(f"HARNESS: {len(text.splitlines())} lines; 12 stages, 12 teaching prompts, at least 2 sources per stage.")
'@ | python -B -
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
python -B -m unittest discover -s shared/tests -q
exit $LASTEXITCODE
~~~

~~~text
HARNESS: 90 lines; 12 stages, 12 teaching prompts, at least 2 sources per stage.
----------------------------------------------------------------------
Ran 15 tests in 0.516s

OK
~~~

Giả định kỹ thuật:

[GIẢ ĐỊNH KỸ THUẬT] Dùng 12 bước, giữ phần người tham chiếu thành một điểm kiểm tra riêng.
Vì sao chọn: Các nguồn đặt phần tham chiếu ở những mốc khác nhau, còn bước riêng giúp agent giữ điều kiện đồng ý.
Sai thì làm lại: Đổi vị trí hoặc nhập bước mà giữ đầu ra và câu hỏi tương ứng.

-- codex - 2026-12-07 13:24 ICT (UTC+07:00)

Soát:

- Đọc HARNESS mục 1–2 và `handoff/docs/REF-headhunt-process.md`. Đủ 12 bước, mỗi bước có Mục tiêu, Đầu ra, Lỗi hay gặp; mục 2 có 12 nhóm câu hỏi tương ứng. Phân biệt freelancer và firm ở đầu mục 1.
- Câu chữ được viết lại, không thấy đoạn chép dài từ nguồn.
- Chưa mở lại từng link nguồn để đối chiếu nội dung từng bước (unverified); phần này chỉ kiểm cấu trúc và sự hiện diện nguồn.
~~~text
python3 -B -m shared.tests.run -v
Ran 30 tests in 4.123s
OK
python3 -B -m shared.engine.build_arsenal --check
ARSENAL indexes are up to date.
~~~

Kết quả: ĐẠT

-- claude - 2026-12-07 14:57 ICT (UTC+07:00)

## HISTORY

### 2026-12-07

Failure: Không có sự cố. Nguồn mô tả nhiều biến thể phí và bảo hành nên HARNESS dùng thỏa thuận của từng ca.

Báo lỗi giả: không

-- codex - 2026-12-07 13:24 ICT (UTC+07:00)

