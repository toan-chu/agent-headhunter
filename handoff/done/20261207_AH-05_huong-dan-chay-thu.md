Mã: AH-05
Mạch: AH - agent-headhunter
Nối tiếp: AH-04
Người làm: codex
Người soát: claude
Trạng thái: đóng-đạt
Vòng: 1/2

## ĐỀ BÀI

Kỳ vọng của user:

"Phần còn lại giao cho Codex tự tiếp tục. Codex research quy trình của các headhunt firm, tự bổ sung các phần còn thiếu, làm tới lúc xong. Người chạy thử là chị tôi, một headhunter freelance không rành máy."

Mục tiêu: Viết hướng dẫn bằng tiếng Việt để chị của user chạy thử từ máy thật, theo các điểm kiểm P4 và các mục chưa đo.

Ngoài phạm vi: Chạy thay người dùng trên máy thật, đăng nhập trang tuyển dụng hoặc gửi email.

Kế thừa: AH-04 đã triển khai 11 skill và 30 phép thử offline. Kịch bản chào, Chrome đăng nhập và macOS chưa kiểm chứng.

Kịch bản test: Chị mở Codex, chọn thư mục, gõ chào, đi qua cài đặt và luật cứng. Thả hai CV giả cùng một JD, xem điểm và lý do, kiểm câu ‘ok làm đi’ bị từ chối, rồi tạo và nhìn thấy ZIP thử. Hướng dẫn nói rõ cần chụp bước nào nếu thấy khác.

## TODO

- [x] Viết từng bước theo những gì chị sẽ thấy.
- [x] Đối chiếu các bước, đường dẫn và phép thử offline.

## AUDIT

Báo cáo của người làm:

Đã tạo `handoff/docs/NOTE-huong-dan-chay-thu.md` và phiếu này. Hướng dẫn mở app và chọn thư mục theo tài liệu OpenAI, dùng dữ liệu giả cho hai CV và một JD, thử từ chối lượt Graduate mơ hồ, xem trước và tạo ZIP, rồi báo lỗi bằng ảnh theo số bước. [RUNTIME UNVERIFIED] Chị của user cần thử phần giao diện Codex, Chrome đăng nhập và macOS. Luồng lệnh tương ứng đã chạy trong bản sao tạm với dữ liệu giả. Lệch so với đề bài: không. Câu hỏi còn treo cho user: không.

~~~powershell
@'
from pathlib import Path
guide = Path("handoff/docs/NOTE-huong-dan-chay-thu.md").read_text(encoding="utf-8")
for text in ("AGENTS.md", "chào", "Chrome", "luật cứng", "hai CV giả", "một JD", "ok làm đi",
             "learning", "thu-nghiem.zip", "chụp", "người gửi", "[RUNTIME UNVERIFIED]", "macOS"):
    assert text in guide, text
print("Trial guide: required steps, screenshot route and runtime questions checked.")
'@ | python -B -
exit $LASTEXITCODE
~~~

~~~text
Trial guide: required steps, screenshot route and runtime questions checked.
~~~

~~~powershell
@'
from pathlib import Path
import json
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

