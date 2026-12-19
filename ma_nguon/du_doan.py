"""Kiểm tra 20 trường đầu vào, nạp Pipeline và dự đoán bằng dòng lệnh."""
import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn

from cau_hinh import (CATEGORICAL, CLEAN_CSV, FEATURES, MODELS, NUMERIC, OUTPUT,
                      RAW_CSV, SAMPLE_JSON, model_directory)
from du_lieu import read_data, sha256

COUNT_COLUMNS = ['so_phong_ngu', 'so_phong_tam_day_du', 'so_phong_tam_nua',
                 'tong_so_phong', 'so_cho_do_xe']
INTEGER_COLUMNS = [*COUNT_COLUMNS, 'nam_xay_dung', 'nam_cai_tao',
                   'chat_luong_tong_the', 'tinh_trang_tong_the', 'thang_ban', 'nam_ban']


def validate_input(values, data=None):
    if not isinstance(values, dict):
        raise ValueError('Thông tin căn nhà phải là một đối tượng gồm 20 trường.')
    missing = [col for col in FEATURES if col not in values]
    extra = [col for col in values if col not in FEATURES]
    if missing or extra:
        raise ValueError(f'Sai cấu trúc đầu vào. Thiếu: {missing}; thừa: {extra}.')
    data = read_data() if data is None else data
    row = {}
    for col in NUMERIC:
        if isinstance(values[col], (bool, np.bool_)):
            raise ValueError(f'{col} phải là số.')
        try:
            number = float(values[col])
        except (TypeError, ValueError):
            raise ValueError(f'{col} phải là số hợp lệ.') from None
        if not np.isfinite(number):
            raise ValueError(f'{col} phải là số hữu hạn.')
        if number < 0:
            raise ValueError(f'{col} không được âm.')
        if col in INTEGER_COLUMNS:
            if not number.is_integer():
                raise ValueError(f'{col} phải là số nguyên.')
            number = int(number)
        row[col] = number
    for col in CATEGORICAL:
        value = values[col]
        if not isinstance(value, str) or value not in set(data[col].dropna()):
            raise ValueError(f'{col} phải được chọn trong danh mục dữ liệu Ames.')
        row[col] = value
    if row['dien_tich_dat_ft2'] <= 0 or row['dien_tich_su_dung_ft2'] <= 0:
        raise ValueError('Diện tích đất và diện tích sử dụng phải lớn hơn 0.')
    if row['tong_so_phong'] < 1:
        raise ValueError('Tổng số phòng phải từ 1 trở lên.')
    if row['so_phong_ngu'] > row['tong_so_phong']:
        raise ValueError('Số phòng ngủ không được lớn hơn tổng số phòng.')
    for col in ['chat_luong_tong_the', 'tinh_trang_tong_the']:
        if not 1 <= row[col] <= 10:
            raise ValueError('Chất lượng và tình trạng tổng thể phải trong khoảng 1–10.')
    if not 1 <= row['thang_ban'] <= 12:
        raise ValueError('Tháng bán phải trong khoảng 1–12.')
    if row['nam_ban'] not in set(data['nam_ban']):
        raise ValueError('Năm bán phải thuộc giai đoạn dữ liệu Ames 2006–2010.')
    if not 1800 <= row['nam_xay_dung'] <= row['nam_cai_tao'] <= row['nam_ban']:
        raise ValueError('Năm xây dựng phải không lớn hơn năm cải tạo và năm cải tạo không lớn hơn năm bán.')
    return pd.DataFrame([row], columns=FEATURES)


def load_saved_model(name, output=OUTPUT):
    if name not in MODELS:
        raise ValueError('Mô hình không hợp lệ.')
    metadata_path = output / 'thong_tin_huan_luyen.json'
    model_path = model_directory(output) / f'{MODELS[name]}.joblib'
    if not metadata_path.is_file() or not model_path.is_file():
        raise FileNotFoundError('Chưa có mô hình. Chạy python ma_nguon/so_sanh_mo_hinh.py trước.')
    metadata = json.loads(metadata_path.read_text(encoding='utf-8'))
    if name not in metadata['models']:
        raise FileNotFoundError('Mô hình này không thuộc lần huấn luyện đã ghi nhận.')
    if metadata['versions']['scikit-learn'] != sklearn.__version__:
        raise RuntimeError('Phiên bản scikit-learn khác môi trường tạo mô hình. Cài đúng requirements.txt hoặc huấn luyện lại.')
    if metadata['clean_sha256'] != sha256(CLEAN_CSV) or metadata['raw_sha256'] != sha256(RAW_CSV):
        raise RuntimeError('Dữ liệu đã thay đổi sau lần huấn luyện. Cần huấn luyện lại mô hình.')
    return joblib.load(model_path)


def predict_house(values, model_name='Random Forest'):
    input_data = validate_input(values)
    prediction = float(load_saved_model(model_name).predict(input_data)[0])
    if not np.isfinite(prediction) or prediction < 0:
        raise ValueError('Mô hình chưa trả về giá bán hợp lệ cho đầu vào này.')
    return prediction


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, default=SAMPLE_JSON)
    parser.add_argument('--model', choices=list(MODELS), default='Random Forest')
    args = parser.parse_args()
    values = json.loads(args.input.read_text(encoding='utf-8-sig'))
    result = predict_house(values, args.model)
    print(f'{args.model}: {result:,.2f} USD')


if __name__ == '__main__':
    main()
