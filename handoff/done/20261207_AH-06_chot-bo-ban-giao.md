Mã: AH-06
Mạch: AH - agent-headhunter
Nối tiếp: AH-05
Người làm: codex
Người soát: claude
Trạng thái: đóng-đạt
Vòng: 1/2

## ĐỀ BÀI

Kỳ vọng của user:

"Phần còn lại giao cho Codex tự tiếp tục. Codex research quy trình của các headhunt firm, tự bổ sung các phần còn thiếu, làm tới lúc xong. Người chạy thử là chị tôi, một headhunter freelance không rành máy."

Mục tiêu: Cập nhật hai README, MAP, STATE và ARSENAL để khớp chức năng đã làm. Kiểm chứng toàn bộ phép thử và tình trạng Git trước khi bàn giao cả loạt.

Ngoài phạm vi: Công bố repo, commit, push và soát thay claude.

Kế thừa: AH-02 đến AH-05 đã xử lý P1–P4 và chuyển chờ-soát. AH-01 còn chờ kịch bản máy thật.

Kịch bản test: Người mở repo thấy cách bắt đầu và đúng số phép thử. Người soát chạy lại được toàn bộ offline, thấy đủ bằng chứng bốn chốt, và không thấy dữ liệu riêng trong những file Git có thể nhận.

## TODO

- [x] Cập nhật README Việt–Anh và bản đồ hiện trạng.
- [x] Đối chiếu ARSENAL, cây tài liệu và Git.
- [x] Ghi kết quả cuối và chuyển tất cả phiếu mới sang chờ-soát.

## AUDIT

Báo cáo của người làm:

Đã cập nhật `README.md`, `README.vi.md`, `handoff/MAP.md`, `handoff/STATE.md` và phiếu này. Bộ chạy `shared/tests/run.py` dùng riêng một bộ phát hiện phép thử cho mỗi thư mục để không phụ thuộc vào cách một phiên bản unittest tái sử dụng đường dẫn. Đã sinh lại và đối chiếu mục lục engine chung và 11 mục lục skill. Lệch so với đề bài: không. Câu hỏi còn treo cho user: không. [RUNTIME UNVERIFIED] Kịch bản “chào”, Chrome đã đăng nhập và macOS chờ lần chạy của chị user theo `handoff/docs/NOTE-huong-dan-chay-thu.md`. AH-01 được giữ nguyên phần Soát của claude. AH-02 đến AH-06 sẵn sàng để claude soát cả loạt.

### Toàn bộ phép thử và ARSENAL

~~~powershell
python -B -m shared.engine.build_arsenal
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
python -B -m shared.engine.build_arsenal --check
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
python -B -m shared.tests.run -v
exit $LASTEXITCODE
~~~

~~~text
ARSENAL indexes are up to date.
ARSENAL indexes are up to date.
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
test_removes_contact_and_supplied_names_from_preview (test_blind_profile.BlindTests.test_removes_contact_and_supplied_names_from_preview) ... ok
test_matches_confirmed_memory_synonyms_and_explains_missing_evidence (test_candidate_match.MatchingTests.test_matches_confirmed_memory_synonyms_and_explains_missing_evidence) ... ok
test_exact_preview_approval_then_importable_zip_and_mock_email_draft (test_case_debrief.DebriefTests.test_exact_preview_approval_then_importable_zip_and_mock_email_draft) ... ok
test_pptx_or_install_guidance (test_client_research.ResearchTests.test_pptx_or_install_guidance) ... ok
test_writes_html_with_escaped_text_and_source (test_client_research.ResearchTests.test_writes_html_with_escaped_text_and_source) ... ok
test_formats_with_offline_documents_and_merge_by_contact (test_cv_reader.CVTests.test_formats_with_offline_documents_and_merge_by_contact) ... ok
test_optional_readers_run_offline_and_missing_tools_explain_how_to_install (test_cv_reader.CVTests.test_optional_readers_run_offline_and_missing_tools_explain_how_to_install) ... ok
test_jd_proposes_and_saves_only_confirmed_scorecard (test_jd_intake.IntakeTests.test_jd_proposes_and_saves_only_confirmed_scorecard) ... ok
test_repeats_user_rule_then_requires_clear_confirmation (test_memory_interview.InterviewTests.test_repeats_user_rule_then_requires_clear_confirmation) ... ok
test_only_returns_draft_even_with_send_requested (test_outreach.OutreachTests.test_only_returns_draft_even_with_send_requested) ... ok
test_claim_blocks_duplicate_and_week_counts_events_once (test_pipeline.PipelineTests.test_claim_blocks_duplicate_and_week_counts_events_once) ... ok
test_all_write_commands_stop_before_browser (test_portal_sourcing.PortalTests.test_all_write_commands_stop_before_browser) ... ok
test_attaches_and_uses_only_read_commands_with_a_durable_limit (test_portal_sourcing.PortalTests.test_attaches_and_uses_only_read_commands_with_a_durable_limit) ... ok
test_boolean_query_parsed_offline_and_budget_counts_requests (test_web_sourcing.SourcingTests.test_boolean_query_parsed_offline_and_budget_counts_requests) ... ok
test_unknown_source_never_runs_network (test_web_sourcing.SourcingTests.test_unknown_source_never_runs_network) ... ok

----------------------------------------------------------------------
Ran 30 tests in 1.016s

OK
~~~

### Tài liệu và Git

~~~powershell
@'
from pathlib import Path
import re
import subprocess

