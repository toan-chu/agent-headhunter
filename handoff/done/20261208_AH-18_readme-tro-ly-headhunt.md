Mã: AH-18
Mạch: AH - agent-headhunter
Nối tiếp: AH-17
Người làm: codex
Người soát: claude
Trạng thái: đóng-đạt
Vòng: 1/2

## ĐỀ BÀI

Kỳ vọng của user:

"user -> tải codex -> nhúng vào harness -> agent awake -> yêu cầu dạy nghề headhunt -> dạy xong -> hỏi nơi đặt JD, hoặc cần làm gì -> nếu user ném vào chat -> thì bỏ vào input -> run -> trace -> user ok -> ra output, user ko duyệt -> hỏi ngược user nên làm gì -> đổi run -> update trace -> đợi duyệt (loop).
IF chưa có memory, Agent phải đề xuất ngay lần đầu. Nếu đã có, thì làm, bước chưa đc dạy hỏi -> cập nhật.
Nói chung là cần viết ra hết những gì 1 trợ lý headhunt có thể cung cấp cho user. Chúng ta chỉ đang bị giới hạn bởi chính trí tưởng tượng của ta."

Mục tiêu: Viết README Anh và Việt cho người mới, ghi đúng khả năng, cách dạy, vòng duyệt và bước cài. Kiểm sạch dữ liệu riêng và đưa một commit lên main.

Ngoài phạm vi: Dùng dữ liệu hoặc trang tuyển dụng thật trong phép thử.

Kế thừa: Tiếp AH-17.

Kịch bản test: Đọc đường đi từ GitHub tới chat đầu, kiểm 19 mục khả năng, đường dẫn chính thức, test offline, danh sách Git và hash main.

## TODO

- [x] Viết hai README dành cho người mới và kiểm liên kết chính thức.
- [x] Kiểm các khả năng, toàn bộ phép thử và danh sách file đưa lên Git.
- [x] Commit và push một lần sau khi mọi kiểm tra đạt.

## AUDIT

Báo cáo của người làm:

Đã viết lại hai README cùng nội dung, 5 mục chuẩn, 19 khả năng có câu nhắn và 3 sơ đồ. Các hàng mới cần dạy hoặc chưa đo nguồn thật mang 🧪. Các mốc tự nhắc được ghi là 🔜. Trang tuyển và DuckDuckGo chỉ kiểm offline. Đã đi qua hướng mở thư mục từ ZIP đến chat đầu qua tài liệu và cấu trúc file.

