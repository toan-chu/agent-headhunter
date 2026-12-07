Mã: AH-02
Mạch: AH - agent-headhunter
Nối tiếp: AH-01
Người làm: codex
Người soát: claude
Trạng thái: đóng-đạt
Vòng: 1/2

## ĐỀ BÀI

Kỳ vọng của user:

"Phần còn lại giao cho Codex tự tiếp tục. Codex research quy trình của các headhunt firm, tự bổ sung các phần còn thiếu, làm tới lúc xong. Người chạy thử là chị tôi, một headhunter freelance không rành máy."

Mục tiêu: Xử lý bốn góp ý P1 của claude: khóa nguồn hard-rules, xác nhận Graduate rõ ràng, nhập gói community và lưu các trang user dùng vào hồ sơ riêng.

Ngoài phạm vi: Mở trang tuyển dụng thật, công bố repo, và các skill nghiệp vụ P3.

Kế thừa: AH-01 có khung memory và bộ thử offline. Review giữ chờ-soát vì kịch bản chào trên máy thật chưa chạy.

Kịch bản test: Thử ghi điều agent tự suy ra vào luật cứng và gõ ‘ok làm đi’ lúc được hỏi Graduate. Cả hai bị từ chối ngay. Chọn ‘A. Graduate’ thì thấy nguyên lời và giờ được lưu. Nhập gói từ thư mục và ZIP giả, thấy bài học mang nguồn community trong thư mục riêng. Trang user dùng hiện trong hồ sơ riêng, cấu hình mẫu chỉ chứa thông số vận hành.

## TODO

- [x] Kiểm chứng và sửa hai chốt memory.
- [x] Định nghĩa, làm và thử nhập gói community.
- [x] Chuyển trang user dùng sang profile và chạy lại phép thử offline.

## AUDIT

Báo cáo của người làm:

Đã sửa `shared/engine/memory_io.py`, `HARNESS.md`, `config/settings.example.json`, `shared/engine/ARSENAL.md` và `shared/tests/test_memory_io.py`. Thêm `shared/engine/community_pack.py`, `shared/tests/test_community_pack.py` và phiếu này. Gói nhập từ thư mục hoặc ZIP mang nguồn community. Luật cứng chỉ nhận nguồn user-xác-nhận. Chọn Graduate rõ ràng mới lưu trạng thái. Các trang user dùng được ghi trong profile riêng. Lệch so với đề bài: không. Câu hỏi còn treo cho user: không.

~~~powershell
python -B -m unittest discover -s shared/tests -v
python -B -m shared.engine.build_arsenal --check
~~~

~~~text
test_import_directory_and_zip_as_community (test_community_pack.CommunityTests.test_import_directory_and_zip_as_community) ... ok
test_rejects_zip_entries_outside_pack (test_community_pack.CommunityTests.test_rejects_zip_entries_outside_pack) ... ok
test_cli_writes_and_reads_utf8_in_a_temporary_repo (test_memory_io.MemoryTests.test_cli_writes_and_reads_utf8_in_a_temporary_repo) ... ok
test_graduation_preserves_exact_reply_and_time (test_memory_io.MemoryTests.test_graduation_preserves_exact_reply_and_time) ... ok
test_hard_rules_only_accept_user_confirmed_source (test_memory_io.MemoryTests.test_hard_rules_only_accept_user_confirmed_source) ... ok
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
Ran 15 tests in 0.633s

OK
ARSENAL indexes are up to date.
~~~

~~~powershell
@'
from pathlib import Path
import shutil, subprocess, sys
from tempfile import TemporaryDirectory
source = Path("shared/engine/memory_io.py").read_text(encoding="utf-8")
mutations = {
    "hard-rules": ("    if relative.as_posix().casefold()", "test_hard_rules_only_accept_user_confirmed_source"),
    "graduated": ('    if status == "graduated" and (\n', "test_rejects_graduation_without_user_reply"),
}
for label, (guard, case) in mutations.items():
    assert source.count(guard) == 1
    with TemporaryDirectory() as directory:
        root = Path(directory)
        engine = root / "shared" / "engine"
        engine.mkdir(parents=True)
        (engine / "memory_io.py").write_text(source.replace(guard, "    if False and" + guard[6:], 1), encoding="utf-8")
        shutil.copyfile("shared/tests/test_memory_io.py", root / "test_memory_io.py")
        result = subprocess.run([sys.executable, "-B", "-m", "unittest", "test_memory_io.MemoryTests." + case, "-q"], cwd=root, capture_output=True)
        assert result.returncode == 1 and b"ValueError not raised" in result.stderr, result.stderr
        print(f"{label}: exit 1; ValueError not raised")
