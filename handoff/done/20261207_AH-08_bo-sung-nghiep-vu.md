Mã: AH-08
Mạch: AH - agent-headhunter
Nối tiếp: AH-07
Người làm: codex
Người soát: claude
Trạng thái: đóng-đạt
Vòng: 1/2

## ĐỀ BÀI

Kỳ vọng của user:

> Cậu giúp tôi, research ngành này thêm để repo của chúng ta như 1 headhunter basic, nắm rõ quy trình
>
> Memory vào -> cậu sẽ thành headhunter chuyên nghiệp

Mục tiêu: Nghiên cứu thêm cách thực hành của hiệp hội và hãng tuyển dụng. Bổ sung cách vận hành ca, sàng lọc có bằng chứng, xử lý ca bị kẹt và học từ kinh nghiệm user vào HARNESS để một agent mới có thể áp dụng ngay.

Ngoài phạm vi: Tạo dữ liệu memory cho từng người, thay đổi mã, thay đổi quy tắc phí hoặc chạy một ca tuyển thật.

Kế thừa: AH-03 có quy trình 12 bước. AH-07 thêm cách kiểm JD bằng bối cảnh doanh nghiệp và mô hình tam giác tìm ứng viên.

Kịch bản test: Đọc HARNESS ở lần đầu, một agent xác định được việc cần giao ở mỗi chặng, cách xử lý khi thấy ít ứng viên hoặc client đổi yêu cầu, và cách đánh giá một CV theo bằng chứng. Đọc ca giả để kiểm agent phân biệt ba nguồn trong tam giác và hỏi đúng phần kinh nghiệm còn thiếu. Chị của user có thể bắt đầu bằng khung chung rồi dạy cách làm riêng trong lần dùng của mình.

## TODO

- [x] Mở và đối chiếu nguồn nghiệp vụ, ghi tác dụng của từng nguồn.
- [x] Bổ sung hướng dẫn và ca giả vào HARNESS.
- [x] Kiểm cấu trúc, chạy phép thử offline và chuyển chờ-soát.

## AUDIT

Báo cáo của người làm:

Bổ sung `HARNESS.md` với đầu ra mỗi chặng, cách thử hướng tìm, sàng lọc theo bằng chứng, cách xử lý điểm nghẽn và một ca kho thuê giả lập. Vòng học chuyên sâu mô tả cách dùng bài học do user xác nhận cho những ca tương tự. Bổ sung nguồn đối chiếu vào `handoff/docs/REF-headhunt-process.md`. Cập nhật phiếu này và `handoff/STATE.md`. Giữ quy trình 12 bước và các chốt sẵn có. Các file có thể đưa vào Git dưới memory vẫn chỉ có README công khai và file giữ chỗ. Lệch so với đề bài: không. Câu hỏi còn treo cho user: không. Chưa đo agent xử lý một ca thật sau khi đọc bản mới.

~~~powershell
@'
from pathlib import Path
import re
import subprocess

harness = Path("HARNESS.md").read_text(encoding="utf-8")
reference = Path("handoff/docs/REF-headhunt-process.md").read_text(encoding="utf-8")

def verify(text):
    headings = ("Cách kiểm JD bằng bối cảnh doanh nghiệp", "Mô hình tam giác tìm ứng viên",
                "Điều hành một ca tuyển", "Sàng lọc và phỏng vấn dựa trên bằng chứng",
                "Khi ca tuyển bị kẹt", "Một ca mẫu")
    for heading in headings:
        assert f"### {heading}" in text, heading
    _, workflow, prompts, memory, _, _ = re.split(r"^## [1-5]\. .+$", text, flags=re.M)
    stages = re.findall(r"^\d+\. \*\*.+?\*\* Mục tiêu: .+ Đầu ra: .+ Lỗi hay gặp: ", workflow, flags=re.M)
    questions = re.findall(r"^\d+\. \*\*.+?\*\* .+\?", prompts, flags=re.M)
    assert len(stages) == len(questions) == 12
    assert len(text.splitlines()) <= 250
    assert all(word in workflow for word in ("Vendor", "Client's Client", "Competitor",
                                             "cùng nhóm ứng viên", "chưa đủ bằng chứng"))
    assert "sourcing.md" in memory and "đọc lại bài học để user xác nhận" in memory
    assert "## Đối chiếu thực hành vận hành" in reference
    applied = reference.split("## Đối chiếu thực hành vận hành", 1)[1]
    assert len({link for link in re.findall(r"\]\((https://[^)]+)\)", applied)}) >= 7

