# Cách vận hành agent-headhunter

- [Ca tuyển từ đầu đến cuối](skills/headhunt-case/SKILL.md) hướng dẫn điểm vào dành cho agent.
- [Quy trình và câu hỏi nghề](skills/headhunt-case/references/process.md) dùng khi cần làm rõ bối cảnh, cam kết, phỏng vấn, kiểm tra tham chiếu, chốt ca hoặc bảo hành.
- [Mục lục công cụ](engine/ARSENAL.md) và mỗi `SKILL.md` mô tả cách dùng công cụ bằng JSON UTF-8. Người dùng bắt đầu từ [README](README.md).

## Dữ liệu cục bộ

| Vị trí | Nội dung |
| --- | --- |
| `runs/<mã-ca>/input/` | JD, nguồn hồ sơ đã chọn và dữ liệu làm việc của ca. |
| `runs/<mã-ca>/draft/`, `output/` | Nháp theo lượt và bản được người dùng duyệt. |
| `runs/<mã-ca>/trace.md` | Nhật ký thao tác và lượt duyệt. |
| `runs/_trials/` | Bản thử riêng, chỉ chép mã, hướng dẫn và mẫu công khai. |
| `memory/` | Ghi chú và bài học dùng lại. Dữ liệu nguồn do người dùng giữ trong `memory/source/`. |
| `.local/` | Dấu vết bộ cài skill, trạng thái máy, trình duyệt và bộ đệm. |

Ca cũ trong thư mục `run/` tiếp tục mở bằng mã cũ. Dữ liệu ứng viên của bản cũ cũng có thể nằm trong `memory/candidates/` và `memory/jobs/`. Những đường dẫn này bị Git bỏ qua. Dữ liệu trong phiên chat chịu quyền và chính sách của ứng dụng agent mà người dùng chọn.

## Công cụ tuỳ nguồn

Windows PowerShell 5.1 cần đặt `$OutputEncoding = [System.Text.UTF8Encoding]::new($false)` trước khi gửi JSON vào Python. PowerShell 7 đọc và ghi UTF-8 theo mặc định. Dùng `py -3.14` nếu `python` mở Microsoft Store, hoặc `python3` trên một số máy macOS/Linux.

Bắt đầu bằng JD văn bản và hồ sơ TXT/Markdown hoặc DOCX. Tệp PDF cần `pdftotext` và bản scan cần OCR (nhận dạng chữ). DOC cũ, XLSX hoặc MSG có thể cần công cụ đọc bổ sung. Khi vướng, kết quả nhập báo file nào không đọc được. Có thể cung cấp bản văn bản rồi tiếp tục trong ca đang mở.

Với portal được phép tự động hóa, xem [skill portal-sourcing](skills/portal-sourcing/SKILL.md) và [cách cài agent-browser](https://agent-browser.dev/installation). Người dùng tự đăng nhập và tự xác minh. Recipe chỉ lưu thao tác được quan sát và đồng ý. Khi người dùng chọn Graduate bằng lời rõ, dùng `python -B -m engine.memory_io status <file> graduated --at <giờ-ISO-kèm-múi-giờ>` và đưa nguyên lời qua stdin. Khi recipe khác thực tế, dừng bước và hỏi lại. LinkedIn hạn chế công cụ tự động, nên chuẩn bị bộ lọc để người dùng tự tìm và nhập kết quả. [Chính sách phần mềm của LinkedIn](https://www.linkedin.com/help/linkedin/answer/a1341387)

## Dạy và dùng lại bài học

Sở thích nghề nghiệp có thể được dạy ngay khi agent cần áp dụng. Đọc lại và chỉ lưu sau khi người dùng xác nhận qua `memory-interview` hoặc `case-debrief`. Dữ liệu ứng viên đi với ca. Hướng dẫn có riêng một trang web nằm trong recipe, và tài liệu người dùng thả vào `memory/source/` giữ nguyên.
