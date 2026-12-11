---
name: blind-profile
description: "Soạn hồ sơ ứng viên ẩn danh để người dùng xem trước khi giới thiệu cho bên tuyển. Dùng khi cần bỏ tên, thông tin liên hệ và chi tiết dễ suy ra danh tính."
---

# blind-profile

Dùng khi user muốn chuẩn bị hồ sơ để client xem mà chưa lộ danh tính ứng viên.

1. Tạo bản nháp từ bản gốc và loại email, số điện thoại, URL liên hệ cùng thông tin nhận diện theo quy tắc user.
2. Đọc lại cả nội dung, tên file và siêu dữ liệu bản nháp để kiểm dấu định danh còn sót.
3. Cho user xem bản nháp trong chat trước khi user tự chuyển tiếp.

**Dừng và hỏi user khi** còn tên, kênh liên hệ, định danh gián tiếp hoặc thông tin bị cấm tiết lộ.

## Đầu vào và đầu ra

- Đầu vào: Hồ sơ riêng, phạm vi chia sẻ và quy tắc ẩn danh user đã xác nhận.
- Đầu ra: Bản hồ sơ đã lọc định danh để user xem trước trong memory/.

## Công cụ dành cho agent

Chạy `python -B -m engine.run_skill blind-profile` từ gốc repo với dữ liệu JSON UTF-8 trên stdin.

Gửi `{"candidate":"mã CV","remove":["tên ứng viên","tên đơn vị cần ẩn"]}` hoặc thay `candidate` bằng `text`. Đọc lại bản xem trước để kiểm cả danh tính suy ra từ nơi làm, vị trí hoặc dự án và những chi tiết mà công cụ chưa nhận diện.