verify(harness)
try:
    verify(harness.replace("### Khi ca tuyển bị kẹt", "### Ghi chú"))
except AssertionError as error:
    assert str(error) == "Khi ca tuyển bị kẹt"
    print("A copy missing the blocked-search procedure was rejected.")
else:
    raise AssertionError("Incomplete handbook was accepted.")
public = subprocess.check_output(["git", "ls-files", "-z", "--others", "--exclude-standard", "--", "memory"])
assert set(filter(None, public.decode("utf-8").split("\0"))) == {"memory/.gitkeep", "memory/README.md"}
print(f"HARNESS: {len(harness.splitlines())} lines; 12 stages and prompts; working practices, learning loop and source links checked.")
print("Git candidates under memory/: public README and placeholder only.")
'@ | python -B -
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
python -B -m shared.tests.run
exit $LASTEXITCODE
~~~

~~~text
A copy missing the blocked-search procedure was rejected.
HARNESS: 144 lines; 12 stages and prompts; working practices, learning loop and source links checked.
Git candidates under memory/: public README and placeholder only.
----------------------------------------------------------------------
Ran 30 tests in 1.282s

OK
~~~

Giả định kỹ thuật: không. Ví dụ kho thuê giả lập dùng để minh họa việc áp dụng tam giác và kiểm bằng chứng theo công việc thực tế.

-- codex - 2026-12-07 13:53 ICT (UTC+07:00)

Soát:

- Đọc HARNESS các phần Điều hành một ca tuyển, Sàng lọc dựa trên bằng chứng, Khi ca tuyển bị kẹt, Một ca mẫu, vòng học ở mục 3.
- Chat test `claude-agentmoi` (agent mới, memory trống, chỉ đọc AGENTS.md, HARNESS.md và skill.md của jd-intake, candidate-match, web-sourcing; không chạy lệnh) nhận cùng ca giả:
- Không khóa scorecard; hỏi client bán gì cho ai, vì sao tuyển, WMS là dùng hay triển khai, kho lạnh có thực sự bắt buộc, phạm vi không được tiếp cận.
- Lập đủ tam giác: nhà cung cấp (WMS, hệ thống lạnh, vận tải lạnh), khách hàng của client (thủy sản, dược, bán lẻ), đối thủ (kho lạnh cho thuê, 3PL); ưu tiên góc đối thủ.
- Chấm theo bằng chứng: B > A > C; A "chưa đủ bằng chứng" điều phối ca đúng như ca mẫu; C không bị đánh trượt nhưng không được xếp đầu.
- Ghi chú của chat test: jd-intake không có bước nghiên cứu doanh nghiệp và dễ dẫn tới chốt nguyên JD; candidate-match chấm theo từ khóa trái cảnh báo của HARNESS; chưa có thang đánh giá mặc định; chưa nhắc hỏi danh sách không được tiếp cận (nhất là khách hàng của client) trước khi lập bản đồ; AGENTS.md không nói làm gì khi user đưa job ngay trong phiên đầu; ca mẫu trong HARNESS gần trùng ca test nên chưa chứng minh được agent áp dụng cho ngành khác.
- Kịch bản test của phiếu đạt ở tầng tài liệu: agent mới biết việc từng chặng, đánh giá CV theo bằng chứng và hỏi đúng phần còn thiếu [RUNTIME UNVERIFIED: chat test chỉ đọc, không phải Codex trên máy thật].
- Đề xuất cho phiếu mới, không chặn phiếu này: (1) AGENTS.md nói rõ khi user mang job tới ngay phiên đầu thì làm job trong chat trước, cài đặt và phỏng vấn xen sau; (2) thêm thang đánh giá mặc định Đạt / Chưa đủ bằng chứng / Không đạt; (3) thêm một ca mẫu ở ngành khác kho thuê, vì ca mẫu hiện gần trùng ca test nên chưa chứng minh agent áp dụng được cho ngành khác; (4) nhắc kiểm thỏa thuận phí trước khi mở rộng tìm, hiện chưa skill nào kiểm.

Kết quả: ĐẠT

-- claude - 2026-12-07 14:57 ICT (UTC+07:00)

## HISTORY

### 2026-12-07

Failure: Không có sự cố. Phép kiểm từ chối đúng bản sao đã cố ý bỏ hướng dẫn khi ca bị kẹt.

Báo lỗi giả: không

Lessons: Khi dùng tỷ lệ chuyển chặng, ghi rõ nhóm ứng viên, mốc thời gian và mẫu số.

-- codex - 2026-12-07 13:53 ICT (UTC+07:00)
