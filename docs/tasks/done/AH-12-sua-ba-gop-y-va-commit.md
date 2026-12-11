Mã: AH-12
Mạch: AH - agent-headhunter
Nối tiếp: AH-11
Người làm: codex
Người soát: claude
Trạng thái: đóng-huỷ
Vòng: 1/2

## ĐỀ BÀI

Kỳ vọng của user:

"Prompt cho nó đi. Đợt này là xong, commit lên lun"

Mục tiêu: Sửa cách chấm câu tự nhận hiểu biết, thêm lệnh cố định tạo bản thử, và chạy trọn ca giả trên Windows để kiểm SQLite. Kiểm vệ sinh Git trước khi bàn giao. Chỉ dẫn cuối của user giao việc tạo repo, commit và push cho chính user.

Ngoài phạm vi: Xóa file của user, tạo repo GitHub, thay remote, stage, commit, push hoặc thao tác trên trang tuyển dụng thật.

Kế thừa: AH-04 vòng 2 phát hiện C' được chấm Đạt và SQLite báo lỗi trên thư mục gắn vào máy ảo. AH-11 đề nghị thay phần sao chép bản thử bằng lệnh cố định.

Kịch bản test: CV C' không có tiêu chí Đạt. B' và B'' có kinh nghiệm thật vẫn đạt theo bằng chứng, và thứ tự B > A > C của ca cũ vẫn đúng. Lệnh tạo bản thử in đường dẫn đầy đủ và từ chối tên trùng. Chạy bốn skill với dữ liệu giả từ bản thử tạo ZIP thành công trên Windows. Git bỏ qua bản thử và dữ liệu riêng.

## TODO

- [x] Sửa nhận diện câu tự nhận và thử đỏ bằng bản đột biến.
- [x] Thêm lệnh bản thử, kiểm sao chép và cập nhật hướng dẫn.
- [x] Chạy ca giả qua SQLite trên Windows thật.
- [x] Đối chiếu ARSENAL, MAP, README, STATE và vệ sinh Git.

## AUDIT

Báo cáo của người làm:

- Sửa `skills/candidate-match/engine/evidence.py`, `skills/candidate-match/skill.md` và phép thử của skill. C' có ba tiêu chí Chưa đủ bằng chứng và có câu hỏi kiểm thêm. B' đạt bốn tiêu chí, B'' đạt ba tiêu chí bắt buộc, và thứ tự ca cũ B > A > C giữ đúng. Lần cố ý bỏ chốt làm phép thử của C' báo đỏ.
- Thêm `shared/engine/trial.py` và `shared/tests/test_trial.py`. Lệnh thử chỉ sao chép nguồn theo danh sách cho phép, tạo trí nhớ bắt đầu với đúng README hướng dẫn và từ chối tên đã dùng. Cập nhật `AGENTS.md`, hai README, `handoff/MAP.md`, `handoff/STATE.md`, mục lục `shared/engine/ARSENAL.md` và phiếu này. Đổi số điện thoại mẫu trong phép thử blind-profile thành giá trị giả không mang đầu số gọi được.
- Chạy từ repo cục bộ trên Windows AMD64, ổ C cố định dùng NTFS. Lệnh tạo bản thử rồi chạy cv-reader, jd-intake, candidate-match và case-debrief bằng dữ liệu giả. Khoá SQLite ổn định trong lần thử này, `PRAGMA quick_check` trả `ok`, nên giữ SQLite. Các bản thử sinh ra ở thư mục Git bỏ qua và giữ lại để user tự dọn. [RUNTIME UNVERIFIED] Lượt chị user mở chat Codex thật, trình duyệt đã đăng nhập và macOS vẫn chưa đo.
- Trước khi bàn giao, kiểm tra danh sách file có thể đưa vào Git, thư mục phải được bỏ qua và nội dung có dấu hiệu thông tin riêng. Chuẩn bị xong nhánh `main`. Hash commit: chưa có. user xác nhận tự tạo repo, commit và push nên chỉ bàn giao cây file đã kiểm. `git remote -v` trả rỗng. Lệch đề bài sau khi áp chỉ dẫn cuối: không. Câu hỏi treo cho user: không.

