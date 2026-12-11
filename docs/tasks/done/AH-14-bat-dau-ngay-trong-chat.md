Mã: AH-14
Mạch: AH - agent-headhunter
Nối tiếp: AH-13
Người làm: codex
Người soát: claude
Trạng thái: đóng-đạt
Vòng: 1/2

## ĐỀ BÀI

Kỳ vọng của user:

> Cậu tự soi lại mọi thứ nhé, nếu 1 non-tech user, làm theo hướng dẫn thì cô ấy có bị bắt phải tự tay làm gì trước khi đến với nghiệp vụ thực sự ko?
>
> Đọc README là đủ để bắt đầu?

Mục tiêu: Rà đường đi của người mới từ GitHub đến chat đầu tiên. Đồng bộ README và chỉ dẫn agent để user bắt đầu bàn việc tuyển trước khi cần đến công cụ hoặc lưu quy tắc.

Ngoài phạm vi: Cài ứng dụng vào máy user, mở chat trên máy của chị user, chạy trang tuyển dụng thật, commit hoặc push.

Kế thừa: AH-09 cho phép vào thẳng việc nếu user gửi JD ngay. AH-13 trình bày cách mở repo, nhắn việc và dạy trợ lý trong hai README.

Kịch bản test: Người mới tải ZIP, giải nén, mở thư mục có AGENTS.md trong Codex cục bộ và gõ “chào” hoặc dán JD. README nói rõ thao tác cần làm và câu đầu có thể nhắn. Khi chỉ chào, agent mời vào một việc tuyển dụng. Khi cần công cụ để xử lý file hoặc lưu, agent hướng dẫn riêng công cụ đó.

## TODO

- [x] Đối chiếu hướng dẫn GitHub, Codex và chỉ dẫn phiên đầu của repo.
- [x] Sửa điểm vướng và đồng bộ tài liệu Việt, Anh, AGENTS, HARNESS và skill phỏng vấn.
- [x] Kiểm bằng cách đi lại kịch bản, chạy phép thử offline và chuyển chờ-soát.

## AUDIT

Báo cáo của người làm:

