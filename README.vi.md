# 💬 agent-headhunter v0.1.0

**Trợ lý headhunt làm việc cùng bạn qua chat và học cách bạn tuyển.**\
Bạn có thể giao việc từ đọc bản mô tả công việc đến tìm người, xem CV và chuẩn bị bản gửi khách.\
Trợ lý đưa bản nháp để bạn sửa hoặc duyệt. Những gì bạn dạy và xác nhận được lưu trong thư mục dự án trên máy.

📄 [Giấy phép MIT](LICENSE) · 🧪 **53 phép kiểm tự động** · [Read in English](README.md)

## 🎯 Ai làm gì

- **Bạn** dạy cách làm, chốt tiêu chí tuyển, quyết định dùng nguồn nào và duyệt kết quả. Bạn tự đăng nhập và tự liên hệ.
- **Trợ lý** làm rõ yêu cầu tuyển, tìm và sắp xếp bằng chứng, soạn tài liệu để bạn duyệt và giữ những quy tắc bạn xác nhận. Bạn chỉ cần nhắn bằng lời thường.

## 🔄 Luồng chạy

~~~text
Tải ChatGPT > Mở thư mục trong Codex > Trợ lý đọc cách làm
         |
         v
Phiên đầu: "Trước khi làm, chị dạy em cách chị làm nghề nhé."
         |
         v
Dạy nghề > Giao việc hoặc dán JD > run/ (thư mục của việc đó)
                                     |
                                     v
                         Đầu vào > Bản nháp + trace (nhật ký)
                                     |
                                     v
                         Bạn duyệt? --- Cần sửa > Nhắn chỗ sửa
                              |                  > Nhật ký + nháp mới
                              |                          |
                              |<-------------------------+
                          Duyệt
                              |
                              v
                       output/ (bản đã duyệt)
                              |
                              v
                Đọc lại bài học > Bạn xác nhận > memory/
~~~

Nếu đã dạy trước đó, trợ lý vào việc ngay và chỉ hỏi thêm ở bước còn thiếu. Bạn có thể dán JD trong lúc dạy. Trợ lý cất JD, nói còn cần hỏi gì và tiếp tục cùng một lần làm khi bạn nhắn **làm luôn** hoặc khi dạy xong.

### 🔍 Thứ tự tìm ứng viên

~~~text
JD và tiêu chí đã chốt
   |
   v
Kho CV trên máy
   | còn thiếu hồ sơ
   v
Công cụ tuyển dụng bạn đã mua hoặc được phép dùng
   | không có công cụ phù hợp
   v
DuckDuckGo > Bạn duyệt chuỗi từ khóa > Trợ lý mới tìm

Mỗi nguồn > Ghi nguồn và góc tìm > Gộp trùng > Bạn xem và duyệt
~~~

Ba góc tìm là **nhà cung cấp, khách hàng và đối thủ** của bên nhờ tuyển. Trợ lý hỏi công ty nào không được tiếp cận trước khi tìm.

## 🚀 Cài đặt

