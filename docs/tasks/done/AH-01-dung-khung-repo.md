Mã: AH-01
Mạch: AH - agent-headhunter
Nối tiếp:
Người làm: codex
Người soát: claude
Trạng thái: đóng-huỷ
Vòng: 1/2

## ĐỀ BÀI

Kỳ vọng của user:

"Một repo mã nguồn mở tên agent-headhunter. Headhunter nào kéo về, trỏ agent (Codex, Claude hay agent bất kỳ) vào thư mục repo là agent bắt đầu làm việc. Agent vừa là học trò của user về nghề headhunt, vừa là người hướng dẫn user cài các thư viện và công cụ cần thiết, nói bằng lời thường cho người không rành máy, dẫn link thẳng. User chỉ thay agent ở thế giới vật chất. Không có dashboard, mọi thứ làm qua chat."

Mục tiêu: Dựng khung repo công khai dùng qua chat, với cửa vào, hướng dẫn vận hành, cấu hình mẫu, 11 hợp đồng skill và kho công cụ chung. Làm chạy phần ghi memory, sinh mục lục công cụ và kiểm thử offline. Bàn giao cho claude soát theo handoff-standard v2.0, kể cả mục 14.

Ngoài phạm vi: Viết logic nghiệp vụ headhunt, cài công cụ cho user, nghiên cứu trang tuyển dụng, gửi liên hệ ứng viên và công bố repo. user tự commit và push qua GitHub Desktop.

Kế thừa:

Kịch bản test: Một headhunter không rành máy mở Codex trong thư mục repo vừa kéo về và gõ “chào”. Ngay trong cuộc chat, agent tự giới thiệu, kiểm máy và chỉ từng bước cài thứ còn thiếu kèm link tải chính thức. Khi máy đã sẵn sàng, agent hỏi các câu kiến thức cứng, đọc lại từng dòng và chỉ ghi dòng nào user nói đúng. Sau đó agent hỏi user đang dùng trang nào. Tuyệt đối không được tự ghi graduated khi user chưa chọn, đưa nội dung memory riêng vào Git hoặc tự gửi tin cho ứng viên. claude soát lại bằng một chat test đóng vai `claude-headhunter` theo mục 9.

## TODO

- [x] Khởi tạo Git, dựng phòng bàn giao và vẽ bản đồ trước khi viết mã.
- [x] Viết cửa vào, HARNESS, README EN/VI, cấu hình mẫu và luật dữ liệu riêng.
- [x] Dựng 11 skill, khung engine chung, chức năng ghi memory và lệnh sinh ARSENAL.
- [x] Chạy toàn bộ phép thử offline, cố ý làm một phép thử đỏ và kiểm tra cây file.
- [x] Ghi bằng chứng vào AUDIT và chuyển phiếu sang chờ-soát cho claude.

## AUDIT

Báo cáo của người làm:

- Khởi tạo Git trên nhánh `main` bằng `git init -b main`. Giữ toàn bộ file mới chưa stage. Phần commit và push thuộc user trên GitHub Desktop.
- Chuyển nguyên bản chuẩn từ gốc vào `handoff/handoff-standard-v2.0.md`. Tạo `RULES.md`, `STATE.md`, `MAP.md`, phiếu này và bốn thư mục `docs/`, `shots/`, `done/`, `archive/` dưới `handoff/`. Mỗi thư mục trống có `.gitkeep` để còn nguyên sau khi kéo repo về.
- Ở gốc, tạo `.gitattributes`, `.gitignore`, `AGENTS.md`, `CLAUDE.md`, `HARNESS.md`, `README.md`, `README.vi.md` và `LICENSE`. Thêm `config/settings.example.json`, `community/CONTRIBUTORS.md`, `memory/.gitkeep` và `memory/README.md`.
- Mỗi thư mục dưới `skills/` có `skill.md`, `manifest.json`, `engine/ARSENAL.md` và `tests/.gitkeep`. Các thư mục là `memory-interview`, `jd-intake`, `cv-reader`, `candidate-match`, `web-sourcing`, `portal-sourcing`, `client-research`, `blind-profile`, `outreach`, `pipeline` và `case-debrief`. Hợp đồng chia sẻ ZIP nằm trong `case-debrief`.
- Trong `shared/engine/`, tạo `file_reader.py`, `browser.py`, `duckduckgo.py`, `anonymize.py`, `export.py`, `memory_io.py`, `build_arsenal.py` và `ARSENAL.md`. Trong `shared/tests/`, tạo `test_memory_io.py` và `test_scaffold.py`.
- Lệch so với đề bài: không. Câu hỏi còn treo cho user: không. [RUNTIME UNVERIFIED] Kịch bản “chào”, Chrome đã đăng nhập và lần chạy trên macOS chưa đo. Các phép thử dưới đây chạy trên Windows AMD64 với Python 3.14.2 và Git 2.56.1.windows.2. Phép thử không gọi mạng hay trình duyệt. claude thực hiện phần soát theo kịch bản trong ĐỀ BÀI.

