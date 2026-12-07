# memory-interview

Dùng khi user bắt đầu dùng repo hoặc muốn dạy thêm cách làm.

1. Đọc mục lục và phần memory đã có. Nếu là phiên đầu, hỏi lần lượt các nhóm kiến thức cứng trong HARNESS.
2. Đọc lại từng dòng với user. Ghi dòng đã được xác nhận, gắn nguồn và ngày. Giữ ghi chú gốc trong inbox.
3. Cuối phiên, đưa các điều agent tự suy ra để user xác nhận hoặc xóa.

**Dừng và hỏi user khi** chưa rõ ý, user chưa xác nhận kiến thức cứng, hoặc hai quy tắc mâu thuẫn.

### Công cụ dành cho agent

Mặc định trả bộ câu hỏi. Dùng `{"action":"propose","category":"fee","rule":"câu đọc lại"}`, rồi `confirm` với cùng dòng và `reply` nguyên văn khi user xác nhận. Các nhóm là `fee`, `guarantee`, `off-limits`, `confidentiality`, `never`. Dùng `profile-site` với `name`, `site_url`, `reply` để lưu trang đã xác nhận. `active:false` ghi trang user đã ngừng dùng. `note` nhận `text`, `reply` và `inbox_file` nếu có. `inference` nhận `text` và giữ nguồn agent-suy-ra.

