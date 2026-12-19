import streamlit as st
import pandas as pd
import math
from cau_hinh import CLEAN_CSV, RAW_CSV, OUTPUT, MODELS as MODEL_FILES
from du_lieu import read_data
from du_doan import validate_input, load_saved_model

# 1. Cau hinh giao dien
st.set_page_config(
    page_title="Dự đoán giá nhà",
    page_icon="🏠",
    layout="wide"
)



# 2. Doc du lieu va mo hinh
@st.cache_data
def load_data(modified_time):
    return read_data()

@st.cache_resource
def load_model(filename, signature):
    name = next(name for name, stem in MODEL_FILES.items() if stem + ".joblib" == filename)
    return load_saved_model(name)

try:
    df = load_data(CLEAN_CSV.stat().st_mtime_ns)
except (FileNotFoundError, ValueError) as error:
    st.error(str(error))
    st.stop()

def model_signature():
    paths = [CLEAN_CSV, RAW_CSV, OUTPUT / "thong_tin_huan_luyen.json"]
    return tuple(p.stat().st_mtime_ns if p.exists() else 0 for p in paths)

models = {
    "Random Forest": "random_forest.joblib",
    "Linear Regression": "linear_regression.joblib",
    "Ridge Regression": "ridge_regression.joblib",
    "Decision Tree": "decision_tree.joblib"
}

# 3. Tieu de
st.title("🏠 HỆ THỐNG DỰ ĐOÁN GIÁ NHÀ")

st.markdown(
    "Ứng dụng các mô hình hồi quy trên bộ dữ liệu Ames Housing"
)

st.divider()

# 4. Menu
page = st.sidebar.radio(
    "CHỨC NĂNG",
    [
        "Dự đoán giá nhà",
        "So sánh mô hình",
        "Thông tin hệ thống"
    ]
)

# 5. Trang du doan
if page == "Dự đoán giá nhà":

    st.header("Nhập thông tin căn nhà")

    selected_model = st.selectbox(
        "Lựa chọn mô hình dự đoán",
        list(models.keys())
    )

    with st.form("prediction_form"):

        col1, col2, col3 = st.columns(3)

        with col1:
            st.subheader("Diện tích")

            lot_area = st.number_input(
                "Diện tích đất (ft²)",
                min_value=1,
                value=10000
            )

            frontage = st.number_input(
                "Chiều rộng mặt tiền (ft)",
                min_value=0.0,
                value=70.0
            )

            living_area = st.number_input(
                "Diện tích sử dụng (ft²)",
                min_value=1,
                value=1500
            )

            basement = st.number_input(
                "Diện tích tầng hầm (ft²)",
                min_value=0,
                value=800
            )

            garage_area = st.number_input(
                "Diện tích gara (ft²)",
                min_value=0,
                value=400
            )

            garage_cars = st.number_input(
                "Số chỗ đỗ xe",
                min_value=0,
                max_value=10,
                value=2
            )

            neighborhood = st.selectbox(
                "Khu vực",
                sorted(df["khu_vuc"].dropna().unique())
            )

        with col2:
            st.subheader("Đặc điểm căn nhà")

            bedrooms = st.number_input(
                "Số phòng ngủ",
                min_value=0,
                value=3
            )

            full_bath = st.number_input(
                "Số phòng tắm đầy đủ",
                min_value=0,
                value=2
            )

            half_bath = st.number_input(
                "Số phòng tắm một nửa",
                min_value=0,
                value=1
            )

            rooms = st.number_input(
                "Tổng số phòng",
                min_value=1,
                value=6
            )

            house_style = st.selectbox(
                "Kiểu nhà",
                sorted(df["kieu_nha"].dropna().unique())
            )

            building_type = st.selectbox(
                "Loại công trình",
                sorted(df["loai_cong_trinh"].dropna().unique())
            )

            central_air = st.selectbox(
                "Điều hòa trung tâm",
                sorted(df["dieu_hoa_trung_tam"].dropna().unique())
            )

        with col3:
            st.subheader("Chất lượng và thời gian")

            year_built = st.number_input(
                "Năm xây dựng",
                min_value=1800,
                max_value=2010,
                value=2000
            )

            year_remodel = st.number_input(
                "Năm cải tạo",
                min_value=1800,
                max_value=2010,
                value=2005
            )

            quality = st.slider(
                "Chất lượng tổng thể",
                1, 10, 7
            )

            condition = st.slider(
                "Tình trạng tổng thể",
                1, 10, 5
            )

            month_sold = st.selectbox(
                "Tháng bán",
                list(range(1, 13))
            )

            year_sold = st.selectbox(
                "Năm bán",
                sorted(df["nam_ban"].dropna().unique()),
                index=len(df["nam_ban"].dropna().unique()) - 1
            )

        submitted = st.form_submit_button(
            "DỰ ĐOÁN GIÁ NHÀ",
            type="primary",
            width="stretch"
        )

    if submitted:

        if not year_built <= year_remodel <= year_sold:
            st.error(
                "Năm xây dựng phải không lớn hơn năm cải tạo "
                "và năm cải tạo không lớn hơn năm bán."
            )

        elif bedrooms > rooms:
            st.error("Số phòng ngủ không được lớn hơn tổng số phòng.")

        else:
            input_data = pd.DataFrame([{
                "dien_tich_dat_ft2": lot_area,
                "chieu_rong_mat_tien_ft": frontage,
                "dien_tich_su_dung_ft2": living_area,
                "dien_tich_tang_ham_ft2": basement,
                "so_phong_ngu": bedrooms,
                "so_phong_tam_day_du": full_bath,
                "so_phong_tam_nua": half_bath,
                "tong_so_phong": rooms,
                "so_cho_do_xe": garage_cars,
                "dien_tich_gara_ft2": garage_area,
                "nam_xay_dung": year_built,
                "nam_cai_tao": year_remodel,
                "chat_luong_tong_the": quality,
                "tinh_trang_tong_the": condition,
                "khu_vuc": neighborhood,
                "kieu_nha": house_style,
                "loai_cong_trinh": building_type,
                "dieu_hoa_trung_tam": central_air,
                "thang_ban": month_sold,
                "nam_ban": year_sold
            }])

            try:
                input_data = validate_input(input_data.iloc[0].to_dict(), df)
                model = load_model(models[selected_model], model_signature())
                prediction = float(model.predict(input_data)[0])
                if not math.isfinite(prediction) or prediction < 0:
                    raise ValueError("Mô hình chưa trả về giá bán hợp lệ cho đầu vào này.")

                st.success("Dự đoán thành công!")

                st.metric(
                    "GIÁ NHÀ DỰ ĐOÁN",
                    f"{prediction:,.2f} USD"
                )

                st.write("Mô hình sử dụng:", selected_model)

                st.caption(
                    "Kết quả mang tính tham khảo dựa trên "
                    "bộ dữ liệu Ames Housing."
                )

            except Exception as e:
                st.error(f"Lỗi dự đoán: {e}")