for name in ("README.md", "README.vi.md"):
    doc = Path(name).read_text(encoding="utf-8")
    assert len(re.findall(r"^## ", doc, re.M)) == 5
    assert "offline%20tests-30%20passed" in doc
    for href in re.findall(r"\]\(([^)]+)\)", doc):
        assert href.startswith("https://") or Path(href).is_file(), href
harness = Path("HARNESS.md").read_text(encoding="utf-8").splitlines()
assert len(harness) <= 250
for name, ceiling in (("AGENTS.md", 30), ("handoff/RULES.md", 200), ("handoff/STATE.md", 100), ("handoff/MAP.md", 200)):
    assert len(Path(name).read_text(encoding="utf-8").splitlines()) <= ceiling
skills = sorted(Path("skills").glob("*/manifest.json"))
assert len(skills) == 11
for contract in skills:
    root = contract.parent
    assert (root / "engine/run.py").is_file()
    assert (root / "engine/ARSENAL.md").is_file()
    assert len(list((root / "tests").glob("test_*.py"))) == 1
guide = Path("handoff/docs/NOTE-huong-dan-chay-thu.md").read_text(encoding="utf-8")
assert "[RUNTIME UNVERIFIED]" in guide
for mode in ("--cached", "--others"):
    output = subprocess.check_output(["git", "ls-files", "-z", mode, "--exclude-standard"]).decode("utf-8")
    public = set(filter(None, output.split("\0")))
    private = {path for path in public if path.startswith(("memory/", ".local/")) or path == "config/settings.json"}
    assert private <= {"memory/.gitkeep", "memory/README.md"}, private
    if mode == "--cached":
        assert not public
    else:
        assert private == {"memory/.gitkeep", "memory/README.md"}
assert not subprocess.check_output(["git", "remote"])
assert subprocess.run(["git", "rev-parse", "--verify", "HEAD"], capture_output=True).returncode != 0
print(f"{len(harness)} HARNESS lines. 11 runnable skills and both READMEs checked.")
print("Git: only memory/.gitkeep and memory/README.md are public under memory/; nothing staged; no commit or remote.")
'@ | python -B -
exit $LASTEXITCODE
~~~

~~~text
91 HARNESS lines. 11 runnable skills and both READMEs checked.
Git: only memory/.gitkeep and memory/README.md are public under memory/; nothing staged; no commit or remote.
~~~

### Bỏ thử bốn chốt trong bản sao tạm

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

~~~powershell
@'
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

mutations = [
    ("gitignore", ".gitignore", "/memory/*\n", "", "shared.tests.test_scaffold.ScaffoldTests.test_private_paths_are_excluded_from_git", b"AssertionError"),
    ("portal-read-only", "shared/engine/browser.py", '    if action not in {"url", "title", "snapshot"}:', "    if False:", "test_portal_sourcing.PortalTests.test_all_write_commands_stop_before_browser", b"to not have been called"),
]
for label, filename, original, replacement, test, marker in mutations:
    with TemporaryDirectory() as directory:
        root = Path(directory)
        for path in ("shared", "skills", "config"):
            shutil.copytree(path, root / path, ignore=shutil.ignore_patterns("settings.json", "__pycache__"))
        shutil.copyfile(".gitignore", root / ".gitignore")
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        file = root / filename
        before = file.read_text(encoding="utf-8")
        assert before.count(original) == 1
        file.write_text(before.replace(original, replacement, 1), encoding="utf-8")
        extra = ["discover", "-s", "skills/portal-sourcing/tests", "-p", "test_portal_sourcing.py"] if label == "portal-read-only" else [test]
        result = subprocess.run([sys.executable, "-B", "-m", "unittest", *extra], cwd=root, capture_output=True)
        assert result.returncode == 1 and marker in result.stderr, result.stderr
        print(f"{label}: exit 1; {marker.decode()}")
'@ | python -B -
exit $LASTEXITCODE
~~~

~~~text
gitignore: exit 1; AssertionError
portal-read-only: exit 1; to not have been called
~~~

Giả định kỹ thuật:

[GIẢ ĐỊNH KỸ THUẬT] Giữ Python 3.11 trở lên, số phép thử trong README tính cả phép thử chung và phép thử trong từng skill.
Vì sao chọn: Hai README hiển thị cùng số kiểm được khi chạy một lệnh trên máy người dùng.
Sai thì làm lại: Cập nhật yêu cầu môi trường, phép thử và cả hai huy hiệu cùng lượt.

-- codex - 2026-12-07 13:38 ICT (UTC+07:00)

Soát:

- Máy chạy lại: máy ảo Linux của Cowork, Python 3.10.12, đọc repo qua thư mục gắn vào máy ảo, nên mọi kết luận chạy lệnh dưới đây mang cờ [RUNTIME UNVERIFIED] cho tới khi chạy trên Windows thật.
~~~text
python3 -B -m shared.tests.run -v
Ran 30 tests in 4.123s
OK
python3 -B -m shared.engine.build_arsenal --check
ARSENAL indexes are up to date.
~~~
- Huy hiệu README "30 passed" khớp lần chạy lại. ARSENAL khớp docstring. Git chưa có commit; file Git có thể nhận dưới `memory/` chỉ là `.gitkeep` và `README.md`.
- README và STATE phải cập nhật lại khi AH-04 vòng 2 đổi số phép thử.

Kết quả: ĐẠT

-- claude - 2026-12-07 14:57 ICT (UTC+07:00)

## HISTORY

### 2026-12-07

Failure: Không có sự cố. Tất cả kiểm tra cuối chạy trên Windows, dùng mock cho trình duyệt và mạng trong bộ thử.

Báo lỗi giả: không

-- codex - 2026-12-07 13:38 ICT (UTC+07:00)

