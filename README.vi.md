# 💬 agent-headhunter v0.1.0

[![Giấy phép MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB)](https://www.python.org/downloads/)
![Windows x64 và macOS](https://img.shields.io/badge/platform-Windows%20x64%20%7C%20macOS-555555)

> **Trợ lý headhunt làm việc qua chat và học cách tuyển của bạn.**
> Gửi JD hoặc CV, xác nhận điều trợ lý hiểu và dạy những quy tắc bạn muốn dùng cho các ca sau.

[Read in English](README.md) · [Bắt đầu nhắn việc](#bắt-đầu-nhắn-việc) · [Dạy trợ lý](#dạy-trợ-lý)

## 🎯 Ai làm gì

| Vai trò | Việc | Cần biết code? |
| --- | --- | --- |
| Headhunter | Nói rõ việc cần làm, xác nhận quy tắc, tự đăng nhập và tự bấm gửi tin. | Không |
| Trợ lý AI | Làm rõ vị trí, đối chiếu CV với tiêu chí đã chốt và lưu cách làm bạn xác nhận. | Không |

## 🔄 Luồng chạy

```text
Mở thư mục agent-headhunter
  -> gõ "chào" hoặc gửi JD
  -> xác nhận công ty làm gì và vị trí cần làm gì
  -> xem bằng chứng trong từng CV
  -> dạy trợ lý điều cần nhớ cho ca sau
```

## 🚀 Cài đặt

1. Tải hoặc clone thư mục `agent-headhunter` về máy. Nếu tải file ZIP, hãy giải nén.
2. Mở **ChatGPT**, đăng nhập và chọn **Codex**. Thêm thư mục dự án có file `AGENTS.md`, rồi chọn **Local / This computer** nếu được hỏi. Với Claude hoặc trợ lý khác chạy trên máy, mở cùng thư mục và nhờ đọc `AGENTS.md`. [Tải ChatGPT](https://chatgpt.com/download/) · [Mở thư mục cục bộ trong Codex](https://learn.chatgpt.com/docs/projects#use-local-projects-for-folders-and-codebases).
3. Gõ **chào** hoặc gửi ngay JD nếu bạn đã có việc. Trợ lý sẽ kiểm tra công cụ cần dùng và chỉ từng bước cài đặt. [Python](https://www.python.org/downloads/) · [Google Chrome](https://www.google.com/chrome/) · [Node.js](https://nodejs.org/en/download) · [agent-browser](https://agent-browser.dev/installation).

## 📋 Dùng thế nào

### Bắt đầu nhắn việc

Nhắn bằng lời thường. Bạn có thể dán bản mô tả công việc (JD) vào chat hoặc để JD và CV trong `memory/inbox/` rồi nói trợ lý cần đọc file nào.

- **Làm rõ vị trí.** “Đọc JD này. Tìm hiểu công ty kinh doanh gì và vị trí thực sự chịu trách nhiệm việc gì. Cho tôi xem các tiêu chí tuyển và hỏi chỗ nào còn thiếu.”
- **Chốt tiêu chí.** Khi bối cảnh và tiêu chí đã đúng, nhắn “Tôi xác nhận bảng tiêu chí này.”
- **Xem CV.** “So các CV với tiêu chí đã chốt. Với mỗi người, chỉ ra phần họ trực tiếp làm và điều tôi cần hỏi thêm.”
- **Tìm nguồn hoặc soạn tin.** “Lập bản đồ nhà cung cấp, khách hàng và đối thủ của Client. Kiểm tra các công ty không được tiếp cận trước khi đề xuất hướng tìm.” Bạn cũng có thể nhờ soạn nháp rồi tự bấm gửi.

Khi dùng trang tuyển dụng, nói tên trang và mở đúng tab Chrome. Bạn tự đăng nhập, chọn màn hình cần đọc và bấm gửi tin hoặc kết nối. [Quy trình headhunt chuẩn](HARNESS.md).

### Dạy trợ lý

1. **Kể cách bạn làm.** Nói về phí, bảo hành, những công ty không được tiếp cận, cách sàng lọc hoặc điều được phép tiết lộ. Bạn có thể nhắn “Đọc lại quy tắc này và hỏi tôi xác nhận trước khi lưu.”
2. **Sửa hoặc xác nhận.** Nếu trợ lý hiểu lệch, sửa lại rồi nghe nó đọc lại. Khi đúng, nhắn **đúng**. Sau mỗi ca, bạn có thể dạy thêm một bài học và nói khi nào nên áp dụng.
3. **Xem lại điều đã lưu.** Hỏi “Bạn đang dùng quy tắc nào cho ca này?” hoặc “Đọc lại quy tắc này và sửa theo lời tôi.” Khi trợ lý hỏi đã học đủ một việc chưa, chọn **Graduate** hoặc **Dạy thêm**.

Trợ lý lưu điều bạn đã xác nhận trong `memory/` của thư mục dự án bạn mở. Git bỏ qua các hồ sơ tuyển dụng riêng. [Trí nhớ riêng](memory/README.md).

## ❓ Hỏng thì làm gì

- **Trợ lý tìm sai file.** Kiểm tra đã mở đúng thư mục chứa `AGENTS.md`. Nói rõ tên file hoặc đặt file vào `memory/inbox/`.
- **Thiếu công cụ.** Nhắn “Tôi cần cài gì và tải ở đâu?” Khi cài xong, mở lại trợ lý trong cùng thư mục và nhờ kiểm tra lại.
- **Chrome chưa kết nối.** Mở đúng tab, đăng nhập và bấm cho phép nếu Chrome hỏi. [Hướng dẫn kết nối Chrome](https://agent-browser.dev/cdp-mode#auto-connect).