# 6. Trang so sanh
elif page == "So sánh mô hình":

    st.header("Kết quả đánh giá các mô hình")

    if not (OUTPUT / "so_sanh_mo_hinh.csv").exists():
        st.warning("Chưa có kết quả. Chạy python ma_nguon/so_sanh_mo_hinh.py trước.")
        st.stop()
    results = pd.read_csv(OUTPUT / "so_sanh_mo_hinh.csv")

    st.dataframe(
        results.round(4),
        width="stretch",
        hide_index=True
    )

    best = results.loc[results["CV_RMSE"].idxmin()]

    st.success(
        f"Mô hình được lựa chọn: {best['Mo hinh']}"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("MAE", f"{best['MAE']:,.2f} USD")
    col2.metric("RMSE", f"{best['RMSE']:,.2f} USD")
    col3.metric("R²", f"{best['R2']:.4f}")

    st.subheader("Biểu đồ so sánh")

    tab1, tab2, tab3 = st.tabs(["MAE", "RMSE", "R²"])

    with tab1:
        st.image(str(OUTPUT / "so_sanh_MAE.png"))

    with tab2:
        st.image(str(OUTPUT / "so_sanh_RMSE.png"))

    with tab3:
        st.image(str(OUTPUT / "so_sanh_R2.png"))

    st.subheader("Giá thực tế và giá dự đoán")

    chart_model = st.selectbox(
        "Chọn biểu đồ mô hình",
        list(models.keys())
    )

    image_name = models[chart_model].replace(
        ".joblib", ".png"
    )

    st.image(str(OUTPUT / image_name))

# 7. Trang thong tin
else:

    st.header("Thông tin hệ thống")

    st.write("Đề tài: Dự đoán giá nhà bằng các mô hình hồi quy")
    st.write("Môn học: Trí tuệ nhân tạo")
    st.write("Bộ dữ liệu: Ames Housing")
    st.write("Ngôn ngữ lập trình: Python")
    st.write("Giao diện: Streamlit")

    col1, col2, col3 = st.columns(3)

    col1.metric("Tổng số mẫu", len(df))
    train_size = int(len(df) * 0.8)
    col2.metric("Tập huấn luyện", train_size)
    col3.metric("Tập kiểm tra", len(df) - train_size)
    st.caption("Dữ liệu đã điền ô trống bằng trung vị của tập huấn luyện.")

    st.subheader("Các mô hình sử dụng")

    for name in models:
        st.write("- " + name)

    st.subheader("Dữ liệu minh họa")

    st.dataframe(
        df.head(10),
        width="stretch"
    )

st.sidebar.divider()
st.sidebar.caption("Đồ án Trí tuệ nhân tạo")
