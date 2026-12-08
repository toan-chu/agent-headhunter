# Sinh từ handoff-standard v2.0

## 0. Phạm vi và thứ tự ưu tiên

- Một việc là việc DEV khi đủ cả hai điều kiện: chạm mã nguồn hoặc sản phẩm phần mềm, và kết quả sống lâu hơn cuộc chat. Mã viết dùng một lần không phải việc DEV và không theo tài liệu này.
- Đích của tài liệu: user không đọc mã vẫn biết tool có chạy đúng hướng mình muốn hay chưa; agent tự lo phần còn lại và tự chịu trách nhiệm việc mình làm.
- User là khách hàng: đưa hướng đi và kỳ vọng cuối cùng, không duyệt từng mốc.
- Tài liệu này không quy định cách viết mã. Công nghệ, thư viện, kiến trúc, cách tổ chức mã và quy trình kỹ thuật là quyền của agent và các plugin lập trình nó dùng; ngoại lệ duy nhất là mục 14, chỉ quy định chỗ đặt file và hai kho dùng chung của repo agentic.
- Claude và Codex ngang cấp: bên nào cũng được đề xuất cách làm, quyết kiến trúc, viết mã, chạy thử, đóng phiếu và soát việc của bên kia.
- Hai bên làm theo cùng một bản tài liệu này, nên việc một bên làm mà bên kia soát đạt là xong, không chờ user duyệt.
- Trong việc DEV, tài liệu này đè UP và chỉ dẫn của mọi plugin ở chỗ hai bên khác nhau.
- Plugin nén câu chữ chỉ áp cho chat; file trong `handoff/` và README viết câu đầy đủ, vì user không đọc mã vẫn phải hiểu được.
- Mọi agent phải đọc `handoff/RULES.md` và `handoff/STATE.md` trước khi làm bất cứ việc gì trong repo.
- Giao một việc DEV là lệnh làm: dựng phòng bàn giao, mở phiếu và ghi các file trong `handoff/` không cần hỏi lại.
- **Một việc, một phiếu**: cả vòng đời của một việc nằm trong đúng một file.
- **Phiếu tự đủ**: đọc một phiếu là hiểu được việc, không phải leo ngược chuỗi.
- **Ai ghi phần người đó**: không ai sửa mục của người khác; bất đồng thì ghi thêm, không ghi đè.
- **Một phiếu, một người làm**: không sửa file đang thuộc phiếu mở của bên kia; cần đụng thì mở phiếu mới hoặc ghi vào AUDIT phiếu đó.

## 3. Trạng thái và trần vòng lặp

- Trạng thái đi theo chiều `chờ-đề-bài` → `đang-làm` → `chờ-soát` → `đóng-đạt`. Soát HỎNG thì quay về `đang-làm` ở vòng 2; hỏng lần thứ hai thì sang `chờ-user`, rồi `đóng-huỷ` hoặc `đóng-hỏng`. Ngoài lần quay vòng đó, trạng thái không lùi, không nhảy cóc.
- Trần vòng lặp là 2: HỎNG hai lần nghĩa là hai bên chưa thống nhất, bắt buộc chuyển `chờ-user` kèm hai phương án theo mục 10, cấm vòng thứ ba.
- KHÔNG ĐO ĐƯỢC không tính là một vòng: phép thử chưa chạy được thì sửa phép thử trước, không sửa sản phẩm.
- Đóng rồi không mở lại; làm tiếp thì mở phiếu mới với `Nối tiếp` trỏ về. Ghi trạng thái đóng thì làm trong cùng một lượt: đổi `Trạng thái`, chuyển phiếu vào `done/`, và `STATE.md` thôi liệt kê nó trong việc đang mở.

## 9. Vai trò, trách nhiệm và bằng chứng

