---
name: memory-interview
description: "Hỏi và lưu cách làm, sở thích vận hành hoặc luật đã được người dùng xác nhận. Dùng khi người dùng muốn dạy cách tuyển, chỉ kho CV hoặc sửa điều agent đã học."
---

# memory-interview

Dùng khi user bắt đầu dùng repo hoặc muốn dạy thêm cách làm.

1. Khi chưa có dòng user-xác-nhận trong memory riêng, mời user dạy nghề trước. Hỏi mỗi lượt 1–2 câu. Ưu tiên hồ sơ làm việc, nhận JD, sàng lọc và luật cứng cơ bản.
2. Khi user quay lại, dùng memory và hỏi cách làm ở bước còn thiếu. Đọc lại để user xác nhận trước khi ghi, gắn nguồn và ngày. Giữ nguyên ghi chú gốc.
3. Khi user dạy luật cứng, đọc lại và hỏi dùng cho mọi client hay chỉ ca hiện tại. Cuối phiên, đọc lại cả điều agent tự suy ra để user sửa hoặc xác nhận.

**Dừng và hỏi user khi** chưa rõ ý, user chưa xác nhận kiến thức cứng, hoặc hai quy tắc mâu thuẫn.

## Đầu vào và đầu ra

- Đầu vào: Lời kể trong chat, ghi chú inbox, quy tắc đang có.
- Đầu ra: Dòng memory có ngày và nguồn, cùng dấu đã tiêu hóa cho file đã xử lý.

## Công cụ dành cho agent

Chạy `python -B -m engine.run_skill memory-interview` từ gốc repo với dữ liệu JSON UTF-8 trên stdin.

`gaps` trả phần chưa học, mức sẵn sàng và tối đa hai câu kế tiếp. Truyền `step` từ 1 đến 12 để hỏi theo bước. Dùng `teach` với `text`, `reply` nguyên văn và `step` hoặc một trường `field` trong `niche`, `roles`, `region`, `sites_tools`, `cv_folder`.

Dùng `{"action":"propose","category":"fee","rule":"câu đọc lại"}`, rồi `confirm` với cùng luật, `reply` nguyên văn và `scope` là `all` hoặc `job` kèm mã `job` đã chốt. Các nhóm là `fee`, `guarantee`, `off-limits`, `confidentiality`, `never`. Dùng `profile-site` với `name`, `site_url`, `reply` để lưu trang đã xác nhận. `active:false` đánh dấu trang đã ngừng dùng. `note` nhận `text`, `reply` và `inbox_file` nếu có. `inference` giữ nguồn agent-suy-ra.