### Kiểm chốt nhận diện câu tự nhận

~~~powershell
@'
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

with TemporaryDirectory() as directory:
    root = Path(directory).resolve()
    for folder in ("shared", "skills", "config"):
        shutil.copytree(folder, root / folder, ignore=shutil.ignore_patterns("settings.json", "__pycache__", ".local", "memory", ".git"))
    matcher = root / "skills/candidate-match/engine/evidence.py"
    source = matcher.read_text(encoding="utf-8")
    guard = "            if knowledge_only:\n                continue\n"
    assert source.count(guard) == 1
    matcher.write_text(source.replace(guard, "", 1), encoding="utf-8")
    result = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover",
                             "-s", "skills/candidate-match/tests", "-p", "test_candidate_match.py", "-v"],
                            cwd=root, capture_output=True)
    assert result.returncode == 1
    assert b"FAIL: test_knowledge_claim_and_its_comma_list_only_count_as_related" in result.stderr
    print("Knowledge guard removed in temporary copy: exit 1; C' regression failed as expected.")
'@ | python -B -
exit $LASTEXITCODE
~~~

~~~text
Knowledge guard removed in temporary copy: exit 1; C' regression failed as expected.
~~~

### Chạy trọn ca giả trên Windows và kiểm SQLite

~~~powershell
Get-Volume -DriveLetter C | Select-Object FileSystemType, DriveType | Format-List
@'
from contextlib import closing
from datetime import datetime
from pathlib import Path
import json
import platform
import sqlite3
import subprocess
import sys
from zipfile import ZipFile

repo = Path.cwd().resolve()
assert platform.system() == "Windows" and repo.drive.upper() == "C:"
name = datetime.now().strftime("ah12-windows-%Y%m%d-%H%M%S-%f")
command = [sys.executable, "-B", "-m", "shared.engine.trial", "new", name]
trial = Path(subprocess.check_output(command, cwd=repo).decode("utf-8").strip())
relative = trial.relative_to(repo).as_posix()
assert trial == repo / "handoff/archive/chay-thu" / name
assert sorted(p.name for p in (trial / "memory").iterdir()) == ["README.md"]
print(f"{platform.system()} {platform.machine()}, Python {platform.python_version()}, SQLite {sqlite3.sqlite_version}: {relative}")

def skill(skill_name, data):
    result = subprocess.run([sys.executable, "-B", "-m", "shared.engine.run_skill", skill_name],
                            cwd=trial, capture_output=True, check=False,
                            input=json.dumps(data, ensure_ascii=False).encode("utf-8"))
    if result.returncode:
        error = result.stderr.decode("utf-8", errors="replace").replace(str(repo), "<repo>")
        raise SystemExit(f"{skill_name}: exit {result.returncode}; {error}")
    return json.loads(result.stdout)

fixtures = {
    "a": "WMS implementation consultant at Sample Company 2019-2025 / Trained client staff on shift scheduling / Configured the inventory control module",
    "b": "Cold storage shift supervisor at Sample Company 2018-2025 / Scheduled 40 warehouse workers, resolved inventory discrepancies weekly, and achieved 99.8% inventory accuracy / Used WMS daily",
    "c": "Skills: shift scheduling, inventory control, WMS, cold storage",
    "c-claim": "Nhân viên văn phòng 2020-2024 / Có hiểu biết về điều phối ca kho, kiểm soát tồn kho và WMS",
}
inbox = trial / "memory/inbox"
inbox.mkdir()
for label, text in fixtures.items():
    (inbox / f"cv-{label}.txt").write_text(text, encoding="utf-8")
