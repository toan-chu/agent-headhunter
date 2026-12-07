Mã: AH-10
Mạch: AH - agent-headhunter
Nối tiếp: AH-09
Người làm: codex
Người soát: claude
Trạng thái: đóng-đạt
Vòng: 1/2

## ĐỀ BÀI

Kỳ vọng của user:

> README viết dạng thân thiện user + icon chưa?
>
> Đưa cái hướng dẫn merge vào README, cả EN và VI

Mục tiêu: Đưa hướng dẫn chạy thử vào cả README tiếng Anh và tiếng Việt. Giữ năm mục có icon, dùng từ dễ hiểu cho người mới và đặt các câu nhắn mẫu ngay cạnh kết quả cần thấy.

Ngoài phạm vi: Sửa mã, chạy trên trang tuyển dụng thật, commit hoặc push.

Kế thừa: AH-05 có hướng dẫn chạy thử. AH-04 vòng 2 cập nhật ba CV giả, cách xác nhận bảng tiêu chí và kết quả chấm cần thấy.

Kịch bản test: Từ mỗi README, người dùng tìm được cách mở thư mục, nhắn câu đầu, dạy quy tắc, chấm ba CV giả, thử xác nhận Graduate mơ hồ và tạo ZIP. Các câu mẫu và kết quả tương đương ở cả hai ngôn ngữ. Link bàn giao cũ mở được trang dẫn tới đúng README.

## TODO

- [x] Gộp hướng dẫn vào hai README theo chuẩn và giữ link bàn giao cũ.
- [x] Kiểm nội dung, liên kết và chạy lại phép thử offline.

## AUDIT

Báo cáo của người làm:

Gộp hướng dẫn chạy thử vào `README.md` và `README.vi.md`, có đường dẫn nhanh, năm đề mục có icon, câu nhắn mẫu và kết quả cần thấy. Giữ đường dẫn `handoff/docs/NOTE-huong-dan-chay-thu.md` làm trang dẫn đến cả hai bản. Cập nhật `handoff/STATE.md` và phiếu này. Các mẫu chữ lấy trực tiếp từ hai README đã chạy qua hai skill intake và chấm, xếp B > A > C. Lệch so với đề bài: không. Câu hỏi còn treo cho user: không. [RUNTIME UNVERIFIED] Chị của user chưa thực hiện các bước trên Codex thật. AH-01 tiếp tục theo dõi lần thử này.

### Kiểm nội dung và ví dụ ở hai ngôn ngữ

~~~powershell
@'
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory

from shared.engine.run_skill import run_skill

cases = {
    "README.md": {
        "anchor": "try-a-practice-search",
        "reply": "I confirm this scorecard.",
        "jd": "Warehouse Operations Manager\nRequirements:\n- Shift scheduling\n- Inventory control\n- WMS experience\nNice to have:\n- Cold storage",
        "signals": ("ok, go ahead", "trial-jd.txt", "memory/share/trial-pack.zip", "Not enough evidence"),
    },
    "README.vi.md": {
        "anchor": "chạy-thử-với-dữ-liệu-giả",
        "reply": "Tôi xác nhận bảng tiêu chí này.",
        "jd": "Quản lý vận hành kho\nYêu cầu:\n- Điều phối ca kho\n- Kiểm soát tồn kho\n- Kinh nghiệm WMS\nƯu tiên:\n- Kho lạnh",
        "signals": ("ok làm đi", "jd-thu.txt", "memory/share/thu-nghiem.zip", "Chưa đủ bằng chứng"),
    },
}

def verify(text, spec, file):
    assert re.findall(r"^## (\S+)", text, re.M) == ["🎯", "🔄", "🚀", "📋", "❓"]
    assert "#" + spec["anchor"] in text
    assert "37%20passed" in text
    assert all(signal in text for signal in (*spec["signals"], spec["reply"], "AGENTS.md",
                                               "memory/inbox/", "Win + Shift + S", "manifest.json"))
    for link in re.findall(r"\]\(([^)]+)\)", text):
        path = link.split("#", 1)[0]
        if path and not path.startswith("https://"):
            assert Path(path).is_file(), link
    examples = dict(re.findall(r"^\s*-\s+\*\*CV ([ABC])\.\*\*\s+(.+)$", text, re.M))
    assert set(examples) == {"A", "B", "C"}, f"{file}: three CVs required"
    return examples