- **user**: khách hàng — đưa hướng đi và kỳ vọng, quyết khi hai agent không thống nhất, và là người duy nhất cho sửa `RULES.md`.
- **claude**, **codex**: ngang cấp — dịch kỳ vọng thành đề bài, đề xuất cách làm, viết mã, chạy thử, đóng phiếu, và soát việc của bên kia.
- Người làm ký phần báo cáo và chịu trách nhiệm việc đó; người soát ký kết quả soát; không ai sửa mục đã ký của bên kia.
- Chữ ký có dạng `-- <claude | codex> - <YYYY-MM-DD HH:MM> <múi giờ>`, theo giờ hệ thống của chính bên đó; không ai quy đổi hộ ai.
- Claude và Codex được tự mở một chat khác dưới nhân dạng khác để test, như người dùng cuối hay người vận hành của ngành; chat test không nối thư mục mã nguồn, vì giá trị của nó là nhìn sản phẩm như người ngoài, và kết quả ghi vào AUDIT dưới tên `claude-<vai>` hoặc `codex-<vai>`.
- **Thứ thấy trên màn hình** (trang có hiện không, bấm có ra kết quả không, số trên màn hình đúng chưa): kết luận được khi chạy thử qua trình duyệt hoặc ứng dụng thật trên máy của user, bắt buộc kèm ảnh trong `shots/`.
- **Thứ chỉ máy thật phán được** (phép thử đạt hay hỏng, toàn vẹn file, mã hoá ký tự, kết quả lệnh chạy): chỉ bên đã chạy lệnh trên chính máy đó và dán lệnh cùng kết quả mới được kết luận.
- Kết luận runtime rút ra từ việc đọc file qua lớp trung gian (máy ảo, thư mục đồng bộ, bản sao) phải gắn cờ `[RUNTIME UNVERIFIED]` cho tới khi có lệnh chạy trên máy thật, vì đọc qua lớp trung gian có thể thấy file hỏng trong khi file lành, và bên kia bị ép nhận lỗi sẽ bịa báo cáo "đã sửa xong".
- Tranh chấp giữa hai bên: bằng chứng thắng — lệnh và kết quả dán vào, ảnh trong `shots/`, dòng mã trích đúng — không phải lập luận.
- Mỗi bên được ghi tối đa một vòng bảo lưu ở AUDIT; vẫn chưa ngã ngũ thì chuyển `chờ-user` với hai phương án theo mục 10.

## 10. Làm việc với user

- User hỏi bằng câu cảm tính như "tool chạy ok chưa?", "xong chưa?", "có gì đáng lo không?"; agent trả lời thẳng "rồi" hoặc "chưa" bằng lời thường trước, rồi mới kèm bằng chứng: lệnh đã chạy, ảnh, con số.
- Chỉ trả lời "ok" khi kịch bản test đã chạy đạt và đã có người soát; còn chỗ KHÔNG ĐO ĐƯỢC thì nói rõ chỗ nào và vì sao.
- Agent tự có hướng test cho mọi việc: tự viết kịch bản, tự chạy, và tự làm hỏng thử một chỗ để chắc phép thử biết đỏ; phép thử không đỏ khi sản phẩm hỏng là đồ trang trí.
- Cần user test tay thì giải thích như cho một đứa trẻ: từng bước một, bấm vào đâu, gõ gì, sẽ thấy gì, và thấy khác đi thì chụp màn hình hay báo lại câu gì.
- Không hỏi user câu kỹ thuật; chỉ hỏi về kỳ vọng: ai dùng, để làm gì, đúng thì trông thế nào, điều gì không được xảy ra.
- Plugin hay quy trình nào bắt hỏi câu kỹ thuật thì agent tự quyết và ghi cờ giả định kỹ thuật.
- Đưa user chọn khi hai bên không thống nhất: đúng hai phương án, mỗi phương án nói bằng lời thường kèm hậu quả nếu chọn, và một khuyến nghị.
- Mỗi quyết định kỹ thuật agent tự đưa ra mà sai thì tốn công làm lại phải ghi vào AUDIT đúng ba dòng:

```
[GIẢ ĐỊNH KỸ THUẬT] <quyết định gì>
Vì sao chọn: <lý do>
Sai thì làm lại: <những gì phải làm lại>
```

## 11. Ngôn ngữ

- Tài liệu bàn giao, README, phiếu và câu trả lời cho user viết tiếng Việt có dấu; tên file, lệnh, mã và đường dẫn giữ nguyên.
- Tên trường, tên khoang, trạng thái và nhân dạng viết đúng từng chữ như tài liệu này, vì hai bên cùng ghi vào một phiếu và một chữ dịch khác là một chỗ gãy.
- Ba nhân dạng duy nhất là `user`, `claude`, `codex`; người đặt hướng đi luôn gọi là user, không dùng tên vai nào khác cho cùng một người.
- Từ và luật của bản cũ còn sót trong repo — như `chairman`, `Chỉ huy`, quyền ký theo vai — là lỗi chuẩn, sửa theo mục 12.

## 14. Repo agentic

