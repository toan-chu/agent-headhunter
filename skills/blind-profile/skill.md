# blind-profile

Dùng khi user muốn chuẩn bị hồ sơ để client xem mà chưa lộ danh tính ứng viên.

1. Tạo bản nháp từ bản gốc và loại email, số điện thoại, URL liên hệ cùng thông tin nhận diện theo quy tắc user.
2. Đọc lại cả nội dung, tên file và siêu dữ liệu bản nháp để kiểm dấu định danh còn sót.
3. Cho user xem bản nháp trong chat trước khi user tự chuyển tiếp.

**Dừng và hỏi user khi** còn tên, kênh liên hệ, định danh gián tiếp hoặc thông tin bị cấm tiết lộ.

### Công cụ dành cho agent

Gửi `{"candidate":"mã CV","remove":["tên ứng viên","tên đơn vị cần ẩn"]}` hoặc thay `candidate` bằng `text`. Đọc lại bản xem trước để kiểm cả danh tính suy ra từ nơi làm, vị trí hoặc dự án và những chi tiết mà công cụ chưa nhận diện.

