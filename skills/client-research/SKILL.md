---
name: client-research
description: "Nghiên cứu công ty tuyển dụng, tập hợp nhận định có nguồn và xuất tóm tắt riêng. Dùng khi xác minh tên doanh nghiệp, bối cảnh vị trí hoặc chuẩn bị bản giới thiệu."
---

# client-research

Dùng khi user cần một bản nghiên cứu về client hoặc công ty được chỉ định.

1. Xác nhận đúng công ty và phạm vi tìm.
2. Tập hợp các điểm có nguồn, đánh dấu điểm còn thiếu, rồi cho user xem nội dung.
3. Xuất PPTX hoặc HTML khi công cụ hỗ trợ và lưu bản riêng.

**Dừng và hỏi user khi** hai công ty trùng tên, nguồn mâu thuẫn hoặc công cụ xuất chưa dùng được.

## Đầu vào và đầu ra

- Đầu vào: Tên công ty, mục đích, câu hỏi và nguồn được phép dùng.
- Đầu ra: Bản PPTX hoặc HTML cùng chứng cứ nguồn, lưu trong hồ sơ client hoặc job riêng.

## Công cụ dành cho agent

Chạy `python -B -m engine.run_skill client-research` từ gốc repo với dữ liệu JSON UTF-8 trên stdin.

Agent tổng hợp thông tin có nguồn theo phạm vi user cho phép và truyền `client`, `title`, `format` (HTML là `html`, PowerPoint là `pptx`), `facts` gồm các mục có `text` và `source`, và `questions` cho điểm còn mở. Đưa đường dẫn bản lưu riêng cho user xem. Nếu thiếu công cụ PowerPoint, làm theo hướng dẫn cài trả về hoặc chuyển sang HTML khi user đồng ý.