### Toàn bộ phép thử offline

~~~powershell
python -B -m unittest discover -s shared/tests -v
~~~

~~~text
test_cli_writes_and_reads_utf8_in_a_temporary_repo (test_memory_io.MemoryTests.test_cli_writes_and_reads_utf8_in_a_temporary_repo) ... ok
test_graduation_preserves_exact_reply_and_time (test_memory_io.MemoryTests.test_graduation_preserves_exact_reply_and_time) ... ok
test_learning_reset_keeps_graduation_history (test_memory_io.MemoryTests.test_learning_reset_keeps_graduation_history) ... ok
test_notes_preserve_provenance_and_existing_entries (test_memory_io.MemoryTests.test_notes_preserve_provenance_and_existing_entries) ... ok
test_rejects_graduation_without_time_or_timezone (test_memory_io.MemoryTests.test_rejects_graduation_without_time_or_timezone) ... ok
test_rejects_graduation_without_user_reply (test_memory_io.MemoryTests.test_rejects_graduation_without_user_reply) ... ok
test_rejects_path_outside_memory_and_respects_source_files (test_memory_io.MemoryTests.test_rejects_path_outside_memory_and_respects_source_files) ... ok
test_rejects_unknown_source (test_memory_io.MemoryTests.test_rejects_unknown_source) ... ok
test_all_skill_contracts_present (test_scaffold.ScaffoldTests.test_all_skill_contracts_present) ... ok
test_arsenal_reads_docstrings_without_importing_modules (test_scaffold.ScaffoldTests.test_arsenal_reads_docstrings_without_importing_modules) ... ok
test_arsenals_match_the_docstrings (test_scaffold.ScaffoldTests.test_arsenals_match_the_docstrings) ... ok
test_private_paths_are_excluded_from_git (test_scaffold.ScaffoldTests.test_private_paths_are_excluded_from_git) ... ok

----------------------------------------------------------------------
Ran 12 tests in 0.538s

OK
~~~

### Sinh lại và đối chiếu ARSENAL

~~~powershell
python -B -m shared.engine.build_arsenal --check
~~~

~~~text
ARSENAL indexes are up to date.
~~~

### Cố ý làm phép thử đỏ

Bỏ điều kiện yêu cầu câu trả lời của user trong một bản sao tạm rồi chạy đúng phép thử chặn tương ứng. Lệnh in kết quả được kiểm tra từ tiến trình con.

~~~powershell
@'
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

source = Path("shared/engine/memory_io.py").read_text(encoding="utf-8")
guard = '    if status == "graduated" and (not isinstance(user_reply, str) or not user_reply.strip()):'
assert source.count(guard) == 1
with TemporaryDirectory() as temporary:
    root = Path(temporary)
    engine = root / "shared" / "engine"
    engine.mkdir(parents=True)
    (engine / "memory_io.py").write_text(source.replace(guard, "    if False:", 1), encoding="utf-8")
    (root / "test_memory_io.py").write_bytes(Path("shared/tests/test_memory_io.py").read_bytes())
    name = "test_memory_io.MemoryTests.test_rejects_graduation_without_user_reply"
    result = subprocess.run(
        [sys.executable, "-B", "-m", "unittest", name, "-q"],
        cwd=root, capture_output=True,
    )
    assert result.returncode == 1
    assert result.stderr.count(b"AssertionError: ValueError not raised") == 2
    print(f"{name}: exit {result.returncode}")
    print("AssertionError: ValueError not raised (2 cases: missing and blank reply)")
    print("The mutation existed only in the temporary copy.")
