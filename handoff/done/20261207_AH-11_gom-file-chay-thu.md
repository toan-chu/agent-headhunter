Mã: AH-11
Mạch: AH - agent-headhunter
Nối tiếp: AH-10
Người làm: codex
Người soát: claude
Trạng thái: đóng-đạt
Vòng: 1/2

## ĐỀ BÀI

Kỳ vọng của user:

> Các chạy thử, file thừa ko lên git, gom hết vào handoff để tôi xóa sau nhé. Cho prompt để Claude kiểm.

Mục tiêu: Rà file sinh ra khi chạy thử, gom các bản dùng thử và file tạm dưới một thư mục trong handoff và đặt Git bỏ qua thư mục đó. Cập nhật hướng dẫn để lần thử sau cũng dùng đúng chỗ và đưa prompt soát cho claude.

Ngoài phạm vi: Xóa file, commit, push hoặc thao tác trên trang tuyển dụng thật.

Kế thừa: Hai README đang hướng dẫn chạy thử từ ba CV giả và một JD. Bộ phép thử offline dùng dữ liệu giả để claude có thể chạy lại.

Kịch bản test: Từ README Việt và Anh, người thử biết mở bản riêng dưới handoff. Khi tạo ZIP, ảnh, bản thử hoặc file nháp ở đó, các file không xuất hiện trong danh sách chuẩn bị đưa vào Git. user có thể xem và tự xóa một thư mục sau khi thử.

## TODO

- [x] Rà file rời và tạo chỗ gom riêng dưới handoff.
- [x] Cập nhật hướng dẫn, chốt Git và chạy phép thử.
- [x] Chuyển chờ-soát và đưa prompt cho claude.

## AUDIT

Báo cáo của người làm:

Đã rà tên file trong cây có thể đưa vào Git và trong hai thư mục handoff chứa ảnh và hồ sơ cũ. Không tìm thấy file tạm rời để chuyển. Tạo thư mục cục bộ `handoff/archive/chay-thu/` và thêm chính thư mục đó vào `.gitignore`. Cập nhật `handoff/RULES.md`, hai README, `shared/tests/test_scaffold.py`, `handoff/STATE.md` và phiếu này. Hướng dẫn mở từng bản thử bên dưới thư mục trên với trí nhớ riêng ban đầu và dữ liệu giả. user tự dọn sau khi xem. Lệch đề bài: không. Câu hỏi treo cho user: không. [RUNTIME UNVERIFIED] Lượt thử của chị user trong Codex thật vẫn theo dõi ở AH-01.

### Chạy CLI trong một bản thử tạm

~~~powershell
@'
from pathlib import Path
import json
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

