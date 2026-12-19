# Dự đoán giá nhà bằng các mô hình hồi quy — Nhóm 3

Bài tập lớn học phần Trí tuệ nhân tạo, Đại học Công nghiệp Hà Nội — Trường Công nghệ thông tin và Truyền thông. Lớp **20261IT6094002 – K19**. Giảng viên hướng dẫn: **Dương Thị Hiền Thanh**.

Ứng dụng học từ 2.930 giao dịch Ames Housing, so sánh Linear Regression, Ridge Regression, Decision Tree và Random Forest, sau đó dùng Pipeline đã lưu để dự đoán giá bán theo USD trên Streamlit.

## Các thư mục

| Thư mục | Nội dung |
|---|---|
| [`ma_nguon/`](ma_nguon/) | Giao diện, xử lý dữ liệu, huấn luyện bốn mô hình và dự đoán |
| [`du_lieu/`](du_lieu/) | Dữ liệu gốc, dữ liệu sạch CSV/Excel, mô tả cột, nhật ký điền ô trống và đầu vào mẫu |
| [`mo_hinh/`](mo_hinh/) | Bốn Pipeline `.joblib` đã huấn luyện |
| [`ket_qua/`](ket_qua/) | Bảng so sánh, dự đoán test, điểm từng fold, thông tin huấn luyện và biểu đồ; có hai thư mục con `khao_sat/`, `tien_xu_ly/` |
| [`kiem_thu/`](kiem_thu/) | Mã kiểm thử tự động, bảng kiểm thử Excel và kết quả kiểm tra |
| [`tai_lieu/`](tai_lieu/) | Báo cáo Word và bài thuyết trình PowerPoint 13 slide |

Ở thư mục gốc có `requirements.txt`, ba tệp `.bat`, `.gitignore` và `MANIFEST_SHA256.json`. Dữ liệu, bốn mô hình, các bảng kết quả và nội dung Word/PowerPoint/Excel được giữ nguyên; đường dẫn trong chương trình được cập nhật theo cấu trúc thư mục này.

## Tài liệu nộp bài

- [Báo cáo Word](tai_lieu/Bao_cao_Nhom_3_Du_doan_gia_nha.docx)
- [PowerPoint 13 slide](tai_lieu/Thuyet_trinh_Nhom_3_Du_doan_gia_nha_13_slide.pptx)
- [Bảng kiểm thử Excel](kiem_thu/Bang_kiem_thu_Nhom_3_Du_doan_gia_nha.xlsx)
- [Dữ liệu CSV đã xử lý](du_lieu/Du_lieu_gia_nha_Ames_da_xu_ly.csv)
- [Dữ liệu Excel và mô tả](du_lieu/Du_lieu_gia_nha_Ames_da_xu_ly.xlsx)
- [Kết quả kiểm tra](kiem_thu/KET_QUA_KIEM_TRA.md)

## Cài đặt và chạy trên Windows

Sử dụng **Python 3.12**. Giải nén hoặc tải toàn bộ repository về máy trước khi chạy.

1. Nhấp đúp **`cai_dat.bat`** ở thư mục gốc để tạo môi trường và cài thư viện. Lần cài đầu cần Internet.
2. Nhấp đúp **`chay_ung_dung.bat`** để mở ứng dụng.
3. Mở địa chỉ do Streamlit hiển thị, thường là `http://localhost:8501`.

Tệp cài đặt tự tìm Python 3.12 qua lệnh `py`, lệnh `python` hoặc thư mục cài đặt thường dùng. Nếu chưa có Python 3.12, xem thông báo hướng dẫn của `cai_dat.bat`. Tiện ích Python trong VS Code hỗ trợ soạn mã; máy vẫn cần cài Python.

Gói đã kèm đủ bốn mô hình. Sau khi cài thư viện, có thể chạy demo ngay.

Các lệnh tương đương trong terminal, chạy từ thư mục gốc:

```bat
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run ma_nguon\app.py
```