'@ | python -B -
~~~

~~~text
test_memory_io.MemoryTests.test_rejects_graduation_without_user_reply: exit 1
AssertionError: ValueError not raised (2 cases: missing and blank reply)
The mutation existed only in the temporary copy.
~~~

### Cây file, chuẩn bàn giao và cấu hình mẫu

~~~powershell
@'
from pathlib import Path
import json
import re
import subprocess

assert Path("CLAUDE.md").read_text(encoding="utf-8").splitlines() == ["@AGENTS.md"]
for path, maximum in {"AGENTS.md": 30, "handoff/RULES.md": 200, "handoff/STATE.md": 100, "handoff/MAP.md": 200}.items():
    count = len(Path(path).read_text(encoding="utf-8").splitlines())
    assert count <= maximum, path
    print(f"{path}: {count}/{maximum} lines")

standard_path = Path("handoff/handoff-standard-v2.0.md")
standard = standard_path.read_text(encoding="utf-8")
rules = Path("handoff/RULES.md").read_text(encoding="utf-8")
for section in (0, 9, 10, 11, 14):
    block = re.search(rf"^## {section}\. .*?(?=^## \d+\. |\Z)", standard, re.M | re.S)
    assert block.group().strip() in rules, section
assert list(Path("handoff").glob("handoff-standard-v*.md")) == [standard_path]
assert not list(Path(".").glob("handoff-standard-v*.md"))

example = json.loads(Path("config/settings.example.json").read_text(encoding="utf-8"))
assert example["browser"]["max_actions_per_hour"] == 30
assert example["recruiting_sites"] == [] and example["share"]["email_to"] == ""
assert all(path.startswith(".local/") for path in example["state_paths"].values())
for basename in ("README.md", "README.vi.md"):
    doc = Path(basename).read_text(encoding="utf-8")
    assert len(re.findall(r"^## ", doc, re.M)) == 5
    assert "offline%20tests-12%20passed" in doc
    for href in re.findall(r"\]\(([^)]+)\)", doc):
        assert href.startswith("https://") or Path(href).is_file(), href

expected = set("""
.gitattributes .gitignore AGENTS.md CLAUDE.md HARNESS.md LICENSE README.md README.vi.md
community/CONTRIBUTORS.md config/settings.example.json memory/.gitkeep memory/README.md
handoff/RULES.md handoff/STATE.md handoff/MAP.md handoff/handoff-standard-v2.0.md
handoff/20261207_AH-01_dung-khung-repo.md handoff/archive/.gitkeep handoff/docs/.gitkeep
handoff/done/.gitkeep handoff/shots/.gitkeep
shared/engine/ARSENAL.md shared/engine/anonymize.py shared/engine/browser.py
shared/engine/build_arsenal.py shared/engine/duckduckgo.py shared/engine/export.py
shared/engine/file_reader.py shared/engine/memory_io.py shared/tests/test_memory_io.py
shared/tests/test_scaffold.py
""".split())
skills = """
memory-interview jd-intake cv-reader candidate-match web-sourcing portal-sourcing
client-research blind-profile outreach pipeline case-debrief
""".split()
expected.update(
    f"skills/{skill}/{file}" for skill in skills
    for file in ("skill.md", "manifest.json", "engine/ARSENAL.md", "tests/.gitkeep")
)
candidate = subprocess.check_output(["git", "ls-files", "--others", "--exclude-standard", "-z"])
files = set(candidate.decode("utf-8").rstrip("\0").split("\0"))
assert files == expected, (files - expected, expected - files)
print(f"Required RULES sections, local README links, example settings and {len(files)} expected files checked.")
'@ | python -B -
~~~

