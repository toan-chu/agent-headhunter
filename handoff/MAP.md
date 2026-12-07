# Bản đồ agent-headhunter

```text
Chat user -> AGENTS.md -> HARNESS.md + memory/MEMORY.md
              ^                |
         CLAUDE.md             +-> skills/<skill>/skill.md + manifest.json
                               |       -> engine/ARSENAL.md
                               |       -> memory/skills/<skill>/MEMORY.md
                               +-> shared/engine/run_skill.py
                               |       -> engine/run.py của skill
                               |       -> công cụ ở shared/engine/ARSENAL.md
                               +-> shared/engine/trial.py
                               |       -> handoff/archive/chay-thu/<lần-thử>/
                               +-> config/settings.json (mặc định từ file mẫu)
                               +-> agent-browser -> đọc tab Chrome của user
```

`AGENTS.md` là cửa vào dùng chung. `CLAUDE.md` nạp cùng file cho Claude. Agent nói chuyện, kiểm máy và học theo `HARNESS.md`. Không có ứng dụng web hoặc máy chủ của repo.

Mỗi skill có hợp đồng đọc được trong `skill.md`, `manifest.json`, logic trong `engine/run.py` và phép thử ở `tests/`. `shared/engine/run_skill.py` gọi skill bằng JSON qua stdin. Engine chung đọc CV, ghi memory, xử lý gói cộng đồng, xuất tài liệu, tìm DuckDuckGo và đọc tab Chrome. Hai công cụ tìm nguồn dùng chung bộ đếm 60 phút trượt. Portal chỉ đọc tab đúng trang đã xác nhận. user tự bấm tìm trên giao diện, lưu dự án và gửi.

`HARNESS.md` giữ quy trình chuẩn và câu hỏi để học cách làm riêng. `memory/` giữ kinh nghiệm, danh sách trang đã xác nhận, recipe, hồ sơ, bảng tiêu chí, tiến độ và trạng thái học của user. `community/` dành cho gói công khai đã ẩn danh. `.local/` giữ dữ liệu phiên trình duyệt, cache, khóa ghi và bộ đếm riêng máy. Cấu hình chỉ giữ thông số kỹ thuật và địa chỉ chia sẻ do user đặt.

`python -B -m shared.engine.trial new [tên]` tạo một thư mục thử riêng chỉ từ hướng dẫn, mã và cấu hình mẫu. Các skill ghi kết quả vào thư mục dự án đang mở. Git bỏ qua thư mục chứa các lần thử dưới handoff.

`shared/tests/run.py` chạy các phép thử chung và riêng của 11 skill theo chế độ offline. `handoff/` giữ luật, trạng thái, bản đồ và phiếu.

