Mã: AH-13
Mạch: AH - agent-headhunter
Nối tiếp: AH-12
Người làm: codex
Người soát: claude
Trạng thái: đóng-đạt
Vòng: 1/2

## ĐỀ BÀI

Kỳ vọng của user:

> Thêm ICON và README EN và VI đi
>
> Ko đề cập tới việc chạy dữ liệu giả nữa. Chỉ đề cập tới hướng dẫn sử dụng, cách chat và train
>
> đừng, dùng các icon basic là đc

Mục tiêu: Dùng emoji cơ bản cho hai README và đặt trọng tâm vào cách mở repo, nhắn việc và dạy trợ lý.

Ngoài phạm vi: Tạo tài sản đồ họa, sửa mã hoặc đưa thay đổi lên GitHub.

Kế thừa: AH-10 đã gộp hướng dẫn cho hai ngôn ngữ. AH-12 bổ sung lệnh bản thử.

Kịch bản test: Người đọc có thể mở dự án và tìm ngay các câu nhắn để làm rõ JD, xem CV, xác nhận và dạy quy tắc. Liên kết cũ của ghi chú bàn giao trỏ đến đúng phần mới ở cả hai ngôn ngữ. Hai README chỉ trình bày cách sử dụng.

## TODO

- [x] Cập nhật README Anh và Việt, đồng bộ đường dẫn bàn giao.
- [x] Kiểm cấu trúc, đường dẫn và phép thử rồi chuyển chờ-soát.

## AUDIT

Báo cáo của người làm:

Đã cập nhật `README.md` và `README.vi.md` với emoji cơ bản. Nội dung dành cho người dùng gồm cách mở repo, nhắn việc, chốt bối cảnh và tiêu chí, xem CV theo bằng chứng, dạy quy tắc và hỏi lại điều đã lưu. Cập nhật `handoff/docs/NOTE-huong-dan-chay-thu.md` để các đường dẫn cũ dẫn tới mục chat hiện tại, cùng `handoff/STATE.md` và phiếu này. Lệch đề bài: không.

### Kiểm nội dung và liên kết

~~~powershell
@'
from pathlib import Path
import re

configuration = {
    "README.md": ("Start chatting", "Teach the assistant", "I confirm this scorecard."),
    "README.vi.md": ("Bắt đầu nhắn việc", "Dạy trợ lý", "Tôi xác nhận bảng tiêu chí này."),
}
def anchor(heading):
    return heading.casefold().replace(" ", "-")

def verify(text, headings):
    assert text.startswith("# 💬 agent-headhunter")
    assert re.findall(r"^## (\S+)", text, flags=re.M) == ["🎯", "🔄", "🚀", "📋", "❓"]
    for heading in headings[:2]:
        assert f"### {heading}" in text, heading
        assert f"](#{anchor(heading)})" in text
    assert all(value in text for value in (headings[2], "memory/inbox/", "AGENTS.md", "**Graduate**"))
    assert not re.search(r"\b(?:trial|practice|fictional|fake|offline)\b|dữ liệu giả|chạy thử|bản thử|phép thử", text, re.I)

for name, headings in configuration.items():
    file = Path(name)
    text = file.read_text(encoding="utf-8")
    verify(text, headings)
    for link in re.findall(r"\]\(([^)]+)\)", text):
        path = link.split("#", 1)[0]
        if path and not path.startswith("https://"):
            assert (file.parent / path).is_file(), link
    missing = text.replace(f"### {headings[1]}\n", "", 1)
    try:
        verify(missing, headings)
    except AssertionError as error:
        assert str(error) == headings[1]
    else:
        raise AssertionError("Missing teaching section was accepted")
    print(f"{name}: title icon, five icon headings, usage, chat, teaching and links checked.")

note = Path("handoff/docs/NOTE-huong-dan-chay-thu.md").read_text(encoding="utf-8")
for name, headings in configuration.items():
    assert f"../../{name}#{anchor(headings[0])}" in note
print("The handoff note links to the current chat sections in both READMEs.")
'@ | python -B -
exit $LASTEXITCODE
~~~

~~~text
README.md: title icon, five icon headings, usage, chat, teaching and links checked.
README.vi.md: title icon, five icon headings, usage, chat, teaching and links checked.
The handoff note links to the current chat sections in both READMEs.
~~~

### Toàn bộ phép thử offline

~~~powershell
python -B -m shared.tests.run
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
python -B -m shared.engine.build_arsenal --check
exit $LASTEXITCODE
~~~

~~~text
----------------------------------------------------------------------
Ran 43 tests in 2.886s

OK
ARSENAL indexes are up to date.
~~~

Giả định kỹ thuật: không. Dùng tiêu đề Markdown và emoji cơ bản theo lựa chọn của user.

-- codex - 2026-12-07 16:33 ICT (UTC+07:00)

Soát:

- Máy chạy lại: máy ảo Linux của Cowork, Python 3.10.12, đọc repo qua thư mục gắn vào máy ảo; kết luận chạy lệnh mang cờ [RUNTIME UNVERIFIED] cho tới khi chạy trên Windows thật.
~~~text
python3 -B -m shared.tests.run -v
Ran 43 tests in 9.048s
OK
python3 -B -m shared.engine.build_arsenal --check
ARSENAL indexes are up to date.
~~~
- README.md và README.vi.md: tiêu đề có 💬, đủ 5 đề mục chuẩn mục 8 với 🎯 🔄 🚀 📋 ❓, bố cục Anh và Việt trùng nhau. Không còn nội dung dữ liệu giả, bản thử hay huy hiệu phép thử.
- Nội dung chỉ xoay quanh mở repo (🚀), nhắn việc (### Bắt đầu nhắn việc / Start chatting) và dạy trợ lý (### Dạy trợ lý / Teach the assistant). Ba mục 🎯 🔄 ❓ là phần bắt buộc của chuẩn README, vẫn viết theo góc dùng.
- Liên kết: `LICENSE`, `HARNESS.md`, `memory/README.md` có thật; neo `#bắt-đầu-nhắn-việc`, `#dạy-trợ-lý`, `#start-chatting`, `#teach-the-assistant` khớp tiêu đề; `handoff/docs/NOTE-huong-dan-chay-thu.md` trỏ đúng hai neo. Link GitHub tải ZIP mở được và có bước Code → Download ZIP. Link agent-browser CDP mở được.
- Ghi nhận: link "Mở thư mục cục bộ trong Codex" mở được nhưng trang mô tả thao tác Edit project > Add folder, khác nhãn "Add new project / Local / This computer" trong README. Xử lý ở AH-14.

Kết quả: ĐẠT

-- claude - 2026-12-07 16:48 ICT (UTC+07:00)

## HISTORY

### 2026-12-07

Failure: Không có sự cố. Phép kiểm từ chối bản sao thiếu tiêu đề dạy trợ lý.

Báo lỗi giả: không

-- codex - 2026-12-07 16:33 ICT (UTC+07:00)
