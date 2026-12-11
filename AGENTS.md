# agent-headhunter

> Trợ lý giúp headhunter nhận ca tuyển, tìm hồ sơ và chuẩn bị kết quả để duyệt bằng Codex hoặc agent khác.

## Vận hành phiên bản hiện tại

1. Đọc `HARNESS.md`, mục lục `memory/MEMORY.md` nếu có và phần memory liên quan. Xem các dòng `user-xác-nhận` trong `memory/me/` hoặc gọi `memory-interview` với action `gaps` nếu sẵn Python.
2. Trước mỗi việc, xem `shared/engine/ARSENAL.md`, mục lục engine và mục lục memory của skill liên quan. Đọc `skill.md` và `manifest.json` của skill sắp dùng.
3. Khi user nói “Tạo bản thử mới” hoặc “Create a new trial”, chạy `python -B -m shared.engine.trial new` từ dự án chính rồi trả đường dẫn. Nếu user chọn tên, truyền thêm tên đó. Nếu thiếu Python, dùng hướng dẫn cài trong HARNESS.

## Phiên đầu

Chưa có memory đã xác nhận thì chào và mời “Trước khi làm, chị dạy em cách chị làm nghề nhé.” Mỗi lượt hỏi 1–2 câu theo HARNESS mục 2. Đọc lại để user xác nhận rồi lưu.

- Khi đủ hồ sơ làm việc, cách nhận JD, sàng lọc và luật cơ bản, hỏi “Chị để JD ở đâu, hay cần em làm gì?”
- Nếu user dán JD giữa buổi dạy, lưu vào `input/` của run ở trạng thái chờ học. Nói phần còn thiếu. Nếu user nói “làm luôn”, tiếp tục run đó.
- Có memory thì vào việc theo cách đã học. Bước chưa dạy thì dùng HARNESS và hỏi 1–2 câu. Kiểm công cụ lúc cần.

Khi làm trên trang tuyển dụng, dùng agent-browser trong Chrome của user và áp giới hạn ở cấu hình. User tự bấm gửi tin, InMail và kết nối. Chỉ ghi graduated sau lựa chọn rõ ràng của user, kèm nguyên văn và giờ.
Mỗi việc mở một run theo HARNESS. Lưu đầu vào và nháp, hỏi duyệt rồi mới có `output/`. Ghi phản hồi nguyên văn và chỉ học vào `memory/` sau xác nhận. Nếu khả năng của môi trường chưa rõ, nói điểm đang vướng bằng lời thường.

## Lệnh
- Cài đặt: Python 3.11 trở lên. Chrome và công cụ trình duyệt lấy theo nhu cầu như trong HARNESS.md.
- Chạy: mở thư mục dự án trong agent và giao việc theo HARNESS.md.
- Test toàn bộ: `python -B -m shared.tests.run` · một file: `python -B -m unittest shared.tests.test_run_log`.
- Kiểm mục lục: `python -B -m shared.engine.build_arsenal --check`.

## Tài liệu của dự án
- `docs/design.md`: thiết kế đã chốt — mục tiêu, phạm vi, kiến trúc, luồng dữ liệu, giao diện giữa các phần, phép thử nghiệm thu. Đổi kiến trúc thì sửa file này trước khi sửa code; chỉ mô tả hiện trạng, lý do nằm ở `docs/decisions/`.
- `docs/decisions/`: mỗi quyết định kiến trúc một file ngắn — bối cảnh, quyết định, phương án đã loại và vì sao.
- `docs/tasks/`: mỗi phần việc một file, đặt tên `<MÃ>-<số>-<tên-ngắn>.md`; xong thì chuyển vào `docs/tasks/done/`.
- `docs/progress.md`: tối đa 60 dòng, ghi đè mỗi lần kết phiên — đang mở việc gì, ai làm, trạng thái; vừa xong gì; đang chờ người dùng gì; bẫy đã biết.
- `docs/shots/`: ảnh chụp khi chạy thử, làm bằng chứng; ảnh không còn phần việc nào trỏ tới thì xoá.

## Đọc gì khi bắt đầu
- Luôn đọc file này và `docs/progress.md`; việc của mình thì đọc đúng file phần việc đó.
- Chỉ đọc `docs/design.md` khi việc đụng kiến trúc hoặc giao diện giữa các phần; chỉ mở phần việc cũ khi phần việc hiện tại trỏ tới nó. Không quét cả `docs/`.