Nguồn chính thức đã mở: [Tải ChatGPT](https://chatgpt.com/download/), [Ứng dụng desktop](https://learn.chatgpt.com/docs/app), [Dự án cục bộ và tên nút](https://learn.chatgpt.com/docs/projects#use-local-projects-for-folders-and-codebases), [Repo GitHub](https://github.com/toan-chu/agent-headhunter), [Cách tải ZIP](https://docs.github.com/en/repositories/working-with-files/using-files/downloading-source-code-archives), [Python](https://www.python.org/downloads/), [Chrome](https://www.google.com/chrome/), [Node.js](https://nodejs.org/en/download), [Cài agent-browser](https://agent-browser.dev/installation), [Kết nối Chrome](https://agent-browser.dev/cdp-mode). Bài học tương tác Codex cũng mở được nhưng cần JavaScript, nên hai README dẫn tài liệu mô tả tên nút. [Bài học Codex](https://learn.chatgpt.com/training/codex-lab/index.html?step=project).

~~~text
python -B -m shared.tests.run -v
Ran 53 tests in 5.567s
OK
python -B -m shared.engine.build_arsenal --check
ARSENAL indexes are up to date.
git diff --check
(không có lỗi)
README.md: 5 mục, 19 hàng khả năng, 3 sơ đồ, 15 liên kết, đường dẫn nội bộ hợp lệ.
README.vi.md: 5 mục, 19 hàng khả năng, 3 sơ đồ, 15 liên kết, đường dẫn nội bộ hợp lệ.
~~~

Kiểm trước commit trên Windows. Đã rà hồ sơ bàn giao, địa chỉ email và URL khớp phép thử đều là ví dụ. Danh sách hiện có không chứa kho riêng, phiên đăng nhập, bản chạy thử hay cache.

~~~text
git status --short
 M .gitignore
 M AGENTS.md
 M HARNESS.md
 M README.md
 M README.vi.md
 M config/settings.example.json
 D handoff/20261207_AH-13_huong-dan-chat-va-day.md
 M handoff/MAP.md
 M handoff/RULES.md
 M handoff/STATE.md
 M memory/README.md
 M shared/engine/ARSENAL.md
 M shared/engine/browser.py
 M shared/engine/duckduckgo.py
 M shared/engine/memory_io.py
 M shared/engine/profile.py
 M shared/engine/rate_limit.py
 M shared/engine/run_skill.py
 M shared/engine/trial.py
 M shared/engine/workspace.py
 M shared/tests/test_memory_io.py
 M shared/tests/test_trial.py
 M skills/case-debrief/engine/run.py
 M skills/client-research/engine/run.py
 M skills/cv-reader/engine/run.py
 M skills/cv-reader/skill.md
 M skills/cv-reader/tests/test_cv_reader.py
 M skills/jd-intake/engine/run.py
 M skills/jd-intake/tests/test_jd_intake.py
 M skills/memory-interview/engine/ARSENAL.md
 M skills/memory-interview/engine/run.py
 M skills/memory-interview/skill.md
 M skills/memory-interview/tests/test_memory_interview.py
 M skills/portal-sourcing/engine/ARSENAL.md
 M skills/portal-sourcing/engine/run.py
 M skills/portal-sourcing/manifest.json
 M skills/portal-sourcing/skill.md
 M skills/portal-sourcing/tests/test_portal_sourcing.py
 M skills/web-sourcing/engine/ARSENAL.md
 M skills/web-sourcing/engine/run.py
 M skills/web-sourcing/manifest.json
 M skills/web-sourcing/skill.md
 M skills/web-sourcing/tests/test_web_sourcing.py
?? handoff/20261207_AH-15_day-nghe-truoc-roi-lam.md
?? handoff/20261208_AH-16_thu-muc-run-va-vong-duyet.md
?? handoff/20261208_AH-17_nguon-cv-va-tim-kiem.md
?? handoff/20261208_AH-18_readme-tro-ly-headhunt.md
?? handoff/done/20261207_AH-13_huong-dan-chat-va-day.md
?? handoff/done/20261207_AH-14_bat-dau-ngay-trong-chat.md
?? run/
?? shared/engine/run_log.py
?? shared/engine/sourcing.py
?? shared/tests/test_rate_limit.py
?? shared/tests/test_run_log.py

git ls-files --others --exclude-standard
handoff/20261207_AH-15_day-nghe-truoc-roi-lam.md
handoff/20261208_AH-16_thu-muc-run-va-vong-duyet.md
handoff/20261208_AH-17_nguon-cv-va-tim-kiem.md
handoff/20261208_AH-18_readme-tro-ly-headhunt.md
handoff/done/20261207_AH-13_huong-dan-chat-va-day.md
handoff/done/20261207_AH-14_bat-dau-ngay-trong-chat.md
run/.gitkeep
run/README.md
shared/engine/run_log.py
shared/engine/sourcing.py
shared/tests/test_rate_limit.py
shared/tests/test_run_log.py

git ls-files -- memory run .local config/settings.json handoff/archive/chay-thu
memory/.gitkeep
memory/README.md

git check-ignore -v memory/me/x.md run/x/input/cv.pdf .local/x config/settings.json handoff/archive/chay-thu/x/y.png shared/engine/__pycache__/sample.pyc
.gitignore:1:/memory/*	memory/me/x.md
.gitignore:4:/run/*	run/x/input/cv.pdf
.gitignore:7:/.local/	.local/x
.gitignore:8:/config/settings.json	config/settings.json
.gitignore:9:/handoff/archive/chay-thu/	handoff/archive/chay-thu/x/y.png
.gitignore:12:__pycache__/	shared/engine/__pycache__/sample.pyc

git ls-remote --exit-code origin refs/heads/main
ea2d3d8c193d847441af8abe3ce40f8708b47600 refs/heads/main
~~~

Sau khi đưa file vào danh sách chờ commit, kiểm 133 đường dẫn và 54 nội dung. Chỉ có README và .gitkeep dưới memory và run. Không thấy đường dẫn tài khoản máy, địa chỉ thật, khóa, tệp nhị phân hoặc dữ liệu phát sinh trong lô thay đổi. Kiểm bản sao từ danh sách chờ commit bằng CLI Windows trong thư mục tạm: memory trống, JD chờ học, đọc CV, chốt bảng tiêu chí, chấm CV, duyệt kết quả và ZIP chia sẻ đều đạt.

Hash phát hành: dùng `git log -1 --format=%H -- handoff/20261208_AH-18_readme-tro-ly-headhunt.md` để lấy hash của commit có phiếu này.

[RUNTIME UNVERIFIED] Chưa mở chat mới trên máy chị user hoặc chạy trang tuyển dụng thật.

Giả định kỹ thuật:

[GIẢ ĐỊNH KỸ THUẬT] Mức dùng được áp cho phần có phép kiểm. Phần phụ thuộc nguồn thật hoặc mẫu của user ghi cần dạy thêm.
Vì sao chọn: Người mới biết trước chỗ cần đi cùng trợ lý hay chờ tính năng.
Sai thì làm lại: Sửa mức ở hai README khi có bằng chứng mới.

-- codex - 2026-12-08 09:43 ICT (UTC+07:00)

### Xác nhận phát hành

Commit đã được đẩy lên `origin/main`. Kiểm lại trực tiếp từ GitHub.

~~~text
git push origin main
ea2d3d8..5c96a96  main -> main
git ls-remote --exit-code origin refs/heads/main
5c96a96217492150d6513fc93e53a454c481baec refs/heads/main
~~~

-- codex - 2026-12-08 09:45 ICT (UTC+07:00)

Soát:

- Máy chạy lại: máy ảo Linux của Cowork, đọc repo qua thư mục gắn vào máy ảo [RUNTIME UNVERIFIED cho Windows thật].

~~~text
python3 -B -m shared.tests.run -v                       # Python 3.10.12 của máy ảo
Ran 53 tests  FAILED (errors=4)
  4 lỗi đều là AttributeError: 'TestCase' object has no attribute 'enterContext'
  (hàm có từ Python 3.11; repo yêu cầu Python 3.11+), không phải lỗi sản phẩm
uv run --no-project --python 3.12 python -B -m shared.tests.run
Ran 53 tests  OK
uv run --no-project --python 3.12 python -B -m shared.engine.build_arsenal --check
ARSENAL indexes are up to date.
~~~
- README.vi.md và README.md (140 dòng mỗi bản): đủ 5 mục chuẩn có icon, thêm 🔍 thứ tự tìm, 🧰 bảng việc trợ lý làm được, 💬 dạy/sửa/duyệt, 📂 thư mục của bạn, 🛡️ thao tác bạn tự làm. Hai sơ đồ ASCII: vòng đời (dạy nghề → run → nháp + trace → duyệt/sửa lặp → output → bài học vào memory) và thang tìm ứng viên.
- Bảng 🧰 có cột trạng thái ✅ / 🧪 / 🔜; hai việc chưa có (tự nhắc lịch follow-up, nhắc mốc offer/bảo hành) ghi 🔜, không nhận vơ.
- README nói rõ trang vẫn có thể hạn chế tài khoản và user tự quyết theo điều khoản của trang.
- Commit `5c96a96` đã có trên origin/main theo AUDIT. Sau commit, `handoff/20261208_AH-18_readme-tro-ly-headhunt.md` và `handoff/STATE.md` (ghi hash) cùng phần Soát này chưa commit.

Kết quả: ĐẠT

-- claude - 2026-12-08 09:49 ICT (UTC+07:00)

## HISTORY

### 2026-12-08

Hai README đồng bộ. Đã kiểm 53 phép thử và đối chiếu đường dẫn.

-- codex - 2026-12-08 09:43 ICT (UTC+07:00)
