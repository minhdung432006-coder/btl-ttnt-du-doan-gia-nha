"""Đọc dữ liệu sạch; đối chiếu bản gốc để kiểm định chéo không rò rỉ."""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from cau_hinh import (CATEGORICAL, CLEAN_CSV, COLUMNS, FEATURES, IDENTIFIER,
                      NUMERIC, RANDOM_STATE, RAW_CSV, TARGET, TEST_SIZE)


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_data(path=CLEAN_CSV, allow_missing=False):
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f'Không tìm thấy dữ liệu: {path.name}')
    df = pd.read_csv(path, encoding='utf-8-sig', dtype={IDENTIFIER: 'string'})
    if df.columns.tolist() != COLUMNS:
        raise ValueError('Dữ liệu phải có đúng tên và thứ tự 22 cột trong cau_hinh.py.')
    if df.empty or df[IDENTIFIER].isna().any() or df[IDENTIFIER].duplicated().any():
        raise ValueError('Dữ liệu rỗng, thiếu mã nhà hoặc có mã nhà trùng.')
    for col in [*NUMERIC, TARGET]:
        df[col] = pd.to_numeric(df[col], errors='raise')
        if np.isinf(df[col].to_numpy(dtype=float)).any():
            raise ValueError(f'Cột {col} có giá trị vô hạn.')
    if df[TARGET].isna().any() or (df[TARGET] <= 0).any():
        raise ValueError('Giá bán phải là số dương và có đủ ở mọi bản ghi.')
    if not allow_missing and df.isna().any().any():
        raise ValueError('Tệp đã xử lý vẫn có ô trống. Chạy lại tien_xu_ly.py.')
    return df


def split_indices(df):
    return train_test_split(df.index, test_size=TEST_SIZE, random_state=RANDOM_STATE)


def training_data():
    """Kiểm tra dữ liệu mới, lấy ô quan sát gốc vào Pipeline cho từng fold.

    Dữ liệu sạch đã dùng trung vị của toàn bộ train. Đánh giá CV phải học
    lại trung vị trong từng fold, vì vậy dùng đúng bản gốc đã đối chiếu.
    """
    clean = read_data()
    raw = read_data(RAW_CSV, allow_missing=True)
    if not clean[IDENTIFIER].equals(raw[IDENTIFIER]):
        raise ValueError('Mã nhà hoặc thứ tự dòng của hai tệp dữ liệu không khớp.')
    for col in COLUMNS:
        observed = raw[col].notna()
        if not np.array_equal(raw.loc[observed, col].to_numpy(),
                              clean.loc[observed, col].to_numpy()):
            raise ValueError(f'Dữ liệu gốc và sạch khác nhau tại ô đã có: {col}')
    train, test = split_indices(raw)
    for col in NUMERIC:
        missing = raw[col].isna()
        if missing.any():
            median = raw.loc[train, col].median()
            if not (clean.loc[missing, col] == median).all():
                raise ValueError(f'Giá trị điền của {col} khác trung vị tập train.')
    X, y = raw[FEATURES], raw[TARGET]
    return clean, raw, X.loc[train], X.loc[test], y.loc[train], y.loc[test]


def make_preprocessor():
    return ColumnTransformer([
        ('numeric', Pipeline([
            ('imputer', SimpleImputer(strategy='median')),
            ('scaler', StandardScaler()),
        ]), NUMERIC),
        ('categorical', Pipeline([
            ('imputer', SimpleImputer(strategy='most_frequent')),
            ('onehot', OneHotEncoder(handle_unknown='ignore')),
        ]), CATEGORICAL),
    ])


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2,
                              default=lambda x: x.item() if hasattr(x, 'item') else str(x)),
                    encoding='utf-8')
