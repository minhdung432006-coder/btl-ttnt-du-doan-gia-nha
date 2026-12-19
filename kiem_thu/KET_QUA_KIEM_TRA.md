# Kết quả kiểm tra gói mã nguồn

Môi trường huấn luyện: Python 3.12.16, scikit-learn 1.8.0, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0. Giao diện được kiểm tra bằng Streamlit 1.68.0.

- Tệp dữ liệu mới có 2.930 dòng, 22 cột và không có ô trống. Các ô quan sát, mã nhà và giá bán giữ nguyên so với bản gốc.
- Train có 2.344 căn nhà, test có 586 căn nhà; không có chỉ số dòng dùng chung giữa hai tập.
- Chạy lại tìm tham số 5 fold cho Ridge, Decision Tree và Random Forest; Pipeline được fit lại trong từng fold.
- Huấn luyện và nạp lại thành công cả bốn Pipeline. Dự đoán trên dữ liệu gốc và bản đã điền cho cùng các mẫu test khớp nhau.
- Các giá trị MAE, RMSE, R² và CV_RMSE của cả bốn mô hình khớp số liệu đang dùng trong báo cáo nhóm 3.
- Các kiểm tra tự động xác nhận tệp dự đoán 586 căn nhà, các độ đo và điểm trung bình 5 fold khớp nhau.
- Đầu vào sai tháng, điểm chất lượng, thứ tự năm, số phòng ngủ, danh mục, số âm, số vô hạn, số thập phân cho trường đếm hoặc thiếu trường đều bị từ chối.
- Streamlit AppTest chạy thành công dự đoán với bốn mô hình, thông báo lỗi năm và số phòng, trang so sánh, lựa chọn bốn biểu đồ và trang thông tin. Bảng dữ liệu minh họa không còn ô trống.
- Máy chủ Streamlit khởi động thành công từ thư mục làm việc khác; trang chính và đường dẫn kiểm tra tình trạng trả HTTP 200.

| Mô hình | MAE (USD) | RMSE (USD) | R² | CV_RMSE (USD) |
|---|---:|---:|---:|---:|
| Linear Regression | 19.597,14 | 33.771,62 | 0,8577 | 31.129,51 |
| Ridge Regression | 19.634,33 | 33.799,18 | 0,8575 | 31.103,22 |
| Decision Tree | 22.819,18 | 36.713,32 | 0,8319 | 33.863,37 |
| Random Forest | 16.270,74 | 27.665,82 | 0,9045 | 27.054,30 |

Random Forest được chọn theo CV_RMSE thấp nhất trong tập train. Môi trường kiểm tra là Linux; các tệp `.bat` dùng để cài đặt và chạy trên Windows.


## Kiểm tra sau khi chia thư mục để đưa lên GitHub — 19/12/2026

- Đã chuyển mã nguồn vào `ma_nguon/`, dữ liệu vào `du_lieu/`, bốn Pipeline vào `mo_hinh/`, kiểm thử vào `kiem_thu/`, Word/PowerPoint vào `tai_lieu/`; kết quả khảo sát và tiền xử lý nằm trong `ket_qua/`.
- Dữ liệu, bốn Pipeline đã huấn luyện, giá trị các độ đo và nội dung Word/PowerPoint/Excel được giữ nguyên. Các trường `model_file` trong thông tin huấn luyện được cập nhật về đường dẫn mới, không tạo lại kết quả huấn luyện đã lưu.
- Chạy lại đủ 5 bài kiểm tra trong `kiem_thu/kiem_tra.py`: PASS. Các mô hình nạp từ `mo_hinh/` cho dự đoán và độ đo khớp bảng kết quả đã lưu.
- Chạy lại Streamlit AppTest 1.68.0: PASS với bốn mô hình, hai ràng buộc đầu vào, bảng so sánh, bốn biểu đồ lựa chọn và trang thông tin. Môi trường kiểm tra dùng NumPy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0.
- Chạy CLI dự đoán từ một thư mục làm việc khác: PASS.
- Trong bản sao tạm của dự án, đã chạy tiền xử lý, khảo sát và huấn luyện Linear Regression; xác nhận đường dẫn mô hình chính và đường dẫn lần chạy riêng đều hoạt động. Tệp dữ liệu sạch giữ nguyên mã SHA-256; mô hình Random Forest không bị ghi đè bởi thử nghiệm riêng.
- Các liên kết tương đối trong README và đường dẫn mô hình ghi trong JSON đều tồn tại.
- Các kiểm tra thực thi chạy trên Linux. Ba tệp `.bat` đã được cập nhật đường dẫn cho Windows; việc chạy `.bat` trực tiếp cần môi trường Windows.
