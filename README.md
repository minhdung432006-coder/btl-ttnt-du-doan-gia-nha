# 🏠 Dự Đoán Giá Nhà Bằng Các Mô Hình Hồi Quy

> Dự án môn học **Trí Tuệ Nhân Tạo (TTNT)** – Đại học Công nghiệp Hà Nội (HAUI) – Nhóm 3

![Python](https://img.shields.io/badge/Python-3.12-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.68.0-red.svg)
![Scikit-learn](https://img.shields.io/badge/Scikit--learn-1.8.0-orange.svg)

**Lớp:** 20261IT6094002 – K19  
**Giảng viên hướng dẫn:** Dương Thị Hiền Thanh

## 📖 Giới Thiệu

Dự án xây dựng ứng dụng dự đoán giá nhà bằng **Python**, **Scikit-learn** và **Streamlit**, sử dụng bộ dữ liệu Ames Housing gồm 2.930 giao dịch nhà ở. Hệ thống huấn luyện và so sánh bốn mô hình hồi quy để dự đoán giá bán nhà theo USD.

### ✨ Tính Năng

- 📊 Khảo sát, thống kê và trực quan hóa dữ liệu.
- 🧹 Tiền xử lý dữ liệu, xử lý giá trị thiếu, chuẩn hóa và mã hóa đặc trưng.
- 🤖 Huấn luyện 4 mô hình: Linear Regression, Ridge Regression, Decision Tree và Random Forest.
- 🎯 Tìm kiếm tham số và kiểm định chéo 5-fold.
- 📈 Đánh giá, so sánh mô hình bằng MAE, RMSE và R².
- 🏠 Nhập thông tin nhà và dự đoán giá bán trên giao diện Streamlit.
- ✅ Kiểm tra dữ liệu đầu vào và kiểm thử tự động.

---

## 🛠️ Cài Đặt

### Yêu Cầu Hệ Thống

- Windows
- Python 3.12
- Kết nối Internet khi cài đặt thư viện lần đầu.

### Hướng Dẫn Cài Đặt

1. Tải mã nguồn bằng **Code → Download ZIP** trên GitHub.
2. Giải nén và mở thư mục dự án.
3. Nhấp đúp vào file `cai_dat.bat` và chờ cài đặt hoàn tất.

---

## 🚀 Cách Sử Dụng

### Khởi động ứng dụng

1. Nhấp đúp vào file **`chay_ung_dung.bat`** trong thư mục gốc.
2. Chờ ứng dụng khởi động và mở trình duyệt. Nếu trình duyệt không tự mở, truy cập [http://localhost:8501](http://localhost:8501).
3. Giữ cửa sổ dòng lệnh mở trong khi sử dụng ứng dụng.

Dự án đã có sẵn bốn mô hình được huấn luyện, không cần huấn luyện lại để chạy demo.

### Dự đoán giá nhà

1. Chọn mô hình hồi quy.
2. Nhập thông tin căn nhà.
3. Thực hiện dự đoán và xem giá bán ước tính theo USD.

### Huấn luyện lại (tùy chọn)

Nhấp đúp vào file `huan_luyen.bat` nếu muốn huấn luyện lại các mô hình.

---

## 📁 Cấu Trúc Dự Án

```text
btl-ttnt-du-doan-gia-nha/
├── du_lieu/                    # Dữ liệu gốc, dữ liệu sạch và mẫu đầu vào
├── ma_nguon/
│   ├── 01_khao_sat_du_lieu.py   # Khảo sát dữ liệu
│   ├── tien_xu_ly.py            # Tiền xử lý dữ liệu
│   ├── du_lieu.py               # Đọc và chuẩn bị dữ liệu
│   ├── cau_hinh.py              # Cấu hình chung
│   ├── linear_regression.py     # Hồi quy tuyến tính
│   ├── ridge_regression.py      # Hồi quy Ridge
│   ├── tree_models.py           # Decision Tree và Random Forest
│   ├── so_sanh_mo_hinh.py       # Huấn luyện và so sánh mô hình
│   ├── du_doan.py               # Dự đoán giá nhà
│   └── app.py                   # Giao diện Streamlit
├── mo_hinh/                    # 4 Pipeline đã huấn luyện (.joblib)
├── ket_qua/                    # Bảng kết quả và biểu đồ
├── kiem_thu/                   # Mã kiểm thử và bảng test case
├── requirements.txt            # Thư viện cần thiết
├── cai_dat.bat                 # Cài đặt tự động trên Windows
├── huan_luyen.bat              # Huấn luyện tự động
├── chay_ung_dung.bat           # Khởi động tự động
├── MANIFEST_SHA256.json        # Thông tin kiểm tra toàn vẹn tệp
├── .gitignore
└── README.md                   # Hướng dẫn sử dụng
```

---

## 🧠 Thuật Toán AI

| Thuật toán | Mô tả |
|------------|-------|
| Linear Regression | Mô hình hóa quan hệ tuyến tính giữa đặc trưng và giá nhà |
| Ridge Regression | Hồi quy tuyến tính kết hợp điều chuẩn L2 |
| Decision Tree | Phân chia dữ liệu theo các điều kiện để dự đoán giá |
| Random Forest | Kết hợp nhiều cây quyết định để dự đoán |

### Quy Trình Xử Lý

- Bộ dữ liệu: 2.930 mẫu, 22 cột, gồm 20 đặc trưng đầu vào.
- Chia dữ liệu: 80% huấn luyện (2.344 mẫu), 20% kiểm tra (586 mẫu).
- Sử dụng Pipeline để tiền xử lý và huấn luyện, kiểm định chéo 5-fold trên tập train.
- Lựa chọn mô hình theo CV_RMSE thấp nhất; đánh giá trên tập test bằng MAE, RMSE và R².

---

## 📊 Kết Quả Thực Nghiệm

| Mô hình | MAE (USD) | RMSE (USD) | R² |
|---------|----------:|-----------:|---:|
| Linear Regression | 19.597,14 | 33.771,62 | 0,8577 |
| Ridge Regression | 19.634,33 | 33.799,18 | 0,8575 |
| Decision Tree | 22.819,18 | 36.713,32 | 0,8319 |
| **Random Forest** | **16.270,74** | **27.665,82** | **0,9045** |

**Random Forest** là mô hình có CV_RMSE thấp nhất và kết quả đánh giá tốt nhất trên tập test trong thực nghiệm đã lưu.

![So sánh RMSE](ket_qua/so_sanh_RMSE.png)

Kết quả dự đoán mang tính minh họa cho dữ liệu Ames, Iowa (2006–2010), không phải định giá trực tiếp thị trường Việt Nam.

---

## 💻 Mã Nguồn Kế Thừa Và Phát Triển

### Thư viện và dữ liệu sử dụng lại

- **Scikit-learn:** Các thuật toán hồi quy, Pipeline và công cụ đánh giá mô hình.
- **Pandas, NumPy:** Xử lý dữ liệu và tính toán.
- **Matplotlib:** Trực quan hóa dữ liệu và kết quả.
- **Streamlit:** Xây dựng giao diện ứng dụng.
- **Joblib:** Lưu và tải mô hình.
- **Openpyxl:** Hỗ trợ dữ liệu Excel.
- **Ames Housing:** Bộ dữ liệu công bố bởi Dean De Cock.

### Phần phát triển của đề tài

Khảo sát và tiền xử lý dữ liệu, xây dựng quy trình huấn luyện, tìm tham số, so sánh bốn mô hình, tích hợp chức năng dự đoán, giao diện Streamlit và kiểm thử.

---

## 👥 Thành Viên Nhóm 3

| Mã sinh viên | Họ và tên | Nhiệm vụ |
|--------------|-----------|----------|
| 2024609803 | Nguyễn Minh Dũng | Khảo sát dữ liệu, thống kê và biểu đồ |
| 2024608169 | Trần Nhật Sang | Tiền xử lý và chia tập dữ liệu |
| 2024608323 | Vũ Thái Dương | Linear Regression và Ridge Regression |
| 2024603252 | Phạm Gia Hưng | Decision Tree và Random Forest |
| 2025600499 | Mai Đức Công | Huấn luyện chung, so sánh và giao diện Streamlit |

---

## 📄 Tài Liệu Và Kiểm Thử

- [Bảng kiểm thử Excel](kiem_thu/Bang_kiem_thu_Nhom_3_Du_doan_gia_nha.xlsx)
- [Kết quả kiểm thử](kiem_thu/KET_QUA_KIEM_TRA.md)
- [Dữ liệu đã xử lý](du_lieu/Du_lieu_gia_nha_Ames_da_xu_ly.csv)
- [Kết quả so sánh mô hình](ket_qua/so_sanh_mo_hinh.csv)

---

## 🔗 Tham Khảo

- [Ames Housing Dataset](https://jse.amstat.org/v19n3/decock/AmesHousing.txt)
- [Bài báo gốc – Dean De Cock (2011)](https://jse.amstat.org/v19n3/decock.pdf)
- [Scikit-learn Documentation](https://scikit-learn.org/stable/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [Pandas Documentation](https://pandas.pydata.org/docs/)

---

<p align="center">
  Made with ❤️ by HAUI Students | Nhóm 3 - Môn TTNT
</p>