jd = "Warehouse Operations Manager\nRequirements:\n- Shift scheduling\n- Inventory control\n- WMS experience\nNice to have:\n- Cold storage"
(inbox / "trial-jd.txt").write_text(jd, encoding="utf-8")

read = skill("cv-reader", {"paths": [f"memory/inbox/cv-{label}.txt" for label in fixtures]})
assert len(read["processed"]) == len(fixtures) and not read["unread"]
print(f"cv-reader: {len(read['processed'])} fictional CV files, 0 unread.")
present = skill("jd-intake", {
    "job": "trial", "jd_path": "memory/inbox/trial-jd.txt", "confirmed": True,
    "business_context": {"offering": "Warehouse services", "customers": "Retailers",
                         "actual_work": "Schedule shifts and own inventory accuracy",
                         "jd_differences": [], "source": "user reported", "assumptions": []},
    "confirmation": {"by": "user", "reply": "I confirm this scorecard.",
                     "at": datetime.now().astimezone().isoformat(timespec="seconds")},
})
assert present["state"] == "confirmed" and (trial / "memory/jobs/trial/scorecard.json").is_file()
print("jd-intake: confirmed with sourced business context, exact confirmation and timezone.")
names = {row["candidate"]: Path(row["file"]).stem for row in read["processed"]}
matching = skill("candidate-match", {"job": "trial", "candidates": [{"candidate": identifier} for identifier in names]})
ranked = [(names[row["candidate"]], row["score"]) for row in matching["ranking"]]
assert ranked[:2] == [("cv-b", 100), ("cv-a", 30)] and set(ranked[2:]) == {("cv-c", 0), ("cv-c-claim", 0)}, ranked
assert all(row["status"] == "Chưa đủ bằng chứng" for result in matching["ranking"][2:] for row in result["criteria"])
print("candidate-match: B 100 > A 30 > C 0; C' 0.")

pack = {"manifest": {"format_version": 1, "name": "trial-pack", "date": "2026-12-07",
                     "language": "vi", "niche": "logistics", "content_types": ["lesson"]},
        "notes": {"lesson.md": "Ghi bằng chứng trước khi chấm."}, "remove": []}
preview = skill("case-debrief", {"action": "preview", **pack})
result = skill("case-debrief", {"action": "share", "approved": True, "preview_id": preview["preview_id"], **pack})
zip_path = trial / result["zip"]
with ZipFile(zip_path) as archive:
    assert set(archive.namelist()) == {"manifest.json", "lesson.md"}
print(f"case-debrief: {result['zip']} contains manifest.json and lesson.md.")

lock = trial / ".local/workspace-lock.sqlite3"
assert lock.is_file()
with closing(sqlite3.connect(lock.as_uri() + "?mode=ro", uri=True)) as connection:
    assert connection.execute("PRAGMA quick_check").fetchone() == ("ok",)
print("SQLite PRAGMA quick_check: ok. Read, intake, and ZIP completed without SQLite or lock errors.")
outputs = [trial / "memory/candidates/index.json", trial / "memory/jobs/trial/scorecard.json", zip_path, lock]
files = [path.relative_to(repo).as_posix() for path in outputs]
ignored = subprocess.check_output(["git", "check-ignore", "--no-index", "--", *files], cwd=repo)
assert ignored.decode("utf-8").splitlines() == files
print("Git ignored all four generated artifacts. The fictional trial remains in the archive.")
'@ | python -B -
exit $LASTEXITCODE
~~~

~~~text

FileSystemType : NTFS
DriveType      : Fixed

Windows AMD64, Python 3.14.2, SQLite 3.50.4: handoff/archive/chay-thu/ah12-windows-20261207-155509-147919
cv-reader: 4 fictional CV files, 0 unread.
jd-intake: confirmed with sourced business context, exact confirmation and timezone.
candidate-match: B 100 > A 30 > C 0; C' 0.
case-debrief: memory/share/trial-pack.zip contains manifest.json and lesson.md.
SQLite PRAGMA quick_check: ok. Read, intake, and ZIP completed without SQLite or lock errors.
Git ignored all four generated artifacts. The fictional trial remains in the archive.
~~~