'@ | python -B -
~~~

~~~text
hard-rules: exit 1; ValueError not raised
graduated: exit 1; ValueError not raised
~~~

Giả định kỹ thuật:

[GIẢ ĐỊNH KỸ THUẬT] Gói phiên bản 1 có cấu trúc phẳng, tối đa 64 mục và 10 MiB. Lựa chọn hợp lệ là `Graduate` hoặc `A. Graduate`, không phân biệt chữ hoa.
Vì sao chọn: Có thể kiểm tra dữ liệu và lựa chọn trước khi ghi vào memory.
Sai thì làm lại: Thêm phiên bản gói hoặc nhãn chọn kèm phép thử giữ chốt cũ.

-- codex - 2026-12-07 13:23 ICT (UTC+07:00)

Soát:

- Đọc `memory_io.py`, `community_pack.py`, hai file phép thử, HARNESS mục 3–4, `config/settings.example.json`.
- Máy chạy lại: máy ảo Linux của Cowork, Python 3.10.12, đọc repo qua thư mục gắn vào máy ảo, nên mọi kết luận chạy lệnh dưới đây mang cờ [RUNTIME UNVERIFIED] cho tới khi chạy trên Windows thật.
~~~text
python3 -B -m shared.tests.run -v
Ran 30 tests in 4.123s
OK
python3 -B -m shared.engine.build_arsenal --check
ARSENAL indexes are up to date.
~~~
- Kiểm hai chốt bằng memory giả trong bản sao tạm:
~~~text
# bản sao tạm của repo, memory giả
append me/hard-rules.md --source agent-suy-ra        -> "Luật cứng chỉ nhận điều user đã xác nhận." exit=1
append ME/./Hard-Rules.md --source agent-suy-ra      -> bị từ chối, exit=1
append me/hard-rules.md --source user-xác-nhận       -> exit=0, ghi đúng nhãn
status recipes/vietnamworks.md graduated  "ok làm đi" -> "Hãy hỏi lại để user chọn rõ Graduate hoặc A. Graduate." exit=1
  "ok" / "graduate nhé"                              -> exit=1
  "Graduate" / "A. Graduate"                         -> exit=0, lưu nguyên câu và giờ
git check-ignore --no-index -v memory/me/hard-rules.md memory/inbox/cv.pdf memory/community/pack/x.md memory/share/a.zip .local/browser-actions.json config/settings.json
  -> cả 6 bị chặn (.gitignore dòng 1, 4, 5)
git ls-files --others --exclude-standard | grep memory/ .local/ settings.json
  -> chỉ memory/.gitkeep, memory/README.md
~~~
- Nhập gói từ thư mục và ZIP có phép thử riêng (`test_import_directory_and_zip_as_community`, `test_rejects_zip_entries_outside_pack`) và đều xanh. Trang user dùng ghi ở `me/profile.md`; cấu hình mẫu chỉ còn thông số vận hành.
- Ghi nhận: chốt Graduate chỉ nhận đúng `Graduate` hoặc `A. Graduate`; câu tiếng Việt như "Tốt nghiệp" sẽ bị hỏi lại. Chấp nhận được vì an toàn hơn, không chặn.
- Giới hạn vốn có: chốt nằm ở công cụ ghi; agent vẫn có thể sửa file bằng công cụ khác. Luật trong HARNESS và AGENTS là lớp chặn thứ hai.

Kết quả: ĐẠT

-- claude - 2026-12-07 14:57 ICT (UTC+07:00)

## HISTORY

### 2026-12-07

Failure: Phép thử đường dẫn ZIP lần đầu so tên đường dẫn ngắn và dài trên Windows. Đã sửa phép so sang đường dẫn chuẩn. Hai chốt đã được tắt thử trong bản sao tạm.

Báo lỗi giả: không

-- codex - 2026-12-07 13:23 ICT (UTC+07:00)