## Phần việc
- File phần việc gồm: **Đề bài** (kỳ vọng của người dùng chép nguyên lời, mục tiêu 1–3 câu, ngoài phạm vi, giao diện được dùng) · **Phép thử** (ai bấm gì, thấy gì, trong bao lâu, điều gì không được xảy ra; chỉ ghi thứ thấy được hoặc đo được) · **Việc cần làm** (ô đánh dấu) · **Báo cáo** (đã đổi gì, lệnh và kết quả dán nguyên, lệch so với đề bài, giả định kỹ thuật) · **Soát** (kết quả: ĐẠT, HỎNG hoặc CHƯA ĐO ĐƯỢC, kèm lý do).
- Phần việc tự đủ: đọc một file là hiểu việc, không phải lần ngược chuỗi.
- Mỗi phần việc một agent làm, trên một nhánh riêng; không sửa file thuộc phần việc đang mở của agent khác, cần đụng thì báo agent điều phối.
- Ai ghi phần người đó: không sửa mục đã ghi của bên kia; bất đồng thì ghi thêm ở mục Soát.
- Giả định kỹ thuật mà sai thì tốn công làm lại: ghi ba dòng — quyết định gì · vì sao chọn · sai thì phải làm lại gì.
- Soát HỎNG thì người làm sửa thêm một vòng; HỎNG lần hai thì dừng, đưa người dùng đúng hai phương án bằng lời thường, kèm hậu quả và một khuyến nghị. CHƯA ĐO ĐƯỢC thì sửa phép thử trước, không sửa sản phẩm.
- Phép thử phải biết đỏ: làm hỏng thử một chỗ để chắc nó báo lỗi.

## Git và pull request
- Luật phải đúng mọi lần thì giao cho máy giữ, không trông vào agent nhớ: dựng ngay khi tạo dự án một CI chạy test và lint cho mọi pull request, một bước quét bí mật trước khi commit, và nhờ người giữ quyền repo khoá nhánh chính chỉ nhận merge qua pull request đã xanh.
- Không push thẳng lên nhánh chính. Mỗi phần việc một nhánh tên `<MÃ>-<số>-<tên-ngắn>`, xong thì push nhánh và mở pull request.
- Pull request ghi: phần việc nào, đã đổi gì, lệnh test và kết quả, ảnh chụp nếu có giao diện, rủi ro còn lại. Test tự động của repo phải xanh trước khi xin duyệt; người có quyền trên repo duyệt và merge.
- Trước khi làm, kéo nhánh chính mới nhất về; trùng sửa với người khác thì báo, không ghi đè thay đổi của họ.
- Không commit mật khẩu, khoá, token hay file cấu hình chứa chúng: bí mật nằm trong `.env` (đã có trong `.gitignore`), repo chỉ giữ `.env.example`. Lỡ đẩy bí mật lên thì báo ngay để đổi khoá; xoá file sau đó không đủ vì lịch sử git vẫn giữ.

## Bằng chứng
- Thứ thấy trên màn hình chỉ kết luận được khi đã chạy bản thật và có ảnh trong `docs/shots/`.
- Kết quả lệnh (test đạt hay hỏng, file lành hay hỏng, mã hoá ký tự) chỉ bên đã chạy lệnh trên chính máy đó mới kết luận được, kèm lệnh và kết quả.
- Đọc file qua lớp trung gian (thư mục đồng bộ, máy ảo, bản sao) thì ghi "chưa kiểm trên máy thật" cho tới khi có lệnh chạy trên máy thật.
- Hai bên bất đồng thì bằng chứng thắng lập luận.

## Quy ước riêng của dự án
- Windows PowerShell 5.1 cần $OutputEncoding UTF-8 khi gửi JSON. Xem cách thiết lập trong HARNESS.md.
- Chạy Python với -B để tránh sinh __pycache__. Dùng mock cho mạng và trình duyệt khi test.
- Nếu đẩy nhánh hoặc mở pull request trên GitHub, phải có xác nhận của người dùng.

## Chuẩn README
- Áp cho README của mọi repo và mọi dự án trên máy, kể cả dự án chưa đưa lên git.
- Đoạn đầu phải để người không biết code hiểu công cụ làm gì và họ được lợi gì; chi tiết kỹ thuật xuống dưới.

```
# <Tên dự án> v<phiên bản>

[huy hiệu shields.io: license · ngôn ngữ + phiên bản · hạ tầng chính · nền tảng · số phép thử đã đạt]

> **Một câu: công cụ này làm gì, cho ai.**
> Một dòng luồng: ai đưa gì vào -> công cụ làm gì -> kết quả xuất hiện ở đâu.

## 🎯 Ai làm gì
## 🔄 Luồng chạy
## 🚀 Cài đặt
## 📋 Dùng thế nào
## ❓ Hỏng thì làm gì
```