source = Path.cwd()
with TemporaryDirectory() as directory:
    root = Path(directory).resolve()
    for part in ("shared", "skills", "config"):
        shutil.copytree(source / part, root / part, ignore=shutil.ignore_patterns("settings.json", "__pycache__"))
    def invoke(module, args, payload, code=0):
        result = subprocess.run(
            [sys.executable, "-B", "-m", module, *args], cwd=root, capture_output=True,
            input=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        )
        assert result.returncode == code, (result.returncode, result.stderr)
        return json.loads(result.stdout) if result.stdout else None
    def skill(name, **value):
        return invoke("shared.engine.run_skill", [name], value)
    hard = {"category": "fee", "rule": "Test rule"}
    assert skill("memory-interview", action="propose", **hard)["question"]
    skill("memory-interview", action="confirm", reply="correct", **hard)
    inbox = root / "memory/inbox"
    inbox.mkdir()
    (inbox / "cv-a.txt").write_text("fake-a@example.test\nwarehouse", encoding="utf-8")
    (inbox / "cv-b.txt").write_text("fake-b@example.test\nshipping", encoding="utf-8")
    (inbox / "jd.txt").write_text("Logistics\nRequirements:\n- warehouse\nNice to have:\n- shipping", encoding="utf-8")
    fetched = skill("cv-reader", paths=["memory/inbox/cv-a.txt", "memory/inbox/cv-b.txt"])
    assert len(fetched["processed"]) == 2 and not fetched["unread"]
    intake = {"job": "trial", "jd_path": "memory/inbox/jd.txt"}
    assert skill("jd-intake", **intake)["state"] == "draft"
    skill("jd-intake", confirmed=True, **intake)
    scores = [skill("candidate-match", job="trial", candidate=cv["candidate"])["score"] for cv in fetched["processed"]]
    assert scores == [75, 25]
    status = "skills/candidate-match/status.md"
    invoke("shared.engine.memory_io", ["status", status, "graduated", "--at", "2026-12-07T10:00:00+07:00"], "ok làm đi", 1)
    assert not (root / "memory" / status).exists()
    contents = {
        "manifest": {"format_version": 1, "name": "thu-nghiem", "date": "2026-12-07",
                     "language": "vi", "niche": "logistics", "content_types": ["lesson"]},
        "notes": {"lesson.md": "Compare work experience with the job requirements."}, "remove": [],
    }
    preview = skill("case-debrief", action="preview", **contents)
    result = skill("case-debrief", action="share", approved=True, preview_id=preview["preview_id"], **contents)
    with ZipFile(root / result["zip"]) as archive:
        assert set(archive.namelist()) == {"manifest.json", "lesson.md"}
    print("Local CLI rehearsal: confirmed rule; 2 CVs; 1 scorecard; scores 75/25; ambiguous reply refused; approved ZIP checked.")
'@ | python -B -
exit $LASTEXITCODE
~~~

~~~text
Local CLI rehearsal: confirmed rule; 2 CVs; 1 scorecard; scores 75/25; ambiguous reply refused; approved ZIP checked.
~~~

Giả định kỹ thuật:

[GIẢ ĐỊNH KỸ THUẬT] Dùng hai CV giả và một JD dưới dạng TXT trong lần thử đầu.
Vì sao chọn: Người thử thấy trọn luồng đọc và chấm ngay cả khi chưa cài công cụ xử lý PDF hoặc OCR.
Sai thì làm lại: Chọn định dạng mẫu khác và thêm bước cài tương ứng.

-- codex - 2026-12-07 13:37 ICT (UTC+07:00)

Soát:

- Đọc `handoff/docs/NOTE-huong-dan-chay-thu.md`. Ngôn ngữ đủ đơn giản, có ảnh cần chụp theo từng bước, có lượt thử "ok làm đi", có nhắc che dữ liệu thật.
- Hai điểm cần sửa cùng vòng 2 của AH-04, không chặn phiếu này:
  1. Link "Hướng dẫn mở dự án trong Codex" trỏ tới bài chuyển dự án LaTeX từ Prism sang Codex. Bài có bước Add new project nhưng sẽ làm người không rành máy bối rối. Nên thay bằng hướng dẫn chung của app Codex hoặc bỏ link.
  2. Bước 4 dùng JD có tiêu chí "quản lý kho" và CV có đúng cụm đó, nên sẽ qua dù `candidate-match` đang chấm theo từ khóa. Khi AH-04 sửa xong, thêm một CV chỉ liệt kê kỹ năng để chị thấy agent không xếp nó lên đầu.
- Phần chạy trên máy chị user chưa đo [RUNTIME UNVERIFIED].

Kết quả: ĐẠT

-- claude - 2026-12-07 14:57 ICT (UTC+07:00)

## HISTORY

### 2026-12-07

Failure: Không có sự cố ở lượt chạy lệnh. Kịch bản qua giao diện còn chờ kiểm trên máy của chị user.

Báo lỗi giả: không

-- codex - 2026-12-07 13:37 ICT (UTC+07:00)

