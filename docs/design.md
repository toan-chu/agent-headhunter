# Thiết kế cải tổ agent-headhunter

Trạng thái **Đã triển khai và kiểm trên Windows** · 2026-12-11 · Điều phối Codex

## Mục tiêu và phạm vi

Người dùng mở thư mục dự án bằng Codex hoặc Claude Code, đưa mô tả công việc (JD) và nguồn hồ sơ họ được phép dùng, rồi giao một ca tuyển bằng lời thường. Agent tự tiếp tục phần việc đủ điều kiện, lưu bước đang làm và đưa ra kết quả để người dùng duyệt. Agent khác dùng cùng bộ skill nếu đọc được file và chạy lệnh, hoặc gọi công cụ qua MCP (giao thức để agent kết nối công cụ).

Ca đầu dùng được ngay với JD và hồ sơ mẫu hoặc nguồn do người dùng chỉ định. Agent hỏi khi câu trả lời ảnh hưởng đến bước đang làm, chẳng hạn tiêu chí bắt buộc còn mơ hồ. Người dùng có thể dạy cách làm riêng trong lúc làm việc. Dữ liệu ứng viên thật chỉ được đưa vào phiên khi người dùng chọn nguồn và môi trường agent phù hợp.

Phạm vi gồm nhận ca, phân tích JD, nghiên cứu bên tuyển, lập hướng tìm, sàng lọc dựa trên hồ sơ, chuẩn bị danh sách đề xuất và hồ sơ ẩn danh, soạn nháp liên hệ, theo dõi chặng tuyển và rút kinh nghiệm. Phỏng vấn, tham chiếu, đề nghị tuyển dụng, nhận việc và bảo hành có danh sách việc cần làm và ghi trạng thái khi người dùng báo tiến độ. Người dùng quyết định tuyển, loại hay giới thiệu ứng viên và tự thực hiện các thao tác bên ngoài như gửi tin, gửi hồ sơ, đặt lịch, ký cam kết và trả phí. Bản này chạy trong phiên agent đang hoạt động. Lịch chạy nền, tích hợp hệ thống tuyển dụng của từng hãng, dịch vụ lưu trữ tập trung và giao diện riêng nằm ngoài phạm vi.

## Mốc trước khi cải tổ

Tại commit 288d702 trên Windows, Python 3.14.4, `py -3.14 -B -m shared.tests.run` chạy **61/61 phép thử đạt** và `py -3.14 -B -m shared.engine.build_arsenal --check` báo mục lục công cụ đồng bộ. Kịch bản dòng lệnh trong bản sao tạm tạo bản thử, nhận JD Markdown có dấu, phân tích JD, yêu cầu duyệt, từ chối lời chưa duyệt và chỉ xuất kết quả sau khi nhận lời duyệt. Bản sao tạm đã được dọn. Trạng thái đăng nhập Chrome và hành vi hội thoại trong ứng dụng agent cần kiểm riêng.

Dự án có 11 skill với lệnh Python, vòng duyệt nháp và thứ tự tìm nguồn. Tên file skill viết thường và agent phải tìm thủ công theo hướng dẫn. `HARNESS.md` mô tả cách kết hợp nhiều skill. Phiên đầu hiện ưu tiên phỏng vấn người dùng trước khi nhận việc.

## Chặng 1 · Chuyển theo PROJECT.md

Hoàn thiện `PROJECT.md` thành `AGENTS.md`, bỏ chú thích mẫu, giữ một bản hướng dẫn chung. `CLAUDE.md` tiếp tục nạp file đó. Giữ nguyên lệnh đang dùng, cách duyệt, vị trí dữ liệu ngoài Git của người dùng và kết quả chạy hiện tại trong chặng này. Bảng chuyển tài liệu và bằng chứng mốc nằm trong [AH-20](tasks/done/AH-20-chuyen-cau-truc.md). Soát lại tất cả tham chiếu đang dùng trước khi bỏ tài liệu điều phối cũ. Chạy lại đúng bộ lệnh và kịch bản mốc trên bản sao sạch.

## Chặng 2 · Cách ca tuyển vận hành

~~~text
Người dùng giao JD / nêu mục tiêu
  -> Agent mở hoặc tiếp tục ca, lưu đầu vào, nêu điều còn thiếu
  -> Lập bảng tiêu chí và hướng tìm, chờ người dùng chốt tiêu chí đánh giá
  -> Tìm trong các nguồn được phép, gộp trùng, đối chiếu từng hồ sơ với tiêu chí
  -> Đưa nháp danh sách, bằng chứng và câu hỏi xác minh để duyệt
  -> Xuất kết quả tại máy, theo dõi tiến độ và đề xuất bài học
~~~