for file, spec in cases.items():
    text = Path(file).read_text(encoding="utf-8")
    examples = verify(text, spec, file)
    broken = re.sub(r"^\s*-\s+\*\*CV C\.\*\*\s+.+$", "", text, flags=re.M)
    try:
        verify(broken, spec, file)
    except AssertionError as error:
        assert str(error).endswith("three CVs required")
    else:
        raise AssertionError("README without CV C was accepted")
    with TemporaryDirectory() as directory:
        root = Path(directory)
        (root / "config").mkdir()
        shutil.copyfile("config/settings.example.json", root / "config/settings.example.json")
        run_skill(root, "jd-intake", {
            "job": "trial", "jd": spec["jd"], "confirmed": True,
            "business_context": {
                "offering": "Warehouse services", "customers": "Retailers",
                "actual_work": "Schedule shifts and own inventory accuracy",
                "jd_differences": [], "source": "user reported", "assumptions": [],
            },
            "confirmation": {"by": "user", "reply": spec["reply"], "at": "2026-12-07T15:00:00+07:00"},
        })
        outcome = run_skill(root, "candidate-match", {
            "job": "trial", "candidates": [{"candidate": name, "text": cv} for name, cv in examples.items()],
        })
        ranking = [item["candidate"] for item in outcome["ranking"]]
        assert ranking == ["B", "A", "C"], (file, ranking)
        assert {row["status"] for row in outcome["ranking"][-1]["criteria"]} == {"Chưa đủ bằng chứng"}
    print(f"{file}: five icon headings, links and trial steps checked; example ranking B > A > C.")
    print(f"{file}: copy without CV C was rejected.")

note = Path("handoff/docs/NOTE-huong-dan-chay-thu.md").read_text(encoding="utf-8")
assert all(f"../../{name}#{spec['anchor']}" in note for name, spec in cases.items())
print("Previous trial-guide path now points to both README sections.")
'@ | python -B -
exit $LASTEXITCODE
~~~

~~~text
README.md: five icon headings, links and trial steps checked; example ranking B > A > C.
README.md: copy without CV C was rejected.
README.vi.md: five icon headings, links and trial steps checked; example ranking B > A > C.
README.vi.md: copy without CV C was rejected.
Previous trial-guide path now points to both README sections.
~~~

### Phép thử offline và mục lục engine

~~~powershell
python -B -m shared.tests.run
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
python -B -m shared.engine.build_arsenal --check
exit $LASTEXITCODE
~~~

~~~text
----------------------------------------------------------------------
Ran 37 tests in 1.263s

OK
ARSENAL indexes are up to date.
~~~

Giả định kỹ thuật: không. Dùng hai README làm nơi đọc hướng dẫn, giữ file ở đường dẫn cũ để người nhận link trước đây tìm được nội dung.

-- codex - 2026-12-07 15:29 ICT (UTC+07:00)

Soát:

- Hai README có đủ 5 đề mục có icon theo chuẩn mục 8, cùng bố cục Anh và Việt; mục chạy thử có câu nhắn mẫu đặt cạnh kết quả cần thấy, ba CV giả, kỳ vọng B → A → C, thử "ok làm đi", tạo ZIP.
- Huy hiệu "37 passed" khớp lần chạy lại. `handoff/docs/NOTE-huong-dan-chay-thu.md` giờ chỉ dẫn tới hai README; link cũ về bài chuyển dự án Prism đã bỏ.
- Kỳ vọng ở README khớp kết quả công cụ khi chạy lại ca giả (xem Soát vòng 2 AH-04).
- Lưu ý: ba CV trong README trùng ca dùng trong phép thử, nên lượt thử của chị user chứng minh luồng chạy, chưa chứng minh chấm tốt ở CV khác. Không chặn.
- Phần chị user làm trên Codex thật chưa đo [RUNTIME UNVERIFIED].

Kết quả: ĐẠT

-- claude - 2026-12-07 15:37 ICT (UTC+07:00)

## HISTORY

### 2026-12-07

Failure: Không có sự cố. Phép kiểm từ chối đúng bản sao hai README khi bỏ ví dụ CV C.

Báo lỗi giả: không

Lessons: Kiểm kết quả chấm bằng chính mẫu chữ đã công khai ở từng ngôn ngữ.

-- codex - 2026-12-07 15:29 ICT (UTC+07:00)
