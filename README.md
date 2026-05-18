# ĐỒ ÁN MÔN HỌC: CỜ CARO AI (MINIMAX & ALPHA-BETA PRUNING)

**Danh sách thành viên nhóm:**
1. Nguyễn Thành Nam - [Điền MSSV của bạn]
2. [Họ và tên thành viên 2] - [Điền MSSV 2]
3. [Họ và tên thành viên 3] - [Điền MSSV 3]

---

## 1. Môi trường và Yêu cầu hệ thống
- **Ngôn ngữ:** Python 3.6 trở lên.
- **Hệ điều hành:** Windows, macOS, hoặc Linux (yêu cầu có môi trường đồ họa để chạy giao diện).
- **Thư viện:** Dự án chỉ sử dụng các thư viện chuẩn của Python bao gồm: `tkinter`, `time`, `threading`, `copy`, `enum`, `sys`.
- **Lưu ý:** Không yêu cầu cài đặt thêm thư viện bên ngoài (Third-party packages) qua pip.

---

## 2. Hướng dẫn chạy chương trình

Dự án cung cấp 2 chế độ: **Giao diện đồ họa (GUI)** trực quan và **Giao diện dòng lệnh (CLI)** dùng để kiểm thử.

Đầu tiên, mở Terminal/Command Prompt và di chuyển vào thư mục chứa mã nguồn:
`cd source_code`

### 🎮 Chế độ 1: Chơi trên Giao diện đồ họa GUI (Khuyên dùng)
Đây là chế độ chính của dự án, cho phép tương tác trực tiếp với bàn cờ. 
Để khởi động, bạn chạy lệnh sau:

`python CaroGUI.py`

**Cách thao tác:**
1. Khi giao diện mở lên, Người chơi sẽ cầm cờ **X (Màu Đỏ)** và luôn được đi trước. Máy tính cầm cờ **O (Màu Xanh)**.
2. Sử dụng chuột click vào các ô trống trên bàn cờ để đánh dấu.
3. **Thanh điều khiển phía trên:**
   - **AI Mode:** Chuyển đổi linh hoạt giữa thuật toán `minimax` và `alphabeta`.
   - **Độ sâu:** Thay đổi độ sâu tìm kiếm của cây (2, 3, hoặc 4). Khuyến nghị để độ sâu 4 kết hợp Alpha-Beta để AI đạt hiệu suất tốt nhất.
   - **Chơi Lại:** Khởi tạo lại ván cờ mới bất kỳ lúc nào.

### 💻 Chế độ 2: Giao diện dòng lệnh (Terminal/CLI)
Chế độ này được sử dụng để in ra chi tiết quá trình tính toán của AI, phân tích số lượng trạng thái đã duyệt và so sánh trực tiếp hiệu suất của 2 thuật toán.
Để khởi động, chạy lệnh sau:

`python Caro.py`

**Cách thao tác:**
Khi chạy lệnh, một Menu sẽ hiện ra với các lựa chọn:
* **[1] hoặc [2]:** Chơi trực tiếp với Minimax/Alpha-Beta trên Terminal. Người chơi nhập tọa độ nước đi theo cú pháp `row col` (Ví dụ: `4 4`).
* **[3]:** So sánh hiệu năng (thời gian tính toán, số nút đã duyệt) giữa Minimax và Alpha-Beta trên một trạng thái bàn cờ cụ thể.
* **[4]:** Chạy bộ test case kiểm thử tự động để đánh giá hàm Heuristic và khả năng cắt tỉa.
* **[5]:** Thoát chương trình.

---

## 3. Cấu trúc thư mục mã nguồn
* `source_code/Caro.py`: Chứa logic trò chơi, luật kiểm tra thắng/thua, hàm đánh giá trạng thái (Evaluator) và phần lõi của 2 thuật toán Minimax, Alpha-Beta.
* `source_code/CaroGUI.py`: Chứa mã nguồn giao diện tương tác người dùng, xử lý đa luồng (threading) giúp GUI không bị đóng băng trong lúc AI đang tìm kiếm nước đi.
* `requirements.txt`: File khai báo môi trường.
* `README.md`: File hướng dẫn này.