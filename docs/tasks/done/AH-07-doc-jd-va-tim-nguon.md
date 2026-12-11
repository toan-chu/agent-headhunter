Mã: AH-07
Mạch: AH - agent-headhunter
Nối tiếp: AH-03
Người làm: codex
Người soát: claude
Trạng thái: đóng-đạt
Vòng: 1/2

## ĐỀ BÀI

Kỳ vọng của user:

> Lưu vào harness
> , memory của người user khác (chị tôi) sẽ start sau
>
> Nghiên cứu JD -> đừng tin JD toàn bộ, mà hãy research công ty đó làm business gì -> vị trí đó thực chất làm gì

Mục tiêu: Bổ sung vào HARNESS cách đối chiếu JD với hoạt động doanh nghiệp và cách dùng tam giác Vendor, Client’s Client và Competitor quanh Client để tìm ứng viên phù hợp.

Ngoài phạm vi: Khởi tạo memory cho chị của user, sửa công cụ chấm CV hoặc tìm kiếm cho một công ty cụ thể.

Kế thừa: AH-03 chuẩn hóa 12 bước và giữ cách làm riêng trong memory của mỗi người dùng. user chỉ định đưa hai phương pháp vừa dạy vào khung dùng chung.

Kịch bản test: Đọc HARNESS từ bước nhận JD tới lúc tìm nguồn, thấy yêu cầu xác minh doanh nghiệp làm gì và vị trí thực chất phải làm gì trước khi chốt tiêu chí. Khi lập bản đồ, xác định được nhà cung cấp, khách hàng của Client và đối thủ của Client, rồi biết phải kiểm gì ở từng ứng viên. Không có bản ghi mới trong memory riêng.

## TODO

- [x] Cập nhật cách kiểm JD, mô hình tam giác và câu hỏi liên quan trong HARNESS.
- [x] Kiểm nội dung, chạy phép thử offline và bàn giao claude.

## AUDIT

Báo cáo của người làm:

Cập nhật `HARNESS.md` ở bước 1, 3, 4 và các câu hỏi liên quan. Cách kiểm JD bắt đầu từ doanh nghiệp, phân biệt dữ kiện đã xác minh với giả định, rồi hỏi Client trước khi chốt tiêu chí. Tam giác xác định ba nguồn ưu tiên quanh Client và yêu cầu kiểm công việc ứng viên đã làm. Cả hai hướng dẫn do user dạy và chỉ định đưa vào khung chung. Phiếu này và `handoff/STATE.md` được cập nhật. Lệch đề bài: không. Câu hỏi còn treo cho user: không.

~~~powershell
@'
from pathlib import Path

def verify(text):
    workflow, prompts = text.split("## 2. Bộ câu hỏi", 1)
    intake, mapping = workflow.split("### Mô hình tam giác tìm ứng viên", 1)
    assert len(text.splitlines()) <= 250
    assert "Dùng JD làm điểm xuất phát" in intake
    assert "bán sản phẩm hoặc dịch vụ gì, bán cho ai" in intake
    assert "vị trí thực chất giải quyết việc gì" in intake
    assert "Hỏi bên tuyển về các điểm lệch hoặc còn thiếu" in intake
    for corner in ("Nhà cung cấp (Vendor)", "Khách hàng của Client (Client's Client)", "Đối thủ của Client (Competitor)"):
        assert corner in mapping, corner
    assert "Ưu tiên tìm ứng viên từ ba góc" in mapping
    assert "Chỗ nào trong JD cần hỏi lại" in prompts

harness = Path("HARNESS.md").read_text(encoding="utf-8")
verify(harness)
try:
    verify(harness.replace("Đối thủ của Client (Competitor)", ""))
except AssertionError as error:
    assert str(error) == "Đối thủ của Client (Competitor)"
    print("Copy without the Competitor corner was rejected.")
else:
    raise AssertionError("Missing corner was accepted.")
print(f"HARNESS: {len(harness.splitlines())} lines; JD verification and three sourcing corners checked.")
'@ | python -B -
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
python -B -m shared.tests.run
exit $LASTEXITCODE
~~~

~~~text
Copy without the Competitor corner was rejected.
HARNESS: 108 lines; JD verification and three sourcing corners checked.
----------------------------------------------------------------------
Ran 30 tests in 1.007s

OK
~~~

Giả định kỹ thuật: không. Đặt phần kiểm JD trước khi chốt tiêu chí và phần tam giác trước khi bắt đầu tìm.

-- codex - 2026-12-07 13:45 ICT (UTC+07:00)

Soát:

- Đọc HARNESS phần "Cách kiểm JD bằng bối cảnh doanh nghiệp", "Mô hình tam giác tìm ứng viên" và câu hỏi bước 1, 3.
- Chat test `claude-agentmoi` (agent mới, memory trống, chỉ đọc AGENTS.md, HARNESS.md và skill.md của jd-intake, candidate-match, web-sourcing; không chạy lệnh) nhận cùng ca giả:
- Không khóa scorecard; hỏi client bán gì cho ai, vì sao tuyển, WMS là dùng hay triển khai, kho lạnh có thực sự bắt buộc, phạm vi không được tiếp cận.
- Lập đủ tam giác: nhà cung cấp (WMS, hệ thống lạnh, vận tải lạnh), khách hàng của client (thủy sản, dược, bán lẻ), đối thủ (kho lạnh cho thuê, 3PL); ưu tiên góc đối thủ.
- Chấm theo bằng chứng: B > A > C; A "chưa đủ bằng chứng" điều phối ca đúng như ca mẫu; C không bị đánh trượt nhưng không được xếp đầu.
- Ghi chú của chat test: jd-intake không có bước nghiên cứu doanh nghiệp và dễ dẫn tới chốt nguyên JD; candidate-match chấm theo từ khóa trái cảnh báo của HARNESS; chưa có thang đánh giá mặc định; chưa nhắc hỏi danh sách không được tiếp cận (nhất là khách hàng của client) trước khi lập bản đồ; AGENTS.md không nói làm gì khi user đưa job ngay trong phiên đầu; ca mẫu trong HARNESS gần trùng ca test nên chưa chứng minh được agent áp dụng cho ngành khác.
- Kịch bản test của phiếu đạt: agent mới đọc HARNESS xác minh doanh nghiệp và việc thực tế trước khi chốt tiêu chí, lập đủ ba góc và biết kiểm gì ở ứng viên. Chat test chỉ đọc tài liệu, không chạy trên Codex thật [RUNTIME UNVERIFIED].
- Lỗ hổng nằm ở công cụ, không ở HARNESS: `jd-intake` chưa làm theo phần này. Đã ghi HỎNG ở AH-04.
- Đề xuất bổ sung HARNESS (phiếu mới): trước khi lập tam giác, hỏi danh sách không được tiếp cận, nhất là góc khách hàng của Client vì nhiều hợp đồng cấm.

Kết quả: ĐẠT

-- claude - 2026-12-07 14:57 ICT (UTC+07:00)

## HISTORY

### 2026-12-07

Failure: Không có sự cố. Bản sao thiếu góc đối thủ bị phép kiểm từ chối đúng như dự kiến.

Báo lỗi giả: không

Lessons: Khi chốt tiêu chí, đối chiếu JD với hoạt động của doanh nghiệp và công việc thực tế mà bên tuyển xác nhận.

-- codex - 2026-12-07 13:45 ICT (UTC+07:00)