repo = Path.cwd().resolve()
shelf = (repo / "handoff/archive/chay-thu").resolve()
assert shelf.is_relative_to(repo / "handoff/archive")
with TemporaryDirectory(prefix="check-", dir=shelf) as directory:
    trial = Path(directory).resolve()
    assert trial.is_relative_to(shelf)
    for file in ("AGENTS.md", "CLAUDE.md", "HARNESS.md", "config/settings.example.json", "memory/README.md"):
        target = trial / file
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(repo / file, target)
    shutil.copytree(repo / "shared/engine", trial / "shared/engine", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(repo / "skills", trial / "skills", ignore=shutil.ignore_patterns("tests", "__pycache__"))
    def run(skill, payload):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        result = subprocess.check_output([sys.executable, "-B", "-m", "shared.engine.run_skill", skill],
                                         cwd=trial, input=data)
        return json.loads(result)
    run("memory-interview", {"action": "confirm", "category": "fee", "reply": "đúng", "rule": "Dữ liệu giả"})
    pack = {
        "manifest": {"format_version": 1, "name": "trial-pack", "date": "2026-12-07",
                     "language": "vi", "niche": "logistics", "content_types": ["lesson"]},
        "notes": {"lesson.md": "Bài học giả"}, "remove": [],
    }
    preview = run("case-debrief", {"action": "preview", **pack})
    result = run("case-debrief", {"action": "share", "approved": True, "preview_id": preview["preview_id"], **pack})
    receipt = trial / "trial-log.txt"
    receipt.write_text("offline trial", encoding="utf-8")
    artifacts = [trial / "memory/me/hard-rules.md", trial / result["zip"], receipt]
    assert all(path.is_file() and path.resolve().is_relative_to(shelf) for path in artifacts)
    relative = [path.relative_to(repo).as_posix() for path in artifacts]
    output = subprocess.check_output(["git", "check-ignore", "--no-index", "--", *relative], cwd=repo)
    assert output.decode("utf-8").splitlines() == relative
    assert not subprocess.check_output(["git", "ls-files", "--", "handoff/archive/chay-thu"], cwd=repo)
    assert not subprocess.check_output(["git", "ls-files", "--others", "--exclude-standard", "--",
                                        "handoff/archive/chay-thu"], cwd=repo)
print("Temporary trial copy: fictional rule, ZIP, and log stayed in the trial folder and were ignored by Git.")
'@ | python -B -
exit $LASTEXITCODE
~~~

~~~text
Temporary trial copy: fictional rule, ZIP, and log stayed in the trial folder and were ignored by Git.
~~~

### Phép thử Git và toàn bộ bộ kiểm offline

~~~powershell
python -B -m shared.tests.run
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
python -B -m shared.engine.build_arsenal --check
exit $LASTEXITCODE
~~~

~~~text
----------------------------------------------------------------------
Ran 37 tests in 1.129s

OK
ARSENAL indexes are up to date.
~~~

### Bỏ thử luật bỏ qua thư mục chạy thử

~~~powershell
@'
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

rule = "/handoff/archive/chay-thu/\n"
source = Path(".gitignore").read_text(encoding="utf-8")
assert source.count(rule) == 1
with TemporaryDirectory() as directory:
    root = Path(directory)
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    (root / ".gitignore").write_text(source.replace(rule, ""), encoding="utf-8")
    result = subprocess.run(["git", "check-ignore", "--no-index", "--",
                             "handoff/archive/chay-thu/session/photo.png"], cwd=root)
    assert result.returncode == 1
    print("Removing the archive rule exposed the synthetic trial image to Git.")
'@ | python -B -
exit $LASTEXITCODE
~~~

~~~text
Removing the archive rule exposed the synthetic trial image to Git.
~~~

Giả định kỹ thuật:

[GIẢ ĐỊNH KỸ THUẬT] Giữ bản thử dưới một đường dẫn `handoff/archive/chay-thu/` bị Git bỏ qua và mở mỗi lần thử như một dự án cục bộ riêng.
Vì sao chọn: Các lệnh chạy dùng thư mục dự án hiện tại cho trí nhớ, file tạm và kết quả. Bản riêng đưa toàn bộ đầu ra vào một chỗ để user tự dọn.
Sai thì làm lại: Chuyển hướng dẫn và bộ kiểm sang thư mục thử mới, rồi giữ nguyên các bản đã sinh ở chỗ cũ để user kiểm.

-- codex - 2026-12-07 15:34 ICT (UTC+07:00)

Soát:

- Đọc `.gitignore` (dòng 6 `/handoff/archive/chay-thu/`), bảng chỗ đặt trong `handoff/RULES.md`, mục chạy thử trong hai README: cả hai bảo mở một bản thử riêng dưới `handoff/archive/chay-thu/`, làm mọi bước và lưu ảnh, file tạm trong bản đó.
- Máy chạy lại: máy ảo Linux của Cowork, Python 3.10.12, đọc repo qua thư mục gắn vào máy ảo; kết luận chạy lệnh mang cờ [RUNTIME UNVERIFIED] cho tới khi chạy trên Windows thật.
~~~text
python3 -B -m shared.tests.run -v
Ran 37 tests in 4.126s
OK
python3 -B -m shared.engine.build_arsenal --check
ARSENAL indexes are up to date.
~~~
- Tự dựng bản thử `handoff/archive/chay-thu/claude-soat-ah11/` giống cách của codex (AGENTS, CLAUDE, HARNESS, cấu hình mẫu, `memory/README.md`, `shared/engine`, `skills` bỏ tests). Dữ liệu giả: 3 CV TXT, ảnh `anh-chup-gia.png`, log `nhat-ky-thu.log`. Chạy cv-reader trực tiếp trong bản thử: `memory/candidates/index.json` và `.local/workspace-lock.sqlite3` sinh ra trong bản thử. Chạy trọn ca trên đĩa máy ảo rồi chép scorecard và `memory/share/trial-pack.zip` (gồm `manifest.json`, `lesson.md`) vào bản thử để kiểm Git.

~~~text
git check-ignore -v handoff/archive/chay-thu/claude-soat-ah11/memory/inbox/cv-b.txt .../memory/share/trial-pack.zip .../anh-chup-gia.png
  .../nhat-ky-thu.log .../memory/jobs/kho-lanh-pn/scorecard.json .../.local/workspace-lock.sqlite3 .../AGENTS.md
  -> cả 7 dòng: .gitignore:6:/handoff/archive/chay-thu/
git ls-files -- handoff/archive/chay-thu                                   -> 0 file
git ls-files --others --exclude-standard -- handoff/archive/chay-thu      -> 0 file
find memory -type f (repo chính)                                           -> chỉ memory/.gitkeep, memory/README.md
~~~

- Đạt kịch bản: file của bản thử nằm trong bản thử, Git bỏ qua, trí nhớ repo chính không bị chạm, user dọn bằng cách xóa một thư mục.
- Phát hiện, không chặn:
  1. Việc tạo bản thử đang nhờ agent làm theo một câu lệnh bằng lời. Agent có thể chép thừa (ví dụ `memory/` thật hoặc `.git`) hoặc chép thiếu. Đề xuất một lệnh cố định, ví dụ `python -B -m shared.engine.trial new`, làm đúng phần chép như đoạn kiểm của codex, và README gọi lệnh đó.
  2. Bản thử nằm trong repo chính nên Codex có thể nạp cả `AGENTS.md` của repo chính lẫn của bản thử, và nhìn thấy cây thư mục repo chính. Hai file đang giống nhau nên chưa gây lệch, cần xem trong lượt chạy của chị user [RUNTIME UNVERIFIED].
  3. Chuẩn mục 7 coi `archive/` là hồ sơ không ai đọc; ở đây user chủ động yêu cầu gom vào handoff để tự xóa, nên chấp nhận.
- Bản thử `handoff/archive/chay-thu/claude-soat-ah11/` của claude để lại cho user tự xóa, Git đã bỏ qua.

Kết quả: ĐẠT

-- claude - 2026-12-07 15:37 ICT (UTC+07:00)

## HISTORY

### 2026-12-07

Failure: Phép thử Git báo đỏ khi thiếu luật bỏ qua thư mục. Sau khi thêm luật, 37 phép thử đạt.

Báo lỗi giả: không

Lessons: Mở bản thử ở thư mục riêng để các công cụ ghi file tương đối vào đúng chỗ.

-- codex - 2026-12-07 15:34 ICT (UTC+07:00)