1. **Tải ứng dụng ChatGPT trên máy.** Cài và mở ứng dụng, đăng nhập, rồi chọn **Codex**. [Tải ChatGPT](https://chatgpt.com/download/) · [Ứng dụng ChatGPT trên máy](https://learn.chatgpt.com/docs/app).
2. **Tải dự án từ GitHub.** Trên trang agent-headhunter, chọn **Code → Download ZIP**. Vào **Downloads**. Trên Windows, bấm phải vào file ZIP và chọn **Extract All / Giải nén tất cả**. Trên Mac, bấm đúp vào file ZIP. Nếu Windows tạo hai thư mục cùng tên, mở vào lớp trong, tới khi bạn thấy file AGENTS.md ngay bên trong. [Trang GitHub của dự án](https://github.com/toan-chu/agent-headhunter) · [Cách tải ZIP](https://docs.github.com/en/repositories/working-with-files/using-files/downloading-source-code-archives).
3. **Mở thư mục trong một dự án Local.** Trong Codex, thêm dự án trên máy và chọn thư mục vừa tìm. Nếu đã tạo dự án, mở menu của dự án, chọn **Edit project (Sửa dự án) → Add folder (Thêm thư mục)**. Nếu dự án có nhiều thư mục, dùng **Make primary (Đặt làm chính)** cho thư mục agent-headhunter, rồi mở chat mới trong dự án. [Hướng dẫn dự án cục bộ](https://learn.chatgpt.com/docs/projects#use-local-projects-for-folders-and-codebases).
4. **Nhắn “Chào, hướng dẫn tôi dạy bạn cách tuyển nhé”.** Bạn có thể nói chuyện ngay. Nếu Codex hỏi quyền chạy lệnh khi đọc tệp hoặc lưu điều bạn dạy, đọc yêu cầu rồi bấm cho phép nếu đúng việc bạn vừa giao.
5. **Chỉ chỗ kho CV nếu bạn có.** Dùng thư mục CV có sẵn, hoặc tạo thư mục cv-database cạnh thư mục dự án khi cần. Nhắn “Kho CV của tôi ở thư mục này” và đưa đường dẫn. Trợ lý đọc CV tại chỗ và hướng dẫn nếu ứng dụng cần quyền đọc thư mục đó.

~~~text
Downloads
  agent-headhunter-main
    agent-headhunter-main   <-- chọn nơi thấy AGENTS.md
      AGENTS.md
  cv-database              <-- kho CV tùy chọn, để ngoài dự án
~~~

🔧 **Công cụ dùng khi tới việc.** Trợ lý có thể nhờ bạn cài Python để đọc file, lưu trí nhớ và tạo tài liệu. Chrome và agent-browser dùng khi bạn muốn mở trang tuyển dụng. Node.js cung cấp npm nếu bạn chọn cài agent-browser qua npm. Trợ lý kiểm từng món và chỉ chỗ bấm khi cần. [Python](https://www.python.org/downloads/) · [Chrome](https://www.google.com/chrome/) · [Node.js](https://nodejs.org/en/download) · [agent-browser](https://agent-browser.dev/installation).

## 📋 Dùng thế nào

### 🧰 Trợ lý làm được gì

✅ Dùng được · 🧪 Cần bạn dạy thêm hoặc cùng kiểm trên nguồn của bạn · 🔜 Sắp có

| Chặng | Việc | Mức | Bạn nói gì |
| --- | --- | --- | --- |
| Nhận việc | Nhận và làm rõ JD (bản mô tả công việc) | ✅ | “Đọc JD này và hỏi phần còn mơ hồ.” |
| Nhận việc | Nghiên cứu công ty nhờ tuyển | 🧪 | “Tìm công ty bán gì, bán cho ai và vị trí này làm gì. Kèm nguồn.” |
| Nhận việc | Chốt scorecard (bảng tiêu chí cần dùng khi xem CV) | ✅ | “Cho tôi xem tiêu chí bắt buộc và điểm cộng để chốt.” |
| Tìm người | Vẽ thị trường theo ba góc | 🧪 | “Cho tôi xem bên cung cấp, bên mua và đối thủ. Hỏi tôi những công ty phải tránh.” |
| Tìm người | Tìm trong kho CV trên máy | ✅ | “Tìm trong kho CV của tôi và xếp theo tiêu chí đã chốt.” |
| Tìm người | Tìm và lọc trên trang tuyển dụng bạn dùng | 🧪 | “Tôi dùng trang này. Cho tôi duyệt từng bước tìm đầu tiên.” |
| Tìm người | Tìm DuckDuckGo bằng Boolean (từ khóa kèm điều kiện) | 🧪 | “Soạn chuỗi tìm theo tiêu chí và ba góc. Cho tôi duyệt trước khi chạy.” |
| Tìm người | Đọc nhiều CV và gộp hồ sơ trùng | ✅ | “Đọc các CV này, gộp hồ sơ trùng và báo file nào chưa đọc được.” |
| Sàng lọc | Chấm theo bằng chứng và nêu điều chưa rõ | ✅ | “Ai trực tiếp làm việc cần tuyển? Còn phải hỏi gì?” |
| Sàng lọc | Chuẩn bị hồ sơ ẩn danh gửi bên tuyển | ✅ | “Soạn hồ sơ ẩn danh từ CV này để tôi xem trước.” |
| Tiếp cận | Soạn tin nhắn tiếp cận hoặc tin nhắn nhắc lại | ✅ | “Viết lời mở đầu ngắn và một tin nhắn hỏi thăm sau đó.” |
| Tiếp cận | Tự đặt lịch nhắc liên hệ lại | 🔜 | “Khi có nhắc lịch, nhắc tôi hỏi lại ứng viên sau ba ngày.” |
| Phỏng vấn | Soạn câu hỏi phỏng vấn và kiểm tra tham chiếu (hỏi người từng làm cùng) | 🧪 | “Soạn câu hỏi kiểm kinh nghiệm thực tế và mẫu hỏi người tham chiếu.” |
| Theo dõi | Theo dõi các vòng tuyển và sổ quyền giới thiệu | ✅ | “Ghi ứng viên đã vào vòng phỏng vấn và kiểm ai đã giới thiệu người này.” |
| Theo dõi | Chuẩn bị báo cáo tuần cho bên tuyển | ✅ | “Tóm tắt tiến độ tuần từ các mốc đã ghi để tôi duyệt.” |
| Chốt việc | Tự nhắc mốc offer (đề nghị tuyển), nhận việc và bảo hành | 🔜 | “Khi có nhắc lịch, nhắc tôi trước ngày nhận việc và ngày hết bảo hành.” |
| Tài liệu | Tạo deck (bộ slide) về công ty từ dữ kiện có nguồn | ✅ | “Tạo bộ slide từ các dữ kiện đã kiểm, ghi nguồn từng phần.” |
| Học nghề | Rút bài học sau ca | ✅ | “Đọc nhật ký, đề xuất bài học và hỏi tôi trước khi lưu.” |
| Học nghề | Chia sẻ và nhập kinh nghiệm cộng đồng | ✅ | “Cho tôi duyệt gói đã ẩn danh, hoặc nhập gói kinh nghiệm này.” |

### 💬 Dạy, sửa và duyệt

- **Dạy.** Kể cách bạn nhận JD, chọn người, sàng lọc và áp dụng quy tắc. Trợ lý hỏi 1–2 câu mỗi lượt. Nhắn **đúng** khi trợ lý đọc lại chính xác, rồi cho biết luật dùng cho mọi khách hay riêng ca này.
- **Sửa.** Bạn có thể nói “Ưu tiên kiểm kê trước, vì sai tồn kho là vấn đề chính.” Trợ lý lưu lời sửa vào nhật ký, làm lại và mời bạn duyệt lượt mới.
- **Duyệt.** Khi bảng tiêu chí đúng, nhắn “Tôi xác nhận bảng tiêu chí này.” Khi trợ lý đang hỏi duyệt kết quả, nhắn **duyệt** để lấy bản cuối. Câu **chưa duyệt, sửa phần…** đưa kết quả trở lại vòng sửa. Cuối việc, trợ lý đọc lại bài học để bạn chọn có lưu hay không.
- **Graduate.** Khi đã xem đủ các bước đã dạy cho một việc, nhắn **Graduate** nếu muốn trợ lý tự thực hiện các bước đó trong lần sau. Chọn **Dạy thêm** nếu muốn tiếp tục duyệt từng bước.

### 📂 Thư mục của bạn

| Tên | Có gì |
| --- | --- |
| [memory/](memory/README.md) | Trí nhớ riêng. Gồm cách tuyển, luật, bảng tiêu chí đã chốt và hồ sơ đã gộp. |
| [run/](run/README.md) | Một thư mục cho mỗi việc. Có đầu vào trong input/, từng bản nháp trong draft/, nhật ký trace.md và bản đã duyệt trong output/. |
| Kho CV | Thư mục ngoài dự án do bạn chọn. Trợ lý đọc tại chỗ và giữ file gốc ở đó. |

Git (công cụ đưa thay đổi lên GitHub) bỏ qua dữ liệu làm việc trong memory/ và run/. Kho CV ở ngoài dự án. Hỏi **“Mở thư mục của việc vừa làm”** để xem đầu vào, nháp, nhật ký và bản đã duyệt.

### 🛡️ Các thao tác bạn tự làm

Bạn tự đăng nhập hoặc xác minh, bấm gửi tin và InMail, gửi lời mời kết nối, trả tiền, đổi cài đặt tài khoản và quyết định có chia sẻ tài liệu hay không. Trợ lý giữ dữ liệu tuyển dụng riêng ngoài phần đưa lên GitHub.

Khi dùng trang tuyển dụng, trợ lý cố ý giãn thao tác để tránh gửi dồn, làm trong giờ bạn đặt và dừng khi trang yêu cầu xác minh. Mặc định là 08:00–20:00, tối đa 20 thao tác/giờ và 60 hồ sơ/ngày mỗi trang. DuckDuckGo có tối đa 30 truy vấn/giờ. Trang vẫn có thể hạn chế tài khoản. Bạn quyết định có dùng tự động hóa theo điều khoản của trang hay không.

## ❓ Hỏng thì làm gì

- **Trợ lý không nhận ra dự án.** Tìm đúng thư mục có AGENTS.md. Mở chat mới trong dự án Local đó rồi nhắn “Đọc hướng dẫn dự án và bắt đầu buổi dạy.”
- **Trợ lý không thấy JD hoặc CV.** Nhắn “Chỉ tôi chỗ chọn file này.” Bạn cũng có thể dán JD thẳng vào chat.
- **Thiếu công cụ đọc file.** Nhắn “Tôi cần cài gì cho file này? Chỉ tôi chỗ bấm.” Sau khi cài, mở lại ứng dụng và nhờ thử lại.
- **Chrome chưa kết nối hoặc trang yêu cầu xác minh.** Mở đúng tab, tự đăng nhập hoặc xác minh rồi nhắn “Tôi đã xác minh, mở việc tìm mới.” [Hướng dẫn kết nối Chrome](https://agent-browser.dev/cdp-mode).
- **Chưa thấy file kết quả.** Nhắn “Cho tôi xem nháp đang chờ duyệt.” Khi đã duyệt, hỏi đường dẫn output/.
- **Muốn xem cách trợ lý đang làm.** Nhắn “Cho tôi xem nhật ký và quy tắc bạn đang dùng.” [Quy trình chi tiết của dự án](HARNESS.md).