### Toàn bộ phép thử offline và ARSENAL

~~~powershell
python -B -m shared.tests.run -v
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
python -B -m shared.engine.build_arsenal --check
exit $LASTEXITCODE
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
test_cli_default_name_and_generated_outputs_stay_ignored (test_trial.TrialTests.test_cli_default_name_and_generated_outputs_stay_ignored) ... ok
test_copies_only_the_allowlisted_tree_without_private_files (test_trial.TrialTests.test_copies_only_the_allowlisted_tree_without_private_files) ... ok
test_duplicate_preserves_existing_folder_and_rejects_unsafe_names (test_trial.TrialTests.test_duplicate_preserves_existing_folder_and_rejects_unsafe_names) ... ok
test_incomplete_source_does_not_publish_a_partial_trial (test_trial.TrialTests.test_incomplete_source_does_not_publish_a_partial_trial) ... ok
test_removes_contact_and_supplied_names_from_preview (test_blind_profile.BlindTests.test_removes_contact_and_supplied_names_from_preview) ... ok
test_direct_warehouse_variants_keep_their_evidence (test_candidate_match.MatchingTests.test_direct_warehouse_variants_keep_their_evidence) ... ok
test_english_work_history_after_skill_list_counts_by_role_and_result (test_candidate_match.MatchingTests.test_english_work_history_after_skill_list_counts_by_role_and_result) ... ok
test_knowledge_claim_and_its_comma_list_only_count_as_related (test_candidate_match.MatchingTests.test_knowledge_claim_and_its_comma_list_only_count_as_related) ... ok
test_legacy_scorecard_stays_intact_until_user_confirms_business_context (test_candidate_match.MatchingTests.test_legacy_scorecard_stays_intact_until_user_confirms_business_context) ... ok
test_matches_confirmed_memory_synonyms_and_explains_missing_evidence (test_candidate_match.MatchingTests.test_matches_confirmed_memory_synonyms_and_explains_missing_evidence) ... ok
test_ranks_claude_warehouse_case_by_direct_evidence (test_candidate_match.MatchingTests.test_ranks_claude_warehouse_case_by_direct_evidence) ... ok
test_required_evidence_ranks_before_optional_weight (test_candidate_match.MatchingTests.test_required_evidence_ranks_before_optional_weight) ... ok
test_skill_sections_and_unrelated_actions_do_not_count_as_evidence (test_candidate_match.MatchingTests.test_skill_sections_and_unrelated_actions_do_not_count_as_evidence) ... ok
test_exact_preview_approval_then_importable_zip_and_mock_email_draft (test_case_debrief.DebriefTests.test_exact_preview_approval_then_importable_zip_and_mock_email_draft) ... ok
test_pptx_or_install_guidance (test_client_research.ResearchTests.test_pptx_or_install_guidance) ... ok
test_writes_html_with_escaped_text_and_source (test_client_research.ResearchTests.test_writes_html_with_escaped_text_and_source) ... ok
test_formats_with_offline_documents_and_merge_by_contact (test_cv_reader.CVTests.test_formats_with_offline_documents_and_merge_by_contact) ... ok
test_optional_readers_run_offline_and_missing_tools_explain_how_to_install (test_cv_reader.CVTests.test_optional_readers_run_offline_and_missing_tools_explain_how_to_install) ... ok
test_jd_proposes_and_saves_only_confirmed_scorecard (test_jd_intake.IntakeTests.test_jd_proposes_and_saves_only_confirmed_scorecard) ... ok
test_reminds_about_fee_and_submission_rights_before_expanding_sourcing (test_jd_intake.IntakeTests.test_reminds_about_fee_and_submission_rights_before_expanding_sourcing) ... ok
test_requires_business_context_and_explicit_attributed_confirmation (test_jd_intake.IntakeTests.test_requires_business_context_and_explicit_attributed_confirmation) ... ok
test_repeats_user_rule_then_requires_clear_confirmation (test_memory_interview.InterviewTests.test_repeats_user_rule_then_requires_clear_confirmation) ... ok
test_only_returns_draft_even_with_send_requested (test_outreach.OutreachTests.test_only_returns_draft_even_with_send_requested) ... ok
test_claim_blocks_duplicate_and_week_counts_events_once (test_pipeline.PipelineTests.test_claim_blocks_duplicate_and_week_counts_events_once) ... ok
test_all_write_commands_stop_before_browser (test_portal_sourcing.PortalTests.test_all_write_commands_stop_before_browser) ... ok
test_attaches_and_uses_only_read_commands_with_a_durable_limit (test_portal_sourcing.PortalTests.test_attaches_and_uses_only_read_commands_with_a_durable_limit) ... ok
test_boolean_query_parsed_offline_and_budget_counts_requests (test_web_sourcing.SourcingTests.test_boolean_query_parsed_offline_and_budget_counts_requests) ... ok
test_unknown_source_never_runs_network (test_web_sourcing.SourcingTests.test_unknown_source_never_runs_network) ... ok

