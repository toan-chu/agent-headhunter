# Bản đồ agent-headhunter

```text
Chat user -> AGENTS.md -> HARNESS.md + memory/MEMORY.md
              ^                |
         CLAUDE.md             +-> skills/<skill>/skill.md + manifest.json
                               |       -> engine/ARSENAL.md
                               |       -> memory/skills/<skill>/MEMORY.md
                               +-> shared/engine/run_skill.py
                               |       -> engine/run.py của skill
                               |       -> run/<lần-làm>/{input,draft,output,trace.md}
                               |       -> công cụ ở shared/engine/ARSENAL.md
                               +-> shared/engine/trial.py
                               |       -> handoff/archive/chay-thu/<lần-thử>/
                               +-> config/settings.json (mặc định từ file mẫu)
                               +-> Kho CV riêng -> Chrome đã xác nhận -> DuckDuckGo sau duyệt
```

`AGENTS.md` là cửa vào dùng chung. `CLAUDE.md` nạp cùng file cho Claude. Agent nói chuyện, kiểm máy và học theo `HARNESS.md`. Không có ứng dụng web hoặc máy chủ của repo.

Mỗi skill có hợp đồng đọc được trong `skill.md`, `manifest.json`, logic trong `engine/run.py` và phép thử ở `tests/`. `shared/engine/run_skill.py` gọi skill bằng JSON qua stdin. Sourcing đọc kho CV ngoài repo, dùng thao tác có recipe trong một tab Chrome đã xác nhận hoặc chạy chuỗi DuckDuckGo đã duyệt. `rate_limit.py` giữ nhịp từng nguồn, thời gian làm việc và trạng thái dừng khi cần xác minh. User tự đăng nhập, gửi tin, kết nối, thanh toán và đổi cài đặt. Kết quả trong lượt nháp dùng mã ứng viên hoặc URL để gom theo nguồn và góc tam giác.

`HARNESS.md` giữ quy trình chuẩn và câu hỏi để học cách làm riêng. `memory/` giữ kinh nghiệm, danh sách trang đã xác nhận, recipe, hồ sơ, bảng tiêu chí, tiến độ và trạng thái học của user. `community/` dành cho gói công khai đã ẩn danh. `.local/` giữ dữ liệu phiên trình duyệt, cache, khóa ghi và bộ đếm riêng máy. Cấu hình chỉ giữ thông số kỹ thuật và địa chỉ chia sẻ do user đặt.

`shared.engine.run_log` mở run, ghi phản hồi, duyệt đúng lượt và chỉ lưu bài học đã xác nhận vào memory. `python -B -m shared.engine.trial new [tên]` tạo một thư mục thử riêng chỉ từ hướng dẫn, mã và cấu hình mẫu, có `run/` riêng. Git bỏ qua dữ liệu chạy và thư mục chứa các lần thử dưới handoff.

`shared/tests/run.py` chạy các phép thử chung và riêng của 11 skill theo chế độ offline. `handoff/` giữ luật, trạng thái, bản đồ và phiếu.

