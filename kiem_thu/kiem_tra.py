"""Kiểm tra dữ liệu, mô hình đã lưu và ràng buộc nhập liệu: python kiem_thu/kiem_tra.py."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'ma_nguon'))

import ast
import json
import unittest

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error

from cau_hinh import (CLEAN_CSV, COLUMNS, FEATURES, IDENTIFIER, MODELS, OUTPUT,
                      ROOT, SOURCE_DIR, SAMPLE_JSON, TARGET)
from du_doan import load_saved_model, predict_house, validate_input
from du_lieu import read_data, training_data


class ProjectChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.clean, cls.raw, cls.X_train, cls.X_test, cls.y_train, cls.y_test = training_data()
        cls.sample = json.loads(SAMPLE_JSON.read_text(encoding='utf-8'))

    def test_data_and_split(self):
        self.assertEqual(self.clean.shape, (2930, 22))
        self.assertEqual(self.clean.columns.tolist(), COLUMNS)
        self.assertEqual(int(self.clean.isna().sum().sum()), 0)
        self.assertEqual(int(self.raw.isna().sum().sum()), 493)
        self.assertEqual(len(self.X_train), 2344)
        self.assertEqual(len(self.X_test), 586)
        self.assertFalse(set(self.X_train.index) & set(self.X_test.index))
        self.assertTrue(self.clean[IDENTIFIER].str.len().eq(10).all())
        self.assertEqual(self.clean.iloc[0][IDENTIFIER], '0526301100')
        self.assertTrue(self.clean[TARGET].equals(self.raw[TARGET]))

    def test_saved_models_and_metric_files(self):
        table = pd.read_csv(OUTPUT / 'so_sanh_mo_hinh.csv').set_index('Mo hinh')
        saved_predictions = pd.read_csv(OUTPUT / 'ket_qua_du_doan.csv', dtype={IDENTIFIER: 'string'})
        folds = pd.read_csv(OUTPUT / 'ket_qua_tung_fold.csv')
        self.assertEqual(set(table.index), set(MODELS))
        self.assertEqual(saved_predictions[IDENTIFIER].tolist(),
                         self.raw.loc[self.y_test.index, IDENTIFIER].tolist())
        np.testing.assert_array_equal(saved_predictions['Gia thuc te'], self.y_test)
        clean_test = self.clean.loc[self.y_test.index, FEATURES]
        for name in MODELS:
            with self.subTest(model=name):
                model = load_saved_model(name)
                predictions = model.predict(self.X_test)
                np.testing.assert_allclose(predictions, saved_predictions[name], rtol=1e-12, atol=1e-8)
                np.testing.assert_allclose(predictions, model.predict(clean_test), rtol=1e-12, atol=1e-8)
                self.assertEqual(model.named_steps['prep'].get_feature_names_out().size, 59)
                for metric, actual in [('MAE', mean_absolute_error(self.y_test, predictions)),
                                       ('RMSE', root_mean_squared_error(self.y_test, predictions)),
                                       ('R2', r2_score(self.y_test, predictions))]:
                    self.assertAlmostEqual(float(table.loc[name, metric]), actual, places=7)
                scores = folds.loc[folds['Mo hinh'] == name, 'RMSE']
                self.assertEqual(len(scores), 5)
                self.assertAlmostEqual(float(table.loc[name, 'CV_RMSE']), scores.mean(), places=7)

    def test_validation_rejects_invalid_input(self):
        cases = [
            {'so_phong_ngu': 8, 'tong_so_phong': 6},
            {'nam_xay_dung': 2008, 'nam_cai_tao': 2005},
            {'thang_ban': 13}, {'chat_luong_tong_the': 11},
            {'dien_tich_dat_ft2': -1}, {'dien_tich_su_dung_ft2': 0},
            {'dien_tich_gara_ft2': float('nan')}, {'chieu_rong_mat_tien_ft': float('inf')},
            {'so_phong_ngu': 2.5}, {'so_cho_do_xe': True},
            {'khu_vuc': 'KHONG_CO'}, {'nam_ban': 2026},
        ]
        for replacement in cases:
            with self.subTest(values=replacement), self.assertRaises(ValueError):
                validate_input({**self.sample, **replacement}, self.clean)
        missing = dict(self.sample)
        missing.pop('dien_tich_dat_ft2')
        with self.assertRaises(ValueError):
            validate_input(missing, self.clean)
        with self.assertRaises(ValueError):
            validate_input({**self.sample, TARGET: 100000}, self.clean)

    def test_valid_input_zero_and_reordered_keys(self):
        values = dict(reversed(list(self.sample.items())))
        values.update(dien_tich_gara_ft2=0, so_cho_do_xe=0, dien_tich_tang_ham_ft2=0)
        frame = validate_input(values, self.clean)
        self.assertEqual(frame.columns.tolist(), FEATURES)
        for name in MODELS:
            result = predict_house(values, name)
            self.assertTrue(np.isfinite(result) and result > 0)

    def test_all_sources_compile(self):
        for path in [*SOURCE_DIR.glob('*.py'), *(ROOT / 'kiem_thu').glob('*.py')]:
            with self.subTest(file=path.name):
                ast.parse(path.read_text(encoding='utf-8'), filename=path.name)


if __name__ == '__main__':
    unittest.main(verbosity=2)