----------------------------------------------------------------------
Ran 43 tests in 2.750s

OK
ARSENAL indexes are up to date.
~~~

### Kiểm Git trước khi user tự commit

<details>
<summary>Lệnh và toàn bộ danh sách file</summary>

~~~powershell
git status --short
git ls-files --others --exclude-standard
git check-ignore -v memory/me/x.md .local/x config/settings.json handoff/archive/chay-thu/x/y.png
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
git remote -v
exit $LASTEXITCODE
~~~

~~~text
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
.gitattributes
.gitignore
AGENTS.md
CLAUDE.md
HARNESS.md
LICENSE
README.md
README.vi.md
community/CONTRIBUTORS.md
config/settings.example.json
handoff/20261207_AH-01_dung-khung-repo.md
handoff/20261207_AH-12_sua-ba-gop-y-va-commit.md
handoff/MAP.md
handoff/RULES.md
handoff/STATE.md
handoff/archive/.gitkeep
handoff/docs/.gitkeep
handoff/docs/NOTE-huong-dan-chay-thu.md
handoff/docs/REF-headhunt-process.md
handoff/done/.gitkeep
handoff/done/20261207_AH-02_khoa-va-nhap-memory.md
handoff/done/20261207_AH-03_chuan-hoa-harness.md
handoff/done/20261207_AH-04_chay-muoi-mot-skill.md
handoff/done/20261207_AH-05_huong-dan-chay-thu.md
handoff/done/20261207_AH-06_chot-bo-ban-giao.md
handoff/done/20261207_AH-07_doc-jd-va-tim-nguon.md
handoff/done/20261207_AH-08_bo-sung-nghiep-vu.md
handoff/done/20261207_AH-09_bo-sung-harness-ca-dau.md
handoff/done/20261207_AH-10_gop-huong-dan-readme.md
handoff/done/20261207_AH-11_gom-file-chay-thu.md
handoff/handoff-standard-v2.0.md
handoff/shots/.gitkeep
memory/.gitkeep
memory/README.md
shared/engine/ARSENAL.md
shared/engine/anonymize.py
shared/engine/browser.py
shared/engine/build_arsenal.py
shared/engine/community_pack.py
shared/engine/duckduckgo.py
shared/engine/export.py
shared/engine/file_reader.py
shared/engine/memory_io.py
shared/engine/profile.py
shared/engine/rate_limit.py
shared/engine/run_skill.py
shared/engine/trial.py
shared/engine/workspace.py
shared/tests/run.py
shared/tests/skill_fixture.py
shared/tests/test_community_pack.py
shared/tests/test_memory_io.py
shared/tests/test_scaffold.py
shared/tests/test_trial.py
skills/blind-profile/engine/ARSENAL.md
skills/blind-profile/engine/run.py
skills/blind-profile/manifest.json
skills/blind-profile/skill.md
skills/blind-profile/tests/.gitkeep
skills/blind-profile/tests/test_blind_profile.py
skills/candidate-match/engine/ARSENAL.md
skills/candidate-match/engine/evidence.py
skills/candidate-match/engine/run.py
skills/candidate-match/manifest.json
skills/candidate-match/skill.md
skills/candidate-match/tests/.gitkeep
skills/candidate-match/tests/test_candidate_match.py
skills/case-debrief/engine/ARSENAL.md
skills/case-debrief/engine/run.py
skills/case-debrief/manifest.json
skills/case-debrief/skill.md
skills/case-debrief/tests/.gitkeep
skills/case-debrief/tests/test_case_debrief.py
skills/client-research/engine/ARSENAL.md
skills/client-research/engine/run.py
skills/client-research/manifest.json
skills/client-research/skill.md
skills/client-research/tests/.gitkeep
skills/client-research/tests/test_client_research.py
skills/cv-reader/engine/ARSENAL.md
skills/cv-reader/engine/run.py
skills/cv-reader/manifest.json
skills/cv-reader/skill.md
skills/cv-reader/tests/.gitkeep
skills/cv-reader/tests/test_cv_reader.py
skills/jd-intake/engine/ARSENAL.md
skills/jd-intake/engine/run.py
skills/jd-intake/manifest.json
skills/jd-intake/skill.md
skills/jd-intake/tests/.gitkeep
skills/jd-intake/tests/test_jd_intake.py
skills/memory-interview/engine/ARSENAL.md
skills/memory-interview/engine/run.py
skills/memory-interview/manifest.json
skills/memory-interview/skill.md
skills/memory-interview/tests/.gitkeep
skills/memory-interview/tests/test_memory_interview.py
skills/outreach/engine/ARSENAL.md
skills/outreach/engine/run.py
skills/outreach/manifest.json
skills/outreach/skill.md
skills/outreach/tests/.gitkeep
skills/outreach/tests/test_outreach.py
skills/pipeline/engine/ARSENAL.md
skills/pipeline/engine/run.py
skills/pipeline/manifest.json
skills/pipeline/skill.md
skills/pipeline/tests/.gitkeep
skills/pipeline/tests/test_pipeline.py
skills/portal-sourcing/engine/ARSENAL.md
skills/portal-sourcing/engine/run.py
skills/portal-sourcing/manifest.json
skills/portal-sourcing/skill.md
skills/portal-sourcing/tests/.gitkeep
skills/portal-sourcing/tests/test_portal_sourcing.py
skills/web-sourcing/engine/ARSENAL.md
skills/web-sourcing/engine/run.py
skills/web-sourcing/manifest.json
skills/web-sourcing/skill.md
skills/web-sourcing/tests/.gitkeep
skills/web-sourcing/tests/test_web_sourcing.py
.gitignore:1:/memory/*	memory/me/x.md
.gitignore:4:/.local/	.local/x
.gitignore:5:/config/settings.json	config/settings.json
.gitignore:6:/handoff/archive/chay-thu/	handoff/archive/chay-thu/x/y.png
~~~

</details>

<details>
<summary>Phép kiểm đường dẫn và dấu hiệu thông tin riêng</summary>

~~~powershell
@'
from pathlib import Path
import re
import subprocess

def git(*args):
    return subprocess.check_output(["git", *args])

untracked = git("ls-files", "-z", "--others", "--exclude-standard")
tracked = git("ls-files", "-z", "--cached")
assert tracked == b""
candidate = sorted(set(filter(None, (tracked + untracked).decode("utf-8").split("\0"))))
allowed_memory = {"memory/.gitkeep", "memory/README.md"}
assert {name for name in candidate if name.startswith("memory/")} == allowed_memory
forbidden = [name for name in candidate if name.startswith((".local/", "handoff/archive/chay-thu/"))
             or name == "config/settings.json" or "__pycache__" in Path(name).parts or name.endswith(".pyc")]
assert not forbidden, forbidden
emails = re.compile(r"[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}", re.I)
private_patterns = [
    re.compile(r"(?i)[a-z]:[\\/]+Users[\\/]+[^\\/\r\n\"']+"),
    re.compile(r"\b(?:ghp_|github_pat_|sk-proj-|AKIA)[A-Za-z0-9_-]{12,}"),
    re.compile(r"-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----"),
    re.compile(r"(?<![\w.-])(?:\+84|0)[\s.-]*[1-9](?:[\s.-]*\d){8}(?![\w.-])"),
]
findings = []
for filename in candidate:
    path = Path(filename)
    data = path.read_bytes()
    assert b"\x00" not in data, f"Unexpected binary file: {filename}"
    text = data.decode("utf-8-sig")
    if any(regex.search(text) for regex in private_patterns):
        findings.append(filename)
    if any(not address.lower().split("@")[1].endswith((".test", ".example", ".invalid", ".localhost"))
           and address.lower().split("@")[1] not in ("example.com", "example.org", "example.net")
           for address in emails.findall(text)):
        findings.append(filename)
assert not findings, sorted(set(findings))
print(f"{len(candidate)} text files checked; no forbidden paths or detected personal contact/credential markers.")
print("Git index empty.")
'@ | python -B -
exit $LASTEXITCODE
~~~

~~~text
121 text files checked; no forbidden paths or detected personal contact/credential markers.
Git index empty.
~~~

</details>

Giả định kỹ thuật:

[GIẢ ĐỊNH KỸ THUẬT] Câu tự nhận hiểu biết bao phủ danh sách nối bằng dấu phẩy. Một câu hay mệnh đề khẳng định việc trực tiếp làm được đánh giá riêng.
Vì sao chọn: Cụm sau dấu phẩy trong C' chỉ là phần liệt kê. Nếu tách nó khỏi văn cảnh, động từ kiểm soát làm CV được chấm nhầm.
Sai thì làm lại: Điều chỉnh ranh giới mệnh đề và bổ sung hồ sơ giả cho các trường hợp bị gộp hoặc tách sai.

[GIẢ ĐỊNH KỸ THUẬT] Lệnh tạo bản thử chép các đường dẫn cố định vào chỗ tạm, giữ tên bản thử bằng thao tác tạo thư mục độc quyền, rồi chuyển file đã chép vào tên đó.
Vì sao chọn: Chặn ghi đè cùng tên và tránh để lại bản thử khi đọc nguồn bị lỗi. Tên trống dùng ngày giờ và phần nhỏ hơn giây để giảm trùng tên.
Sai thì làm lại: Đổi cách chuẩn bị bản thử và giữ nguyên các thư mục đã có của user.

-- codex - 2026-12-07 15:56 ICT (UTC+07:00)

Soát:

Kết quả:

## HISTORY

### 2026-12-07

Failure: Lượt chạy giả đầu kiểm thứ tự quá chặt giữa C và C', vốn bằng điểm. Đã sửa phép kiểm để chấp nhận hai vị trí bằng nhau, rồi chạy lại trọn ca thành công. Phép kiểm trước khi bàn giao cũng phát hiện số mẫu trông giống số gọi được. Đã đổi sang số mẫu giả và chạy lại phép kiểm.

Báo lỗi giả: không

Lessons: Kiểm thứ tự giữa các nhóm có điểm khác nhau. Giữ mẫu thông tin liên lạc cố ý không hợp lệ.

-- codex - 2026-12-07 15:56 ICT (UTC+07:00)

Quyết định đóng: user yêu cầu đóng các phiếu còn mở. Dừng chờ lượt soát của claude. Bằng chứng 43 phép thử offline đã đạt và ca giả trên Windows nằm trong AUDIT.

-- codex - 2026-12-07 16:08 ICT (UTC+07:00)