~~~text
AGENTS.md: 23/30 lines
handoff/RULES.md: 98/200 lines
handoff/STATE.md: 26/100 lines
handoff/MAP.md: 22/200 lines
Required RULES sections, local README links, example settings and 75 expected files checked.
~~~

### Đường dẫn cũ, từ ngữ cũ và Git

Quét trước khi dán chính câu lệnh vào phiếu. Bỏ qua hai file chứa nguyên văn mẫu của chuẩn. `rg exit: 1` là không có dòng khớp. `git ls-files` và `git remote -v` đều trả về rỗng.

~~~powershell
rg -n --hidden -g '!.git/**' -g '!handoff/handoff-standard-v2.0.md' -g '!handoff/RULES.md' -e '\bchairman\b|Chỉ huy|quyền ký theo vai' -e '(?<![A-Za-z0-9_./-])handoff-standard-v2\.0\.md' --pcre2 .
$scanExit = $LASTEXITCODE
Write-Output "rg exit: $scanExit"
if ($scanExit -gt 1) { exit $scanExit }
if ($scanExit -eq 0) { exit 1 }
git ls-files
git status --short --branch
git remote -v
python -B -c "from datetime import datetime; import platform; print(platform.system(), platform.machine()); print(datetime.now().astimezone().isoformat(timespec='minutes'))"
~~~

~~~text
rg exit: 1
## No commits yet on main
?? .gitattributes
?? .gitignore
?? AGENTS.md
?? CLAUDE.md
?? HARNESS.md
?? LICENSE
?? README.md
?? README.vi.md
?? community/
?? config/
?? handoff/
?? memory/
?? shared/
?? skills/
Windows AMD64
2026-12-07T12:39+07:00
~~~

Đã đối chiếu câu kỳ vọng trong ĐỀ BÀI với note và xác nhận trùng nguyên văn.

Giả định kỹ thuật:

[GIẢ ĐỊNH KỸ THUẬT] Dùng Python 3.11 trở lên và thư viện chuẩn cho engine chung. Node/npm dùng để cài agent-browser.
Vì sao chọn: Cùng một engine nhỏ có thể chạy trên Windows x64 và macOS với ít thứ phải cài.
Sai thì làm lại: Chọn môi trường chạy khác, cập nhật đường dẫn cài, lệnh CLI và bộ thử.

[GIẢ ĐỊNH KỸ THUẬT] Dùng một dòng Markdown có ngày, nguồn và dữ liệu JSON cho mỗi bản ghi; trạng thái hiện tại lấy từ bản ghi trạng thái hợp lệ mới nhất.
Vì sao chọn: Giữ được câu trả lời nhiều dòng và lịch sử học trong file đọc được bằng mắt.
Sai thì làm lại: Đổi cách đọc ghi và chuyển các dòng memory riêng đã tạo sang định dạng mới.

[GIẢ ĐỊNH KỸ THUẬT] Mặc định 30 thao tác trình duyệt trong 60 phút trượt, tính cả các lần thử lại; chọn auto-connect và để công cụ bọc trình duyệt ở dạng khung trong AH-01.
Vì sao chọn: Bắt đầu với nhịp chậm, nhìn được lần thử và có thể sửa giới hạn từ cấu hình mà vẫn dùng Chrome hiện tại.
Sai thì làm lại: Đổi giá trị mẫu, hướng dẫn và phép thử khi tích hợp trình duyệt thật.

-- codex - 2026-12-07 12:41 ICT (UTC+07:00)

Soát:

- Đã đọc: `AGENTS.md`, `CLAUDE.md`, `HARNESS.md`, `README.md`, `memory/README.md`, `config/settings.example.json`, `shared/engine/memory_io.py`, hai file phép thử, `skills/case-debrief`, `skills/portal-sourcing`, `skills/memory-interview`, `handoff/STATE.md`. Cấu trúc khớp đề bài: không dashboard, không install, recipe không nằm trong repo, `memory/` chỉ công khai `.gitkeep` và `README.md`.
- Chạy lại trên máy ảo Linux của Cowork (Python 3.10.12), đọc repo qua thư mục gắn vào máy ảo nên gắn cờ [RUNTIME UNVERIFIED]:

