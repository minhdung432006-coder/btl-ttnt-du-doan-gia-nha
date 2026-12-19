"""Thành viên 2: kiểm tra, xử lý và lưu dữ liệu dùng chung."""
import joblib
import numpy as np
import pandas as pd

from cau_hinh import (CLEAN_CSV, FEATURES, IDENTIFIER, NUMERIC, PREP_OUTPUT,
                      RANDOM_STATE, RAW_CSV, TARGET, TEST_SIZE)
from du_lieu import make_preprocessor, read_data, sha256, split_indices, write_json


def prepare():
    raw = read_data(RAW_CSV, allow_missing=True)
    train, test = split_indices(raw)
    medians = raw.loc[train, NUMERIC].median()
    cleaned = raw.copy()
    log = []
    for col in NUMERIC:
        for index in raw.index[raw[col].isna()]:
            log.append({'ma_nha': raw.at[index, IDENTIFIER], 'ten_cot': col,
                        'gia_tri_da_dien': float(medians[col]),
                        'tap_du_lieu': 'train' if index in train else 'test'})
        cleaned[col] = raw[col].fillna(medians[col])
    if cleaned.isna().any().any():
        raise ValueError('Dữ liệu còn ô trống ở cột ngoài phạm vi xử lý.')
    for col in [*NUMERIC, TARGET]:
        if (cleaned[col] == cleaned[col].round()).all():
            cleaned[col] = cleaned[col].astype('int64')
    # Giữ nguyên chuỗi mã nhà có số 0 đầu; chỉ điền vị trí vốn trống.
    existing = read_data(CLEAN_CSV) if CLEAN_CSV.exists() else None
    if existing is None or not np.array_equal(existing.to_numpy(), cleaned.to_numpy()):
        cleaned.to_csv(CLEAN_CSV, index=False, encoding='utf-8-sig')
    pd.DataFrame(log).to_csv(CLEAN_CSV.parent / 'Nhat_ky_dien_o_trong.csv',
                             index=False, encoding='utf-8-sig')
    prep = make_preprocessor()
    X, y = raw[FEATURES], raw[TARGET]
    train_ready = prep.fit_transform(X.loc[train])
    test_ready = prep.transform(X.loc[test])
    PREP_OUTPUT.mkdir(parents=True, exist_ok=True)
    joblib.dump(prep, PREP_OUTPUT / 'bo_tien_xu_ly.joblib', compress=3)
    joblib.dump({'X_train': train_ready, 'X_test': test_ready,
                 'y_train': y.loc[train], 'y_test': y.loc[test],
                 'feature_names': prep.get_feature_names_out().tolist()},
                PREP_OUTPUT / 'du_lieu_da_xu_ly.joblib', compress=3)
    split = pd.DataFrame({'ma_nha': raw[IDENTIFIER],
                          'tap': ['train' if i in train else 'test' for i in raw.index]})
    split.to_csv(PREP_OUTPUT / 'chi_so_chia_tap.csv', index=False, encoding='utf-8-sig')
    summary = {'rows': len(raw), 'columns': len(raw.columns), 'train_rows': len(train),
               'test_rows': len(test), 'test_size': TEST_SIZE, 'random_state': RANDOM_STATE,
               'filled_cells': len(log), 'missing_after': int(cleaned.isna().sum().sum()),
               'train_shape': list(train_ready.shape), 'test_shape': list(test_ready.shape),
               'medians_used': {col: float(medians[col]) for col in NUMERIC if raw[col].isna().any()},
               'raw_sha256': sha256(RAW_CSV), 'clean_sha256': sha256(CLEAN_CSV)}
    write_json(PREP_OUTPUT / 'tom_tat_tien_xu_ly.json', summary)
    print(f"Đã xử lý {len(log)} ô trống; train {train_ready.shape}, test {test_ready.shape}.")
    return summary


if __name__ == '__main__':
    prepare()
