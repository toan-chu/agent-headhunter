# agent-headhunter v0.2.0

![MIT](https://img.shields.io/badge/license-MIT-green) ![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue) ![Agent Skills](https://img.shields.io/badge/Agent%20Skills-%2B%20MCP-404cbe) ![Kiểm trên Windows](https://img.shields.io/badge/%C4%91%C3%A3%20ki%E1%BB%83m-Windows-176d9e) ![79 phép thử đạt](https://img.shields.io/badge/ph%C3%A9p%20th%E1%BB%AD-79%20%C4%91%E1%BA%A1t-brightgreen)

> **Trợ lý giúp headhunter xử lý ca tuyển, từ mô tả công việc đến danh sách ứng viên để duyệt.**
> Bạn đưa mô tả công việc và nguồn hồ sơ → agent lập tiêu chí, đối chiếu hồ sơ, soạn nháp → bạn xem kết quả và làm tiếp bằng mã ca.

## 🎯 Ai làm gì

| Vai trò | Việc | Cần biết code? |
| --- | --- | --- |
| Bạn | Giao ca, chỉ nguồn được phép dùng, chốt tiêu chí và quyết định ai cần xác minh hoặc giới thiệu. | Không |
| Agent | Mở và tiếp tục ca, tìm trong nguồn đã cho phép, dẫn bằng chứng, soạn nháp, nhắc việc còn chờ. | Không |
| Người bảo trì | Sửa công cụ và chạy các kiểm tra khi cập nhật repo. | Có |

## 🔄 Luồng chạy

~~~text
Bạn gửi JD hoặc mã ca
  -> Agent nhận ca và trình bảng tiêu chí
  -> Bạn chốt tiêu chí
  -> Agent đọc nguồn được phép, đối chiếu hồ sơ và soạn nháp
  -> Bạn duyệt lượt nháp
  -> Agent chỉ chỗ lưu kết quả và tiếp tục theo dõi tiến độ
~~~

## 🚀 Cài đặt

1. Tải repo về, mở **thư mục agent-headhunter** trong Codex hoặc Claude Code. Cài Python 3.11 trở lên nếu máy chưa có. [Tải Python](https://www.python.org/downloads/)
2. Nhắn agent “Chuẩn bị skill headhunt cho thư mục này”. Agent đọc [AGENTS.md](AGENTS.md). Lệnh cài bộ skill là `python -B -m engine.bootstrap codex` hoặc `python -B -m engine.bootstrap claude`. Mở chat mới sau khi cài để ứng dụng hiện skill. Nếu `python` trên Windows mở Microsoft Store, dùng `py -3.14` hoặc bản Python phù hợp đang có. Một số máy macOS/Linux dùng `python3`.
3. Nhắn “Tạo bản thử mới và mở một ca với JD mẫu”. Bộ mẫu toàn dữ liệu giả, chạy được với Python. Agent có thể dùng ngay [cách điều hành ca](skills/headhunt-case/SKILL.md) qua terminal của dự án.

### 🔌 Kết nối MCP nếu cần

MCP là cách để ứng dụng agent gọi công cụ trực tiếp. Tạo môi trường Python riêng cho repo bằng `python -m venv .venv`. Dùng Python của môi trường đó để cài `-m pip install -r requirements-mcp.txt` và chạy `-B -m engine.bootstrap codex --mcp-config` hoặc `-B -m engine.bootstrap claude --mcp-config`. Trên Windows, lệnh Python của môi trường là `.\.venv\Scripts\python.exe`. Trên macOS/Linux dùng /./.venv/bin`python`.

Chép cấu hình do lệnh in ra vào `.codex/config.toml` với Codex hoặc `.mcp.json` với Claude Code. Nếu có cấu hình sẵn, nhờ agent thêm mục mới vào file đó. Mở lại chat sau khi ứng dụng nạp cấu hình dự án. Agent khác có hỗ trợ MCP cục bộ dùng cùng lệnh `python -B -m engine.mcp_server` với thư mục chạy là thư mục repo. Agent có quyền đọc file và terminal cũng có thể dùng thẳng `skills/headhunt-case/SKILL.md` và `python -B -m engine.case`. [Codex MCP](https://learn.chatgpt.com/docs/extend/mcp?surface=cli) · [Claude Code MCP](https://code.claude.com/docs/en/mcp)

## 📋 Dùng thế nào

- **Nhận ca mới.** “Đây là JD trưởng ca kho. Lập tiêu chí bắt buộc và điểm cộng, rồi dùng các hồ sơ trong thư mục tôi chỉ định.” Agent lưu JD và đưa mã ca, bảng tiêu chí và phần cần làm rõ.
- **Kiểm danh sách.** “Đối chiếu các hồ sơ khác nhau ở tiêu chí nào? Soạn câu hỏi xác minh và nháp tin tiếp cận.” Agent dẫn đoạn bằng chứng, ghi các điểm còn thiếu hoặc mâu thuẫn và chuẩn bị hồ sơ lược thông tin nhận diện.
- **Duyệt hay sửa.** Duyệt phiên bản tiêu chí rồi duyệt đúng lượt nháp. Nếu ứng dụng có biểu mẫu xác nhận, dùng biểu mẫu agent mở. Nếu cần dùng terminal, sao chép lệnh duyệt agent đưa, rồi nhập lời xác nhận trực tiếp. Bạn tự quyết định tuyển, gửi tin hay chuyển hồ sơ.
- **Làm tiếp.** “Tiếp tục ca <mã-ca>. Ứng viên A đã phỏng vấn, nhắc tôi theo dõi phản hồi ngày 15.” Agent mở đúng trạng thái, ghi mốc và cho biết ai cần làm gì tiếp theo trong phiên.
- **Dạy cách làm riêng.** Nêu quy tắc ngay lúc cần và xác nhận cách agent hiểu. Kinh nghiệm dùng lại nằm trong `memory/`, dữ liệu của từng ca nằm trong `runs/<mã-ca>/`. Bản đã duyệt nằm ở thư mục `output/` của ca. Ca đã tạo ở bản cũ vẫn mở bằng mã cũ.

## ❓ Hỏng thì làm gì

- **Agent chưa thấy skill.** Kiểm đã mở đúng thư mục repo, chạy lại lệnh cài bộ skill rồi mở chat mới. Hoặc giao agent đọc [skill điều hành ca](skills/headhunt-case/SKILL.md) trực tiếp.
- **Hồ sơ không đọc được.** Xem mục file lỗi trong kết quả nhập. Thử cung cấp TXT, Markdown hoặc DOCX. Xem [cách xử lý tệp ảnh, PDF và PowerShell](HARNESS.md#công-cụ-tuỳ-nguồn).
- **Chưa thấy kết quả đã duyệt.** Gửi lại mã ca để agent đọc số lượt và đường dẫn thực tế. Sau một lần sửa, hãy lấy lệnh duyệt của lượt mới nhất.
- **Trang tuyển dụng yêu cầu đăng nhập hoặc xác minh.** Tự mở trang và xử lý. Với trang hạn chế tự động hóa, nhờ agent soạn bộ lọc hoặc nhập hồ sơ bạn đã chọn.

## 🧪 Kiểm tra và bảo trì

Chạy trong môi trường Python của dự án.

~~~sh
python -m pip install -r requirements-dev.txt -r requirements-mcp.txt
python -B -m tests.run
python -B -m engine.build_arsenal --check
python -B -m ruff check engine skills tests
python -B -m mypy
python -B -m pre_commit install
~~~

[Hướng dẫn vận hành](HARNESS.md) · [Thiết kế và phép thử](docs/design.md) · [Giấy phép MIT](LICENSE)