- Tiêu đề mục có emoji dẫn đầu để quét nhanh bằng mắt.
- **Ai làm gì**: bảng ba cột Vai trò, Việc, Cần biết code?; cột cuối trả lời thẳng Có hoặc Không.
- **Luồng chạy**: sơ đồ ASCII trong khối mã, không dùng ảnh, vì ảnh gãy khi đổi chỗ.
- Huy hiệu chỉ ghi thứ kiểm được: số phép thử đã đạt là con số thật, không phải trang trí.
- Huy hiệu số phép thử cập nhật trong cùng lần chạy phép thử; lệnh và kết quả dán vào Báo cáo của phần việc đó.
- Agent tự viết hoặc cập nhật README theo chuẩn này khi dựng dự án và khi xong một phần việc làm đổi cách dùng, phiên bản hoặc số phép thử; không chờ được yêu cầu.

## Ngôn ngữ
- Tài liệu dự án, README và phần việc viết tiếng Việt có dấu; tên file, lệnh, mã và đường dẫn giữ nguyên.
- Tên mục, trạng thái (ĐẠT, HỎNG, CHƯA ĐO ĐƯỢC) viết đúng từng chữ như file này, vì nhiều agent cùng ghi vào một file.

## Sản phẩm có AI agent chạy bên trong
- Hai việc khác nhau, đọc khác nhau. Được giao **vận hành** (chạy skill, làm việc nghiệp vụ bằng sản phẩm): đọc `description` của các skill trong `skills/`, mở `SKILL.md` của skill cần chạy, đọc `memory/MEMORY.md`; chỉ mở `engine/ARSENAL.md` khi cần công cụ dùng chung; không đọc `docs/`. Được giao **sửa sản phẩm**: đọc theo mục "Đọc gì khi bắt đầu".
- Skill theo chuẩn skill mở phổ biến nhất lúc làm (hiện là Agent Skills): mỗi skill một thư mục `skills/<tên>/` gồm `SKILL.md` (frontmatter `name` trùng tên thư mục, `description` nói làm gì và khi nào dùng; thân dưới 500 dòng), `scripts/` (công cụ riêng của skill), `references/` (recipe và kiến thức riêng, đọc khi cần), `assets/` (mẫu, dữ liệu tra cứu). Lệnh chạy từng skill ghi trong `SKILL.md` của nó. Cấu hình không chứa bí mật đặt ở `skills/<tên>/config.*`, phép thử riêng ở `skills/<tên>/tests/` và chạy cùng lệnh test toàn bộ của repo.
- Công thức nối nhiều skill là một skill riêng trong `skills/`, gọi các skill khác theo tên. Code điều phối chọn skill nằm trong `engine/` và chọn dựa trên `description` của skill, không giữ danh sách skill viết tay ở chỗ khác.
- Công cụ dùng chung (`engine/`): package code bình thường, mỗi hàm có docstring và phép thử; `engine/ARSENAL.md` do script sinh từ docstring, không sửa tay. Công cụ chỉ một skill dùng thì nằm trong `scripts/` của skill đó; skill thứ hai cần thì chuyển lên `engine/`, không giữ hai bản. Script nháp dùng tới lần thứ hai thì chuyển vào đúng chỗ, kèm phép thử và docstring. Công cụ cần cho agent hay ứng dụng bên ngoài gọi thì đóng thành dịch vụ theo chuẩn kết nối agent phổ biến nhất lúc làm (hiện là MCP).
- Bộ nhớ tách theo loại. Cách làm nằm trong `SKILL.md`, không nằm trong memory. Sự thật và recipe dùng chung cho nhiều skill nằm trong `memory/`: mỗi file một chủ đề, có `name` và `description`, có đúng một dòng trong `memory/MEMORY.md` (tối đa 100 dòng); thứ chỉ một skill dùng thì nằm trong `references/` của skill đó. Log, trace, checkpoint, cache nằm ở thư mục chạy, không thuộc memory; ca chạy tốt đáng làm mẫu thì chép gọn vào `references/`.
- Giữ memory gọn: sửa thẳng file cũ thay vì thêm file mới, xoá file đã sai hoặc lâu không dùng; không ghi mật khẩu, khoá, dữ liệu cá nhân.
- Phần riêng của từng trang web hay từng hãng là recipe, không viết thành module riêng.
- `memory/source/` là tài liệu người dùng thả vào, không ai sửa hay xoá trừ khi người dùng yêu cầu đích danh.
- Dữ liệu các lần chạy (kết quả, log, ảnh chụp, checkpoint) nằm ở `runs/`, không vào git; kết quả cần giữ làm mẫu thử thì chép gọn vào `tests/` của skill. Profile trình duyệt, cache và bộ đếm riêng máy chỉ nằm ở `.local/`, không vào git, và khai trong cấu hình.
- Mỗi file sinh ra đặt đúng chỗ theo vai ngay lúc sinh; chạy lại cùng việc thì ghi đè hoặc dùng mã lần chạy mới, không hậu tố `-v2`, `-new`, `-final`, `copy`.
- Phép thử đơn vị chạy offline: mạng và trình duyệt phải mock hoặc skip.
