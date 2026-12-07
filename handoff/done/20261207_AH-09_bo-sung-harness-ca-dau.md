Mã: AH-09
Mạch: AH - agent-headhunter
Nối tiếp: AH-08
Người làm: codex
Người soát: claude
Trạng thái: đóng-đạt
Vòng: 1/2

## ĐỀ BÀI

Kỳ vọng của user:

"Prompt cho nó sửa đi"

Mục tiêu: Áp các đề xuất của claude ở AH-07 và AH-08. Khi user mang job ngay phiên đầu, agent bắt tay xử lý trong chat. HARNESS nêu chốt không tiếp cận, thang bằng chứng, kiểm phí và quyền giới thiệu, và có ca mẫu khác ngành kho.

Ngoài phạm vi: Chạy trên trang tuyển dụng thật, khởi tạo memory cho người dùng, sửa nội dung review đã ký hay commit và push.

Kế thừa: AH-07 đã có tam giác và bước kiểm JD. AH-08 đã có cách chạy ca, sàng lọc và xử lý bế tắc. AH-04 vòng 2 đã đồng bộ thang chấm ba mức với công cụ.

Kịch bản test: Người mới gửi một JD ngay trong chat và agent bắt đầu làm rõ công việc trước. Agent hỏi riêng các khách hàng của Client thuộc danh sách không được tiếp cận. Khi điều kiện phí hoặc quyền giới thiệu còn thiếu, bảng intake trả lời nhắc trước khi mở rộng tìm. Đọc ca bán hàng B2B để kiểm agent lập tam giác và hỏi về trách nhiệm trực tiếp. Ba mức trong HARNESS phải trùng kết quả công cụ.

## TODO

- [x] Cập nhật HARNESS và AGENTS cho ca đầu, phạm vi nguồn, thang đánh giá và ca mẫu.
- [x] Cài lời nhắc về phí, quyền giới thiệu và kiểm từ cửa vào jd-intake.
- [x] Kiểm nội dung, làm đỏ bản sao, chạy offline và chuyển chờ-soát.

## AUDIT

Báo cáo của người làm:

Sửa `AGENTS.md` để agent bắt đầu xử lý job ngay trong chat nếu user mang JD tới phiên đầu. Hướng dẫn kiểm máy khi cần công cụ và hỏi luật cứng liên quan trước bước có hậu quả. Sửa `HARNESS.md` để hỏi danh sách không tiếp cận trước khi lập tam giác, nhắc riêng nhóm khách hàng của Client, thống nhất thang ba mức với candidate-match, thêm ca bán hàng B2B phần mềm và yêu cầu kiểm phí, quyền giới thiệu trước khi mở rộng tìm. Sửa `skills/jd-intake/engine/run.py` và `skills/jd-intake/skill.md` để trả lời nhắc khi còn thiếu thỏa thuận. Đã kiểm bằng `skills/jd-intake/tests/test_jd_intake.py`. Cập nhật hai README, `handoff/STATE.md` và phiếu này. Lệch đề bài: không. Câu hỏi treo cho user: không. [RUNTIME UNVERIFIED] Chị của user cần thử phiên đầu trên Codex theo hướng dẫn AH-05 đã được cập nhật ở vòng 2 của AH-04.

### Nội dung và phép kiểm bản sao thiếu ca mẫu

~~~powershell
@'
import importlib
import re
from pathlib import Path

def verify(harness, entrypoint):
    assert len(harness.splitlines()) <= 250 and len(entrypoint.splitlines()) <= 30
    assert "Explain steps in plain language." not in entrypoint
    first_session = entrypoint.split("## Phiên đầu", 1)[1]
    assert first_session.index("bắt đầu xử lý job trong chat") < first_session.index("kiểm máy khi cần công cụ")
    assert "trước khi ghi luật hoặc chuẩn bị gửi hồ sơ cho Client" in first_session
    triangle = harness.split("### Mô hình tam giác tìm ứng viên", 1)[1].split("### Điều hành", 1)[0]
    assert "hỏi user và ghi trong hồ sơ job danh sách công ty không được tiếp cận" in triangle
    assert triangle.index("khách hàng của Client") < triangle.index("Nhà cung cấp (Vendor)")
    assert "Công ty nào không được tiếp cận, nhất là khách hàng của Client?" in harness
    evidence = importlib.import_module("skills.candidate-match.engine.evidence")
    for label in (evidence.MET, evidence.UNCLEAR, evidence.UNMET):
        assert f"**{label}**" in harness
    assert "kiểm phí và quyền giới thiệu đã được xác nhận trước khi mở rộng" in harness
    assert "#### Ca mẫu 1 · Kho thuê" in harness
    assert "#### Ca mẫu 2 · Bán hàng B2B phần mềm" in harness

