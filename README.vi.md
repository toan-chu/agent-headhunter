# agent-headhunter v0.1.0

[![Giấy phép MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB)](https://www.python.org/downloads/)
[![Công cụ trình duyệt agent-browser](https://img.shields.io/badge/browser%20tool-agent--browser-222222)](https://agent-browser.dev/)
![Máy mục tiêu Windows x64 và macOS](https://img.shields.io/badge/target-Windows%20x64%20%7C%20macOS-555555)
![43 phép thử offline đã đạt](https://img.shields.io/badge/offline%20tests-43%20passed-brightgreen)

> **Dạy trợ lý AI cách bạn làm headhunt rồi làm việc cùng trợ lý qua chat.**  
> Bạn đưa quy tắc hoặc ghi chú → xem lại điều trợ lý đã hiểu → giữ phần đã xác nhận trong thư mục riêng.

[Read in English](README.md) · [Chạy thử với dữ liệu giả](#chạy-thử-với-dữ-liệu-giả)

## 🎯 Ai làm gì

| Vai trò | Việc | Cần biết code? |
| --- | --- | --- |
| Headhunter | Dạy cách làm, xác nhận quy tắc, tự đăng nhập và tự bấm gửi tin. | Không |
| Trợ lý AI | Chỉ cách cài công cụ, đọc CV, đối chiếu với yêu cầu tuyển và lưu điều bạn xác nhận. | Không |

## 🔄 Luồng chạy

```text
Mở thư mục agent-headhunter
  -> gõ "chào" để chạy thử hoặc gửi ngay yêu cầu tuyển
  -> xác nhận điều trợ lý hiểu về công việc
  -> xem CV nào phù hợp và bằng chứng nào còn thiếu
```

## 🚀 Cài đặt

1. Đặt thư mục `agent-headhunter` ở chỗ dễ tìm trên Windows x64 hoặc macOS, chẳng hạn **Downloads**. Nếu nhận file ZIP, bấm chuột phải rồi chọn **Extract All / Giải nén tất cả** trên Windows, hoặc bấm đúp file trên Mac.
2. Mở ứng dụng **ChatGPT** từ menu Start trên Windows hoặc thư mục Applications trên Mac. Đăng nhập và chọn **Codex** trong menu. [Tải ChatGPT](https://chatgpt.com/download/).
3. Chọn **Add new project / Thêm dự án** hoặc nút mở thư mục. Mở thư mục `agent-headhunter` có file `AGENTS.md` ngay bên trong. Nếu thấy lựa chọn, mở chat **Local / This computer**. Bạn cũng có thể mở thư mục bằng Claude hoặc trợ lý khác và nhờ nó đọc `AGENTS.md`. [Hướng dẫn mở thư mục trong Codex](https://learn.chatgpt.com/docs/projects#use-local-projects-for-folders-and-codebases).
4. Nếu dùng thật, gõ **chào** hoặc gửi JD. Nếu đang dùng thử, [mở bản thử riêng](#chạy-thử-với-dữ-liệu-giả) trước khi gõ **chào**. Khi cần công cụ, trợ lý sẽ kiểm máy và chỉ từng bước cài. Nếu vừa cài mà vẫn báo thiếu, mở lại ứng dụng và nhắn **Kiểm lại giúp tôi món vừa cài.** [Google Chrome](https://www.google.com/chrome/) · [Node.js LTS](https://nodejs.org/en/download) · [agent-browser](https://agent-browser.dev/installation) · [Python](https://www.python.org/downloads/).

## 📋 Dùng thế nào

### Chạy thử với dữ liệu giả

Trong dự án chính, nhắn trợ lý **Tạo bản thử mới**. Trợ lý chạy `python -B -m shared.engine.trial new` và đưa đường dẫn. Mở thư mục đó thành dự án **Local / This computer** rồi gõ **chào**. Bản thử bắt đầu với trí nhớ mới.

Làm các bước dưới đây trong bản thử. Lưu cả ảnh và file tạm trong thư mục của bản đó. Git bỏ qua toàn bộ `handoff/archive/chay-thu/`, bạn có thể tự dọn thư mục này sau khi xem xong. Nếu được hỏi đang dùng trang tuyển dụng nào, nhắn **Hôm nay tôi thử bằng file giả, để phần kết nối trang tuyển dụng sau.**

1. **Dạy thử một quy tắc.** Khi trợ lý hỏi, nhắn **Trong lần thử này, chỉ tính phí khi ứng viên bắt đầu đi làm.** Trợ lý cần đọc lại ý đó. Nếu đúng, gõ **đúng** rồi kiểm xem trợ lý báo đã lưu. Nếu đọc sai, sửa lại và chờ nghe lại.
2. **Chuẩn bị ba CV và một bản mô tả công việc (JD).** Nhắn **Tạo giúp tôi bốn file giả có tên cv-a.txt, cv-b.txt, cv-c.txt và jd-thu.txt. Cho tôi đường dẫn thư mục. JD Quản lý vận hành kho cần điều phối ca kho, kiểm soát tồn kho và kinh nghiệm WMS, tức phần mềm quản lý kho. Kho lạnh là điểm cộng.** Gửi kèm ba dòng mẫu dưới đây.

   - **CV A.** Tư vấn triển khai WMS tại công ty phần mềm kho 2019–2025. Đào tạo nhân viên khách hàng về điều phối ca kho trên phần mềm. Cấu hình module kiểm soát tồn kho.
   - **CV B.** Trưởng ca kho lạnh tại công ty kho thuê 2018–2025. Trực tiếp phân ca 40 nhân viên, xử lý chênh lệch tồn kho hằng tuần, độ chính xác tồn kho 99,8%. Dùng WMS hằng ngày.
   - **CV C.** Kỹ năng: điều phối ca kho, kiểm soát tồn kho, WMS, kho lạnh.

   Mở thư mục trợ lý trả về. Dùng File Explorer trên Windows hoặc Finder trên Mac để sao chép `cv-a.txt`, `cv-b.txt`, `cv-c.txt` và `jd-thu.txt` vào `memory/inbox/` của **bản thử**.
3. **Xem bảng tiêu chí rồi chấm CV.** Nhắn **Đọc ba CV và lập bảng tiêu chí từ JD. Công ty giả bán dịch vụ kho thuê cho nhà bán lẻ. Vị trí trực tiếp điều phối ca và chịu trách nhiệm độ chính xác tồn kho. Hỏi tôi nếu còn thiếu thông tin.** Khi bối cảnh và bảng tiêu chí đúng, gõ **Tôi xác nhận bảng tiêu chí này.** Sau đó nhắn **Chấm ba CV theo bảng đã chốt.** Bạn sẽ thấy thứ tự gợi ý **B → A → C**. CV C được ghi **Chưa đủ bằng chứng** vì chỉ liệt kê kỹ năng.
4. **Thử câu xác nhận mơ hồ.** Nhắn **Cho tôi thử lựa chọn Graduate của mục chấm CV.** Khi trợ lý đưa lựa chọn, gõ **ok làm đi** vào ô chat. Trợ lý cần hỏi lại và giữ **learning**, nghĩa là vẫn đang học. Chọn **Dạy thêm** để kết thúc lượt thử.
5. **Tạo một gói chia sẻ thử.** Nhắn **Cho tôi xem trước gói thu-nghiem từ bài học giả “ghi rõ kinh nghiệm nào liên quan đến JD trước khi chấm”.** Khi nội dung đã đúng, nhắn **Tôi duyệt bản này. Tạo ZIP thử và gửi đường dẫn file cho tôi.** Mở `memory/share/thu-nghiem.zip` để xem file thông tin gói `manifest.json` và ghi chú `.md`. Nếu bạn yêu cầu mở email, trợ lý chỉ mở bản nháp. Bạn tự đính kèm và bấm gửi.

### Khi có ca tuyển thật

Gửi JD ngay trong chat để trợ lý làm rõ công việc với bạn. Dạy thêm về phí, thời gian bảo hành, nguồn tìm và cách sàng lọc khi các nội dung đó phát sinh. [Quy trình chuẩn](HARNESS.md) · [Trí nhớ riêng](memory/README.md).

Khi muốn dùng trang tuyển dụng, cho trợ lý biết trang bạn dùng và tự đăng nhập Chrome. Trợ lý đọc tab bạn mở trong giới hạn đã đặt. Bạn tự đổi màn hình, lưu vào project, gửi tin, InMail hoặc lời mời kết nối. Bạn cũng có thể nhờ xuất nghiên cứu công ty sang HTML hoặc PowerPoint, hoặc xem trước gói chia sẻ đã ẩn danh.

## ❓ Hỏng thì làm gì

- **Trợ lý mở sai thư mục.** Kiểm tra cửa sổ chọn thư mục đang trỏ tới nơi có `AGENTS.md`. Chụp cửa sổ đó nếu cần người gửi hướng dẫn kiểm lại.
- **Công cụ còn thiếu hoặc file khó đọc.** Nhờ trợ lý nêu tên công cụ hoặc file và cách xử lý. Nếu lần thử vướng định dạng, dùng lại CV mẫu TXT. Chụp tên công cụ và dòng lỗi khi cần báo lại.
- **Chrome chưa kết nối.** Nếu bạn đang thử tính năng này, mở đúng tab, đăng nhập và bấm cho phép nếu Chrome hỏi. Nhờ trợ lý thử đọc tên hoặc nội dung tab. [Hướng dẫn kết nối Chrome](https://agent-browser.dev/cdp-mode#auto-connect).
- **Kết quả khác hướng dẫn.** Chụp câu vừa gõ và phần trả lời, ghi số bước rồi gửi cho người đưa bạn repo hoặc hướng dẫn. Trên Windows dùng **Win + Shift + S**, trên Mac dùng **Shift + Command + 4**. Che thông tin thật trước khi gửi.

### Kiểm tra dành cho người bảo trì

Chạy `python -B -m shared.tests.run -v` và `python -B -m shared.engine.build_arsenal --check` từ thư mục dự án. Trên Mac có thể dùng `python3`. Đã chạy 43 phép thử offline trên Windows. Lần đầu mở chat, kết nối Chrome thật và lần chạy macOS đang chờ kiểm chứng.