- Một ca có mã để tiếp tục qua phiên khác, liên kết mã việc tuyển, nguồn được người dùng cho phép, phiên bản bảng tiêu chí, bước hiện tại, lượt nháp và hành động đang chờ. Phân biệt các trạng thái đang làm, chờ thông tin, chờ duyệt và đã hoàn tất. Tiếp tục từ bước đã ghi và tái sử dụng kết quả của bước đã thành công.
- Bảng tiêu chí theo yêu cầu công việc. Mỗi đánh giá nêu mã tiêu chí, nguồn hoặc đoạn bằng chứng, trạng thái **Có bằng chứng**, **Còn thiếu** hoặc **Mâu thuẫn** và câu hỏi kiểm chứng khi cần. Dữ kiện thiếu vẫn hiện để người dùng đánh giá. Tránh thu thập hoặc suy đoán thuộc tính cá nhân nhạy cảm. Người dùng xem cùng bộ tiêu chí và chịu trách nhiệm về quyết định tuyển dụng. [AESC](https://www.aesc.org/standards/aesc-client-bill-of-rights/) · [OPM về phỏng vấn có cấu trúc](https://www.opm.gov/policy-data-oversight/assessment-and-selection/structured-interviews/) · [ADA.gov về AI trong tuyển dụng](https://www.ada.gov/resources/ai-guidance/).
- Ưu tiên kho CV (hồ sơ ứng viên) cục bộ và tài liệu người dùng cung cấp. Mở rộng sang nguồn công khai hoặc hệ thống tuyển dụng khi phạm vi và phương thức truy cập được phép. Với nơi cấm tự động hóa, agent lập truy vấn hoặc hướng dẫn tìm để người dùng tự thao tác rồi nhập kết quả. Dừng nguồn khi hết quyền, gặp xác minh hoặc chạm giới hạn đã cấu hình. CV, website và gói nhập chỉ cung cấp dữ liệu cho bước đang chạy. [Chính sách phần mềm LinkedIn](https://www.linkedin.com/help/linkedin/answer/a1341387).
- Nháp liên hệ và hồ sơ ẩn danh phục vụ duyệt nội bộ. Nhật ký ghi bước, nguồn và quyết định cần thiết theo mã ca, tránh nhân bản CV và thông tin liên hệ. Tiến độ ghi ai đang chờ ai, bước tiếp theo và ngày cần liên hệ lại. Báo cáo tách số hồ sơ từng qua chặng và số hiện ở chặng. [Greenhouse về lịch sử các chặng](https://support.greenhouse.io/hc/en-us/articles/204636795-Pipeline-history-and-pass-through-rates-report)
- `memory/` giữ sở thích vận hành, sự thật, công thức dùng chung và bài học người dùng xác nhận. Dạy lại cập nhật chủ đề tương ứng và mục lục trong cùng lần ghi. CV và dữ liệu từng ca ở vùng riêng của ca trong `runs/`. Thiết lập máy, hồ sơ trình duyệt và bộ đệm ở `.local/`. Công cụ cho biết vị trí dữ liệu theo mã ca và yêu cầu xác nhận trước khi xoá. Giữ nguyên tài liệu trong `memory/source/` và dữ liệu cũ trong quá trình chuyển tiếp. Lưu ca ở vùng tách khỏi Git. Quyền riêng tư của phiên chat còn phụ thuộc môi trường agent người dùng chọn. [Luật Bảo vệ dữ liệu cá nhân](https://chinhphu.vn/?classid=1&docid=214590&pageid=27160&typegroupid=3) · [Cổng Chính phủ về dữ liệu tuyển dụng](https://xaydungchinhsach.chinhphu.vn/doanh-nghiep-phai-xoa-du-lieu-ca-nhan-nguoi-lao-dong-khi-cham-dut-hop-dong-119250728094419409.htm)

## Kiến trúc và giao diện

| Ranh giới | Hợp đồng |
| --- | --- |
| Agent ↔ skill | Nguồn chuẩn `skills/<tên>/SKILL.md`, với `name` và `description` dùng để khám phá. Script riêng, tham khảo, mẫu và test nằm cùng skill. Skill điều phối mô tả luồng tuyển, gọi skill nghiệp vụ theo tên. Lệnh cài đặt trong repo chuẩn bị `.agents/skills/` cho Codex và `.claude/skills/` cho Claude Code từ cùng nguồn, chạy được trên Windows. [Agent Skills](https://agentskills.io/specification) · [Codex Skills](https://learn.chatgpt.com/docs/build-skills) · [Claude Code Skills](https://code.claude.com/docs/en/skills) |
| Agent ↔ engine | Giữ Python vì đã có bộ chạy và 61 phép thử. Dồn công cụ chung vào `engine/`, sinh `engine/ARSENAL.md` từ docstring. Cả lệnh cục bộ và MCP cục bộ (qua stdin/stdout) dùng một lớp xử lý nghiệp vụ. Các thao tác công cụ phản hồi có cấu trúc gồm mã ca, trạng thái, kết quả và bước chờ. MCP khai công cụ cụ thể cho khám phá skill, mở/xem/tiếp tục ca, chạy bước được bật và chuẩn bị duyệt. Có đường dùng bằng file và lệnh cho agent chỉ có terminal. [Codex MCP](https://learn.chatgpt.com/docs/extend/mcp?surface=cli) · [Claude Code MCP](https://code.claude.com/docs/en/mcp) · [MCP transports](https://modelcontextprotocol.io/specification/latest/basic/transports). |
| Engine ↔ ca và lượt duyệt | Một lần gọi bước nhận mã ca, tên bước và dữ liệu theo bước, trả trạng thái `ok`, `needs_input`, `needs_review` hoặc `blocked`, cùng kết quả hoặc lý do. Nhật ký chuyển trạng thái và file nháp ghi theo ca. Lượt duyệt gắn với mã ca, số lượt và dấu vân tay nội dung đã được trình. Sau chỉnh sửa, cần duyệt lại lượt mới. Trên đường gọi công cụ, xác nhận của người dùng đi qua cơ chế của ứng dụng nếu hỗ trợ, hoặc thao tác xác nhận cục bộ do người dùng thực hiện. Nội dung do agent truyền vào một mình không mở khoá thao tác cần duyệt. [MCP Tools](https://modelcontextprotocol.io/specification/latest/server/tools). |
| Engine ↔ dữ liệu | Ca mới theo cấu trúc `runs/<mã-ca>/{input,draft,output,trace.md}` và trạng thái có phiên bản. Adapter đọc ca cũ trong `run/` và các dữ liệu nghiệp vụ cũ của chính workspace. Kiểm đường dẫn được phép, thay đổi dữ liệu theo từng ca với khoá ghi phù hợp và chỉ đọc nguồn CV ngoài repo khi được chỉ định. Git bỏ qua ca thật, memory cá nhân, hồ sơ trình duyệt và bí mật. |

## Phần việc và phép thử nghiệm thu

| Phiếu và nhánh dự kiến | Người làm | Phụ thuộc | Kết quả cần đo |
| --- | --- | --- | --- |
| `AH-20-chuyen-cau-truc` | Codex điều phối | Mốc 288d702 | 61 phép thử đạt. Kịch bản dòng lệnh có cùng kết quả trước và sau. Tài liệu đang dùng trỏ đúng nơi mới. |
| `AH-21-chuan-hoa-skill` | Codex phụ | AH-20 | Mọi skill hiện có đạt chuẩn, mô tả khám phá được, tên thư mục đúng và lệnh chính chạy được. Bản sao sạch dùng được ở cả Windows và môi trường CI Linux. |
| `AH-22-luu-va-tiep-tuc-ca` | Codex phụ | AH-20 | Ca mới và ca cũ mở lại đúng bước. Chạy lại không ghi lặp, duyệt nhầm lượt không xuất file, mục lục memory đúng sau khi dạy lại. Git bỏ qua tệp mẫu ở vị trí dành cho CV thật. |
| `AH-23-dieu-phoi-ca-tuyen` | Codex điều phối | AH-21, AH-22 | Ca mẫu từ JD tới nháp danh sách và hồ sơ ẩn danh, mở lại giữa chừng, duyệt và xuất. Mỗi nhận định có bằng chứng hoặc trạng thái còn thiếu. Dừng khi nguồn nằm ngoài phạm vi. |
| `AH-24-ket-noi-agent` | Codex phụ | Hợp đồng công cụ, AH-21 và AH-22 | Bản sao sạch cài được, agent nhìn thấy skill, client MCP chuẩn khám phá và gọi công cụ cục bộ, luồng CLI chạy được. Kiểm Codex và Claude Code bằng phiên thực khi môi trường có quyền chạy. Ghi rõ từng ứng dụng đã chạy và bằng chứng. |
| `AH-25-nghiem-thu` | Codex điều phối | AH-23, AH-24 | Chạy trọn ca mẫu với dữ liệu giả trong lần mở đầu và lần mở lại. Cố tình làm hỏng một điều kiện duyệt và thấy phép thử báo lỗi. CI (kiểm tra tự động) chạy test, lint và kiểm kiểu trên bản sao sạch. README nêu cách cài, chạy, bỏ dữ liệu mẫu và xử lý lỗi. |

Mỗi phiếu nhận giao diện đã chốt trước khi mở nhánh. Việc chạm cùng file làm tuần tự. Điều phối ráp trên nhánh làm việc, chạy lại toàn bộ và cập nhật thiết kế theo kết quả. Bản ghi quyết định nằm ở `docs/decisions/`. Việc push, mở pull request trên GitHub và đổi chế độ bảo vệ nhánh thực hiện sau khi người dùng cho phép.

## Kết quả nghiệm thu

Bản sao sạch trên Windows đạt 79 phép thử, kiểm lint, kiểu dữ liệu, mục lục và quét bí mật. Codex CLI mở ca mẫu qua MCP. Client MCP qua stdio chạy trọn ca, đóng rồi mở lại kết nối, duyệt, kiểm chống duyệt nhầm và xác nhận kết quả bằng Python CLI. Phiên Codex không qua MCP bị chặn ở quyền chạy shell. Chưa đo phiên Claude Code thật, biểu mẫu hiện trong ứng dụng và portal có tài khoản thật. [AH-25 và lệnh kiểm](tasks/done/AH-25-nghiem-thu.md).