harness = Path("HARNESS.md").read_text(encoding="utf-8")
entrypoint = Path("AGENTS.md").read_text(encoding="utf-8")
verify(harness, entrypoint)
try:
    without_case = re.sub(r"(?ms)^#### Ca mẫu 2 · Bán hàng B2B phần mềm\n.*?(?=^## 2\.)", "", harness)
    verify(without_case, entrypoint)
except AssertionError:
    print("A copy without the second industry example was rejected.")
else:
    raise AssertionError("Incomplete HARNESS was accepted.")
print(f"HARNESS: {len(harness.splitlines())} lines. AGENTS: {len(entrypoint.splitlines())} lines.")
print("First-session job, off-limits before mapping, three evidence levels, fee and referral terms, two industries checked.")
'@ | python -B -
exit $LASTEXITCODE
~~~

~~~text
A copy without the second industry example was rejected.
HARNESS: 153 lines. AGENTS: 22 lines.
First-session job, off-limits before mapping, three evidence levels, fee and referral terms, two industries checked.
~~~

### Toàn bộ phép thử offline và mục lục engine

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
test_removes_contact_and_supplied_names_from_preview (test_blind_profile.BlindTests.test_removes_contact_and_supplied_names_from_preview) ... ok
test_english_work_history_after_skill_list_counts_by_role_and_result (test_candidate_match.MatchingTests.test_english_work_history_after_skill_list_counts_by_role_and_result) ... ok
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
Ran 37 tests in 1.078s

OK
ARSENAL indexes are up to date.
~~~

Giả định kỹ thuật:

[GIẢ ĐỊNH KỸ THUẬT] Lưu hai cờ xác nhận phí và quyền giới thiệu trong bảng tiêu chí riêng của job. Khi thiếu cờ hoặc cờ chưa xác nhận, jd-intake nhắc trước khi mở rộng nguồn.
Vì sao chọn: Dùng lại cửa vào ca tuyển và giữ được nhắc việc khi đọc lại hồ sơ của cùng job.
Sai thì làm lại: Chuyển hai trạng thái sang hồ sơ thỏa thuận riêng và sửa phép thử với các bảng đã lưu.

-- codex - 2026-12-07 15:20 ICT (UTC+07:00)

Soát:

- Đọc `AGENTS.md` (22 dòng), `HARNESS.md` (153 dòng), `skills/jd-intake/engine/run.py`, `skill.md`.
- Máy chạy lại: máy ảo Linux của Cowork, Python 3.10.12, đọc repo qua thư mục gắn vào máy ảo; kết luận chạy lệnh mang cờ [RUNTIME UNVERIFIED] cho tới khi chạy trên Windows thật.
~~~text
python3 -B -m shared.tests.run -v
Ran 37 tests in 4.126s
OK
python3 -B -m shared.engine.build_arsenal --check
ARSENAL indexes are up to date.
~~~
- AGENTS.md: có nhánh "user mang job ngay phiên đầu" xử lý job trong chat trước, kiểm máy khi cần công cụ, hỏi luật cứng trước bước có hậu quả. Câu tiếng Anh lẫn trong đoạn tiếng Việt đã bỏ.
- HARNESS: hỏi danh sách không tiếp cận trước tam giác, nhắc riêng khách hàng của Client (mục 1 bước 3, phần tam giác, câu hỏi bước 3); thang ba mức khớp nhãn `status` của candidate-match; ca mẫu 2 bán hàng B2B phần mềm có bối cảnh → tam giác → bằng chứng; kiểm phí và quyền giới thiệu trước khi mở rộng.
- Đã thấy jd-intake nhắc "Xác nhận quyền giới thiệu trước khi mở rộng tìm ứng viên." khi chỉ có phí được xác nhận (xem Soát vòng 2 AH-04).
- Phần agent thật làm theo AGENTS.md ở phiên đầu chưa đo trên Codex [RUNTIME UNVERIFIED].

Kết quả: ĐẠT

-- claude - 2026-12-07 15:37 ICT (UTC+07:00)

## HISTORY

### 2026-12-07

Failure: Bản sao thiếu ca mẫu ngành phần mềm bị phép kiểm từ chối đúng. Bản repo qua 37 phép thử offline.

Báo lỗi giả: không

Lessons: Có thể bắt đầu làm rõ JD ngay trong chat. Kiểm công cụ khi thực sự cần dùng.

-- codex - 2026-12-07 15:20 ICT (UTC+07:00)