Trên Linux/macOS:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run ma_nguon/app.py
```

## Huấn luyện lại, dự đoán và kiểm thử

Sau khi kích hoạt môi trường đã cài thư viện, chạy các lệnh từ thư mục gốc:

```bash
python ma_nguon/tien_xu_ly.py
python ma_nguon/01_khao_sat_du_lieu.py
python ma_nguon/so_sanh_mo_hinh.py --jobs 2
python kiem_thu/kiem_tra.py
python kiem_thu/kiem_tra_giao_dien.py
python ma_nguon/du_doan.py --input du_lieu/mau_nha.json --model "Random Forest"
```

Trên Windows có thể nhấp đúp `huan_luyen.bat` để chạy tiền xử lý, khảo sát, huấn luyện và kiểm thử dữ liệu/mô hình. Kiểm thử giao diện chạy riêng bằng lệnh `python kiem_thu/kiem_tra_giao_dien.py` trong môi trường đã kích hoạt.

Đường dẫn dữ liệu và kết quả được xác định từ vị trí dự án trong `ma_nguon/cau_hinh.py`. Các tệp chạy riêng `linear_regression.py`, `ridge_regression.py`, `tree_models.py` lưu thử nghiệm trong `ket_qua/thu_rieng/`, không ghi đè bốn mô hình của giao diện. Khi đổi dữ liệu hoặc phiên bản scikit-learn, cần huấn luyện lại trước khi dự đoán.

## Dữ liệu và quy trình kỹ thuật

Bộ dữ liệu có **2.930 dòng, 22 cột**, gồm 20 đặc trưng, một mã nhà và giá bán USD. Đầu vào gồm 16 cột số và 4 cột phân loại. Mã nhà được giữ dạng chuỗi để bảo toàn số 0 đầu.

Chỉ 493 ô vốn trống được điền bằng trung vị của 2.344 mẫu train theo phép chia 80:20, `random_state=42`: chiều rộng mặt tiền 68 ft, diện tích tầng hầm 988 ft², số chỗ đỗ xe 2 và diện tích gara 476 ft². Giá trị điền là ước lượng; giá bán và các ô đã có dữ liệu được giữ nguyên. `du_lieu/Nhat_ky_dien_o_trong.csv` ghi chi tiết từng ô.

Khảo sát và giao diện dùng bản sạch. Khi huấn luyện, `training_data()` đối chiếu bản gốc và bản sạch, rồi đưa bản gốc vào Pipeline để bộ điền ô trống, chuẩn hóa và mã hóa học lại trong từng fold. Cả bốn mô hình dùng cùng 2.344 mẫu train, 586 mẫu test và kiểm định chéo 5 phần không xáo trộn. Dữ liệu sau mã hóa có 59 cột đặc trưng.

Ridge và Decision Tree dùng GridSearchCV; Random Forest dùng RandomizedSearchCV với 20 cấu hình. Chọn mô hình theo **CV_RMSE thấp nhất trong train**; MAE, RMSE và R² trên test dùng để đánh giá sau lựa chọn. `ket_qua/thong_tin_huan_luyen.json` lưu phiên bản thư viện, mã SHA-256 của dữ liệu, chỉ số chia tập và cấu hình được chọn. Trường `model_file` trỏ đến `../mo_hinh/` tính từ thư mục chứa tệp thông tin huấn luyện.

Tệp Excel có dữ liệu ở sheet `Du_lieu`, tiêu đề hàng 7 và cột B:W:

```python
df = pd.read_excel('du_lieu/Du_lieu_gia_nha_Ames_da_xu_ly.xlsx',
                   sheet_name='Du_lieu', header=6, usecols='B:W',
                   dtype={'ma_nha': str})
```

## Kết quả thực nghiệm đã lưu

| Mô hình | MAE (USD) | RMSE (USD) | R² | CV_RMSE (USD) |
|---|---:|---:|---:|---:|
| Linear Regression | 19.597,14 | 33.771,62 | 0,8577 | 31.129,51 |
| Ridge Regression | 19.634,33 | 33.799,18 | 0,8575 | 31.103,22 |
| Decision Tree | 22.819,18 | 36.713,32 | 0,8319 | 33.863,37 |
| Random Forest | **16.270,74** | **27.665,82** | **0,9045** | **27.054,30** |

![So sánh RMSE trên tập test](ket_qua/so_sanh_RMSE.png)

Ứng dụng minh họa giao dịch Ames, Iowa, giai đoạn 2006–2010. Kết quả theo USD và đơn vị gốc; cần dữ liệu và kiểm định bổ sung để áp dụng cho thị trường Việt Nam. Giao diện kiểm tra đủ 20 trường đầu vào, số hữu hạn, trường đếm, danh mục, tháng, chất lượng và quan hệ giữa các năm.

## Thành viên và phân công

| Mã sinh viên | Họ và tên | Phần việc chính |
|---|---|---|
| 2024609803 | Nguyễn Minh Dũng | Khảo sát dữ liệu, thống kê và biểu đồ |
| 2024608169 | Trần Nhật Sang | Tiền xử lý, chia tập và lưu bộ biến đổi |
| 2024608323 | Vũ Thái Dương | Linear Regression và Ridge Regression |
| 2024603252 | Phạm Gia Hưng | Decision Tree và Random Forest |
| 2025600499 | Mai Đức Công | Huấn luyện chung, so sánh và giao diện Streamlit |

Cả nhóm phối hợp xây dựng phần dùng chung, kiểm thử và tổng hợp báo cáo.

## Đưa lên GitHub

Giải nén và mở thư mục `Du_doan_gia_nha_Nhom_3`. Đưa **toàn bộ nội dung bên trong** lên repository để README, ba tệp `.bat`, `requirements.txt` và sáu thư mục nằm ngay ở cấp ngoài cùng. Các thư mục tự hiển thị trên GitHub theo đường dẫn của từng tệp.

`.gitignore` loại môi trường `.venv/`, bộ nhớ đệm, tệp tạm và thông tin cấu hình riêng. Bốn Pipeline `.joblib` cần được đưa lên cùng mã nguồn để chạy demo. `MANIFEST_SHA256.json` ghi mã SHA-256 của các tệp trong gói, trừ chính tệp manifest.

## Nguồn dữ liệu

Dean De Cock, “Ames, Iowa: Alternative to the Boston Housing Data as an End of Semester Regression Project”, Journal of Statistics Education (2011).

- [Dữ liệu Ames Housing](https://jse.amstat.org/v19n3/decock/AmesHousing.txt)
- [Mô tả thuộc tính](https://jse.amstat.org/v19n3/decock/DataDocumentation.txt)
- [Bài báo gốc](https://jse.amstat.org/v19n3/decock.pdf)