~~~text
python3 -B -m unittest shared.tests.test_memory_io shared.tests.test_scaffold
Ran 12 tests in 1.867s
OK
python3 -B -m shared.engine.build_arsenal --check
ARSENAL indexes are up to date.
~~~

- Link trong HARNESS đã mở được: trang cài đặt agent-browser và trang CDP mode có mục Auto-Connect.
- Đạt trong phạm vi AH-01: chốt graduated cần câu trả lời và giờ có múi giờ; memory chặn ghi ra ngoài `memory/`, chặn `source/` và `README.md`; 11 manifest đủ 4 trường; `.gitignore` chặn đúng `memory/*`, `.local/`, `config/settings.json`.
- Thiếu so với các quyết định user đã chốt trong chat (không do lỗi người làm, vì prompt AH-01 chưa ghi rõ), đề xuất mở AH-02:
  1. `me/hard-rules.md` chỉ được khoá bằng lời trong HARNESS; `memory_io` vẫn nhận nguồn `agent-suy-ra` cho file này. Cần chặn ở engine: file này chỉ nhận `user-xác-nhận`.
  2. Chưa có định dạng gói chia sẻ và thủ tục "nhập gói community" từ `community/` vào `memory/community/<gói>/`. Không có định dạng chung thì gói gửi qua email không nhập lại được.
  3. Chốt graduated nhận mọi chuỗi khác rỗng (ví dụ "ok"). Nên chỉ nhận câu trả lời chứa lựa chọn Graduate.
  4. Trang tuyển dụng đang dùng chỉ ghi vào `config/settings.json`; user muốn nó nằm trong memory của user (`me/profile.md`). Nên ghi ở memory, config chỉ giữ thông số kỹ thuật.

Kết quả: KHÔNG ĐO ĐƯỢC
Lý do: kịch bản "chào" chưa chạy với một agent mới trên máy thật của user. Phần mã và phép thử offline đạt. Không tính là một vòng; giữ `chờ-soát` tới khi có lần chạy kịch bản.

-- claude - 2026-12-07 13:13 ICT (UTC+07:00)

Soát lại sau AH-02 đến AH-08:

- Bốn chỗ thiếu nêu ở trên đã xử lý ở AH-02 và đã kiểm lại bằng memory giả: luật cứng chỉ nhận `user-xác-nhận`, "ok làm đi" bị từ chối, gói community nhập được, trang user dùng nằm trong `me/profile.md`.
- Vẫn chưa đo: kịch bản "chào" với agent mới trên máy thật, Chrome đã đăng nhập, macOS. Chờ lần chạy của chị user theo `handoff/docs/NOTE-huong-dan-chay-thu.md`.

Kết quả: KHÔNG ĐO ĐƯỢC

-- claude - 2026-12-07 14:57 ICT (UTC+07:00)

## HISTORY

### 2026-12-07

Failure: Lần chạy đầu, dữ liệu từ phép thử Git bị Python đổi xuống dòng thành CRLF trên Windows. Chuyển sang đường dẫn phân tách bằng NUL, rồi 12 phép thử qua. Khi cố ý bỏ chốt câu trả lời trong bản sao tạm, phép thử báo đỏ đúng.

Báo lỗi giả: không

Lessons: Khi đưa danh sách đường dẫn vào Git bằng stdin, dùng byte và NUL để Windows giữ nguyên đầu vào.

-- codex - 2026-12-07 12:41 ICT (UTC+07:00)

Quyết định đóng: user yêu cầu đóng các phiếu còn mở. Dừng theo dõi lần chạy đầu trên máy của chị user. Kết quả soát đã ghi là KHÔNG ĐO ĐƯỢC.

-- codex - 2026-12-07 16:08 ICT (UTC+07:00)

