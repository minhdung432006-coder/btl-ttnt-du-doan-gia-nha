"""Cấu hình chung, dùng đường dẫn tính từ thư mục mã nguồn."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE_DIR = ROOT / 'ma_nguon'
DATA_DIR = ROOT / 'du_lieu'
MODEL_DIR = ROOT / 'mo_hinh'
SAMPLE_JSON = DATA_DIR / 'mau_nha.json'
CLEAN_CSV = DATA_DIR / 'Du_lieu_gia_nha_Ames_da_xu_ly.csv'
RAW_CSV = DATA_DIR / 'Du_lieu_gia_nha_Ames_goc.csv'
OUTPUT = ROOT / 'ket_qua'
PREP_OUTPUT = OUTPUT / 'tien_xu_ly'
SURVEY_OUTPUT = OUTPUT / 'khao_sat'
TARGET = 'gia_ban_usd'
IDENTIFIER = 'ma_nha'
RANDOM_STATE = 42
TEST_SIZE = 0.2
N_SPLITS = 5
FEATURES = [
    'dien_tich_dat_ft2', 'chieu_rong_mat_tien_ft', 'dien_tich_su_dung_ft2',
    'dien_tich_tang_ham_ft2', 'so_phong_ngu', 'so_phong_tam_day_du',
    'so_phong_tam_nua', 'tong_so_phong', 'so_cho_do_xe', 'dien_tich_gara_ft2',
    'nam_xay_dung', 'nam_cai_tao', 'chat_luong_tong_the', 'tinh_trang_tong_the',
    'khu_vuc', 'kieu_nha', 'loai_cong_trinh', 'dieu_hoa_trung_tam',
    'thang_ban', 'nam_ban',
]
CATEGORICAL = ['khu_vuc', 'kieu_nha', 'loai_cong_trinh', 'dieu_hoa_trung_tam']
NUMERIC = [c for c in FEATURES if c not in CATEGORICAL]
COLUMNS = [IDENTIFIER, *FEATURES, TARGET]
MODELS = {
    'Linear Regression': 'linear_regression',
    'Ridge Regression': 'ridge_regression',
    'Decision Tree': 'decision_tree',
    'Random Forest': 'random_forest',
}


def model_directory(output=OUTPUT):
    """Bốn mô hình chính ở mo_hinh/; lần chạy riêng lưu trong thư mục riêng."""
    output = Path(output)
    return MODEL_DIR if output.resolve() == OUTPUT.resolve() else output / 'models'