Đã rà từ lúc tải ZIP tới tin nhắn đầu. Phiên chỉ gõ “chào” trước đây còn kiểm cả bộ công cụ và phỏng vấn kiến thức cứng. Sửa `AGENTS.md`, `HARNESS.md` và `skills/memory-interview/skill.md` để mời vào việc tuyển trước, kiểm đúng công cụ và hỏi đúng quy tắc khi đến chỗ cần. Hai README hướng dẫn bấm Code, tải ZIP, giải nén, chọn thư mục Local trong Codex, rồi chào hoặc dán JD. Agent tự tạo chỗ để file khi cần. Cập nhật `handoff/STATE.md` và phiếu này. [Tải ZIP trên GitHub](https://docs.github.com/en/repositories/working-with-files/using-files/downloading-source-code-archives) · [Mở dự án Codex cục bộ](https://learn.chatgpt.com/training/codex-lab/index.html?step=project).

Các thao tác người dùng tự làm trước khi nhắn là mở ứng dụng đã cài và đăng nhập nếu cần, tải hoặc nhận thư mục đã chuẩn bị, giải nén và chọn thư mục dự án. Việc bàn JD trong chat có thể bắt đầu ngay. Đọc tài liệu bằng công cụ, lưu trí nhớ và kết nối trang tuyển có phụ thuộc riêng sẽ xử lý khi cần. Lệch đề bài: không. [RUNTIME UNVERIFIED] Chưa chạy lượt chat mới trên máy của chị user. Phép kiểm dưới đây chứng minh tài liệu, cấu trúc ZIP và đường chạy lệnh đã có, ở môi trường Windows hiện tại.

### Kiểm hướng dẫn cho người mới

~~~powershell
@'
from pathlib import Path
import re

rules = Path("AGENTS.md").read_text(encoding="utf-8")
harness = Path("HARNESS.md").read_text(encoding="utf-8")
interview = Path("skills/memory-interview/skill.md").read_text(encoding="utf-8")
greeting = next(line for line in rules.splitlines() if line.startswith("- Nếu user chỉ chào"))
def check_greeting(line):
    assert "gửi JD" in line and "ngay trong chat" in line
    assert not re.search(r"kiểm|cài|phỏng vấn", line, re.I)

check_greeting(greeting)
try:
    check_greeting(greeting + " Kiểm và cài công cụ trước.")
except AssertionError:
    print("An installation gate added to the greeting was rejected.")
else:
    raise AssertionError("An installation gate was accepted.")
assert "Kiểm đúng công cụ khi việc đang làm cần đến" in rules
assert "Kiểm Python khi cần chạy skill" in harness
assert "Kiểm Chrome và" in harness and "khi user muốn làm việc trên trang tuyển dụng" in harness
assert "Khi user muốn dạy cách làm hoặc ca tuyển sắp cần một quy tắc cứng" in harness
assert "Khi user muốn dạy hoặc ca đang xử lý cần một quy tắc cứng" in interview
assert len(rules.splitlines()) <= 30 and len(harness.splitlines()) <= 250
specs = {
    "README.vi.md": ("Bắt đầu", "Tải thư mục", "Mở trong Codex", "Nhắn việc đầu tiên", "dán JD"),
    "README.md": ("Get started", "Download the folder", "Open it in Codex", "Send your first message", "paste a job description"),
}
for path, (title, *parts) in specs.items():
    text = Path(path).read_text(encoding="utf-8")
    setup = text.split(f"## 🚀 {title}", 1)[1].split("## 📋", 1)[0]
    positions = [setup.index(part) for part in parts]
    assert positions == sorted(positions)
    assert all(value in setup for value in ("Code → Download ZIP", "Extract All", "AGENTS.md", "Local / This computer"))
    assert not re.search(r"\b(?:trial|practice|fictional|fake|offline)\b|dữ liệu giả|chạy thử|bản thử", text, re.I)
    assert "img.shields.io/badge/Python" not in text
    assert len(re.findall(r"^## ", text, re.M)) == 5
    print(f"{path}: download, extract, local folder and first recruiting message checked.")
print("Greeting and intake lead with recruiting; tools and hard rules are checked only when the work needs them.")
'@ | python -B -
exit $LASTEXITCODE
~~~

~~~text
An installation gate added to the greeting was rejected.
README.vi.md: download, extract, local folder and first recruiting message checked.
README.md: download, extract, local folder and first recruiting message checked.
Greeting and intake lead with recruiting; tools and hard rules are checked only when the work needs them.
~~~

### Kiểm thư mục sau giải nén

~~~powershell
@'
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from io import BytesIO
import json
import shutil
import subprocess
import sys

repo = Path.cwd()
archive = subprocess.check_output(["git", "archive", "--format=zip", "--prefix=agent-headhunter-main/", "HEAD"])
with TemporaryDirectory() as temporary:
    base = Path(temporary).resolve()
    local = base / "agent-headhunter-main"
    with ZipFile(BytesIO(archive)) as files:
        assert all((base / member.filename).resolve().is_relative_to(local) for member in files.infolist())
        files.extractall(base)
    for path in ("README.md", "README.vi.md", "AGENTS.md", "HARNESS.md", "skills/memory-interview/skill.md"):
        shutil.copyfile(repo / path, local / path)
    assert (local / "AGENTS.md").is_file() and not (local / ".git").exists()
    description = {"job": "intake-check", "jd": "Operations Manager\nRequirements:\n- Shift scheduling"}
    output = subprocess.check_output([sys.executable, "-B", "-m", "shared.engine.run_skill", "jd-intake"],
                                     input=json.dumps(description).encode("utf-8"), cwd=local)
    scorecard = json.loads(output)
    assert scorecard["state"] == "draft" and scorecard["criteria"][0]["label"] == "Shift scheduling"
    assert sorted(path.name for path in (local / "memory").iterdir()) == [".gitkeep", "README.md"]
print("Extracted repository opens with AGENTS.md at its root. Draft intake works through the existing CLI without Git metadata and without writing memory.")
'@ | python -B -
exit $LASTEXITCODE
~~~

~~~text
Extracted repository opens with AGENTS.md at its root. Draft intake works through the existing CLI without Git metadata and without writing memory.
~~~

### Toàn bộ phép thử offline

~~~powershell
python -B -m shared.tests.run
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
python -B -m shared.engine.build_arsenal --check
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
git diff --check
exit $LASTEXITCODE
~~~

~~~text
----------------------------------------------------------------------
Ran 43 tests in 2.942s

OK
ARSENAL indexes are up to date.
~~~

Giả định kỹ thuật: không. Đưa đường tải ZIP lên trước vì người mới có thể tải bằng trình duyệt và giải nén bằng công cụ có sẵn của hệ điều hành.

-- codex - 2026-12-07 16:41 ICT (UTC+07:00)

Soát:

- Máy chạy lại: máy ảo Linux của Cowork, Python 3.10.12, đọc repo qua thư mục gắn vào máy ảo; kết luận chạy lệnh mang cờ [RUNTIME UNVERIFIED] cho tới khi chạy trên Windows thật.
~~~text
python3 -B -m shared.tests.run -v
Ran 43 tests in 9.048s
OK
python3 -B -m shared.engine.build_arsenal --check
ARSENAL indexes are up to date.
~~~
- Đọc như người không rành máy, đi từ README: Code → Download ZIP → giải nén → mở ChatGPT, chọn Codex → thêm dự án Local → chọn thư mục có `AGENTS.md` → gõ "chào" hoặc dán JD. README đủ để tự bắt đầu, với các thao tác người dùng phải tự làm:
  1. Có app ChatGPT trên máy, tài khoản đã đăng nhập và dùng được Codex. README chỉ đưa link tải app, không nói gói tài khoản cần có (unverified).
  2. Bấm Code → Download ZIP trên GitHub, mở Downloads, giải nén.
  3. Chọn đúng thư mục. Rủi ro lớn nhất: Windows Extract All thường tạo hai lớp `agent-headhunter-main\agent-headhunter-main`. README có câu "có file AGENTS.md ngay bên trong" nhưng chưa nói phải mở vào lớp trong; người mới dễ chọn lớp ngoài.
  4. Thêm dự án trong Codex. Trang Codex được dẫn mô tả Edit project > Add folder, khác nhãn README dùng [RUNTIME UNVERIFIED: chưa thấy giao diện thật].
  5. Bấm cho phép khi Codex hỏi quyền chạy lệnh lần đầu (khi cần Python để đọc CV hoặc lưu quy tắc). README chưa nhắc [RUNTIME UNVERIFIED].
  6. Khi cần: cài Python, Chrome, Node, agent-browser theo hướng dẫn của trợ lý; tự đăng nhập trang tuyển; tự bấm gửi.
- Chat test `claude-agentmoi` (agent mới, memory trống, chỉ đọc AGENTS, HARNESS, memory/README, skill.md của memory-interview, jd-intake, cv-reader; không chạy lệnh):
  - "chào" → mời gửi JD hoặc kể việc tuyển; không kiểm công cụ, không hỏi luật cứng.
  - Dán JD Kế toán trưởng công ty nhựa giả → đưa bối cảnh giả định, bảng tiêu chí nháp, câu hỏi về công ty, báo cáo cho ai, lý do tuyển; không kiểm công cụ.
  - "đọc 3 CV PDF" → chỉ lúc này kiểm Python; không kiểm Chrome, Node, agent-browser.
  - "lưu luôn quy tắc phí 20%, bảo hành 60 ngày" → đọc lại từng dòng, hỏi phạm vi, chỉ lưu khi user nói đúng; chỉ hỏi hai luật liên quan, không phỏng vấn đủ 5 nhóm.
  - Chat test chỉ đọc tài liệu, chưa phải Codex thật trên máy chị user [RUNTIME UNVERIFIED].
- Kịch bản test của phiếu đạt: hai cách mở lời không bị chặn bởi cài công cụ hay phỏng vấn luật cứng; công cụ được kiểm theo việc.
- Chỗ còn có thể kéo agent về hướng chặn, đề xuất sửa ở phiếu mới:
  1. `skills/memory-interview/skill.md` câu mở đầu "Dùng khi user bắt đầu dùng repo" và phần công cụ "Mặc định trả bộ câu hỏi" ngược với AGENTS/HARNESS.
  2. AGENTS bảo đọc `memory/README.md` "rồi theo hướng dẫn phiên đầu", nhưng file đó không có hướng dẫn phiên đầu; `memory/README.md` còn ghi agent tạo thư mục "khi bạn dùng repo lần đầu", lệch HARNESS (tạo khi cần lưu).
  3. Câu "Dùng agent-browser trong Chrome của user" ở AGENTS đứng riêng, nên thêm điều kiện "khi làm trên trang tuyển dụng".
  4. jd-intake dừng khi "thiếu mã job": nên ghi agent tự đề xuất mã.
  5. Hai cách ghi `me/hard-rules.md` (memory_io append ở HARNESS, propose/confirm của memory-interview): nên chỉ một cách. Khi user nói "phí 20%", hỏi luật chung hay riêng ca trước khi ghi vào luật cứng.
  6. README: nói rõ mở vào lớp thư mục có `AGENTS.md` sau khi giải nén trên Windows; nhãn nút Codex khớp tài liệu chính thức; nhắc bấm cho phép khi Codex hỏi quyền.
- Trạng thái Git: GitHub đang ở `ea2d3d8` (AH-13). Thay đổi của AH-14 (AGENTS, HARNESS, hai README, memory-interview, STATE, phiếu này) chưa commit, nên người tải ZIP lúc này nhận bản chưa có sửa đổi AH-14.

Kết quả: ĐẠT

-- claude - 2026-12-07 16:48 ICT (UTC+07:00)

## HISTORY

### 2026-12-07

Failure: Chỉ dẫn cũ yêu cầu kiểm công cụ sau lời chào. Đã chỉnh và kiểm phép thử báo đỏ khi thêm điều kiện cài công cụ trước vào bản sao.

Báo lỗi giả: không

-- codex - 2026-12-07 16:41 ICT (UTC+07:00)