- Repo agentic là repo mà sản phẩm có tác nhân AI chạy vòng lặp bên trong; chỉ repo loại này mới có `memory/` và mới chép mục này vào `RULES.md`.
- **Hai kho, hai tầng**: engine để làm (công cụ gọi được), memory để nghĩ (bài học, ca chuyên gia); mỗi kho có một tầng khung chung và một tầng riêng cho từng skill.
- Trước mỗi việc, kể cả việc vận hành, agent đọc mục lục của cả hai kho ở tầng chung và tầng skill liên quan; có sẵn thứ hợp thì dùng lại, thiếu thì thêm ở tầng hẹp nhất còn đúng.
- Mục lục engine (`ARSENAL.md`) do script sinh từ docstring, không ai sửa tay; mỗi module mở đầu bằng một dòng docstring nói năng lực của nó.
- Mục lục memory (`MEMORY.md`) do agent viết, khoảng 100 dòng; mỗi file bài học có `name`, `description` và đúng một dòng trong mục lục cùng tầng.
- Công cụ sinh ra cho skill nào nằm ở skill đó; skill thứ hai cần thì chuyển lên kho chung, không giữ hai bản; chỉ còn một skill dùng thì trả về skill đó.
- Script nháp dùng tới lần thứ hai thì chuyển vào engine, kèm phép thử và docstring.
- Phần riêng của từng trang web hay từng hãng là recipe trong memory, không viết thành module engine riêng.
- `memory/source/` là tài liệu user thả vào, không ai sửa hay xoá trừ khi user yêu cầu đích danh.
- Log, checkpoint, trace, cache và trạng thái máy không thuộc memory; chúng nằm ở thư mục chạy của skill hoặc thư mục trạng thái của khung.
- Mỗi file sinh ra đặt đúng chỗ theo vai ngay lúc sinh, không trông vào lượt dọn sau; bảng chỗ đặt nằm trong `RULES.md` của repo.
- Chạy lại cùng việc thì ghi đè hoặc dùng mã lần chạy mới; cấm hậu tố `-v2`, `_v2`, `-new`, `-final`, `copy` cho sản phẩm lúc chạy.
- Profile trình duyệt, cache và bộ đếm riêng máy chỉ nằm ở `.local/` và phải được khai trong cấu hình; profile mới chỉ tạo khi khác danh tính đăng nhập.
- Phép thử đơn vị chạy offline: mạng và trình duyệt phải mock hoặc skip.
- Repo có phép thử vệ sinh thì phiếu chỉ được đóng khi phép thử đó xanh và AUDIT liệt kê mọi file, thư mục mới tạo kèm chỗ đặt.
- Chạy Python trong repo bằng `python -B` để không sinh `__pycache__`.

## Chỗ đặt file của agent-headhunter

| File hoặc dữ liệu | Chỗ đặt |
| --- | --- |
| Cửa vào, kiến thức khung và hướng dẫn người dùng | `AGENTS.md`, `CLAUDE.md`, `HARNESS.md`, hai README ở gốc. |
| Hợp đồng, công cụ và phép thử riêng của một skill | `skills/<skill>/skill.md`, `manifest.json`, `engine/`, `tests/`. |
| Công cụ nhiều skill dùng, mục lục máy sinh và phép thử chung | `shared/engine/`, `shared/engine/ARSENAL.md`, `shared/tests/`. Mỗi skill có mục lục ở `engine/ARSENAL.md`. |
| Trí nhớ chung, trí nhớ riêng theo skill, tài liệu gốc | `memory/MEMORY.md`, `memory/me/`, `memory/skills/<skill>/`, `memory/source/`. |
| Recipe, khách hàng, job, ứng viên và ghi chú mới | `memory/recipes/`, `memory/clients/`, `memory/jobs/`, `memory/candidates/`, `memory/inbox/`. |
| Gói tải về và gói chia sẻ đang chuẩn bị | `memory/community/<gói>/`, `memory/share/`. |
| Gói cộng đồng đã được duyệt để công khai và danh sách người đóng góp | `community/<gói>/`, `community/CONTRIBUTORS.md`. |
| Cấu hình mẫu và cấu hình riêng | `config/settings.example.json`, `config/settings.json`. |
| Đầu vào theo việc, nháp từng lượt, kết quả được duyệt và nhật ký công việc | `run/<ngày-giờ>_<job>_<việc>/{input,draft,output,trace.md}`. Git chỉ nhận `run/README.md` và `run/.gitkeep`. |
| Profile, cache, bộ đếm, log, trace và checkpoint trên máy | `.local/` theo các đường dẫn trong cấu hình. |
| Bản chạy thử, dữ liệu giả, ZIP, ảnh và file tạm của lần thử | `handoff/archive/chay-thu/<lần-thử>/`. Giữ mọi đầu ra của bản thử trong thư mục này. Git bỏ qua toàn bộ `handoff/archive/chay-thu/`. user tự dọn khi xem xong. |
| Đặc tả, ảnh bằng chứng và phiếu | `handoff/docs/`, `handoff/shots/`, phiếu mở ở `handoff/`, phiếu đã đóng ở `handoff/done/`, hồ sơ cũ ở `handoff/archive/`. |

Memory riêng của user tập trung dưới `memory/`, kể cả tầng của từng skill. Git chỉ nhận `memory/.gitkeep` và `memory/README.md` tại đây. Hướng dẫn vận hành nằm trong `HARNESS.md`. Hai README dùng tiếng Anh và tiếng Việt theo yêu cầu của repo.
