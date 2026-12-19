"""Huấn luyện bốn mô hình, tìm tham số trong train, đánh giá một tập test."""
import argparse
from datetime import datetime, timezone
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import time

import joblib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import GridSearchCV, KFold, RandomizedSearchCV, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeRegressor

from cau_hinh import (CLEAN_CSV, IDENTIFIER, MODELS, N_SPLITS, OUTPUT,
                      RANDOM_STATE, RAW_CSV, model_directory)
from du_lieu import make_preprocessor, sha256, training_data, write_json


def make_pipeline(model):
    return Pipeline([('prep', make_preprocessor()), ('model', model)])


def create_models(jobs=2):
    cv = KFold(n_splits=N_SPLITS, shuffle=False)
    common = {'cv': cv, 'scoring': 'neg_root_mean_squared_error', 'n_jobs': jobs,
              'error_score': 'raise', 'return_train_score': True}
    return {
        'Linear Regression': make_pipeline(LinearRegression()),
        'Ridge Regression': GridSearchCV(make_pipeline(Ridge()),
            {'model__alpha': [0.1, 1.0, 10.0, 100.0]}, **common),
        'Decision Tree': GridSearchCV(make_pipeline(DecisionTreeRegressor(random_state=RANDOM_STATE)),
            {'model__max_depth': [3, 5, 7, 10, 15, None],
             'model__min_samples_split': [2, 10, 20],
             'model__min_samples_leaf': [1, 5, 10, 20]}, **common),
        'Random Forest': RandomizedSearchCV(
            make_pipeline(RandomForestRegressor(random_state=RANDOM_STATE, n_jobs=1)),
            {'model__n_estimators': [100, 200, 300, 500],
             'model__max_depth': [None, 8, 12, 16, 20],
             'model__min_samples_split': [2, 5, 10],
             'model__min_samples_leaf': [1, 2, 4, 8],
             'model__max_features': [1.0, 'sqrt', 0.5, 0.33]},
            n_iter=20, random_state=RANDOM_STATE, **common),
    }


def draw_predictions(y, predicted, path, title):
    fig, ax = plt.subplots(figsize=(7, 6))
    ax.scatter(y, predicted, alpha=0.45, s=20)
    low, high = min(y.min(), predicted.min()), max(y.max(), predicted.max())
    ax.plot([low, high], [low, high], 'r--')
    ax.set(xlabel='Giá thực tế (USD)', ylabel='Giá dự đoán (USD)', title=title)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)


def train(selected=None, jobs=2, output=OUTPUT):
    if jobs < 1:
        raise ValueError('Số tiến trình phải từ 1 trở lên.')
    selected = list(MODELS) if selected is None else list(selected)
    if not selected or any(name not in MODELS for name in selected):
        raise ValueError('Tên mô hình không hợp lệ.')
    output.mkdir(parents=True, exist_ok=True)
    model_dir = model_directory(output)
    model_dir.mkdir(exist_ok=True)
    clean, raw, X_train, X_test, y_train, y_test = training_data()
    estimators = create_models(jobs)
    cv = KFold(n_splits=N_SPLITS, shuffle=False)
    results, details = [], {}
    predictions = pd.DataFrame({'ma_nha': raw.loc[y_test.index, IDENTIFIER].to_numpy(),
                                'Gia thuc te': y_test.to_numpy()})
    cv_rows = []
    started = time.time()
    for name in selected:
        begin = time.time()
        print(f'Đang huấn luyện: {name}', flush=True)
        estimator = estimators[name]
        estimator.fit(X_train, y_train)
        if hasattr(estimator, 'best_estimator_'):
            fitted = estimator.best_estimator_
            index = estimator.best_index_
            scores = np.array([-estimator.cv_results_[f'split{k}_test_score'][index]
                               for k in range(N_SPLITS)])
            params = estimator.best_params_
            pd.DataFrame(estimator.cv_results_).to_csv(
                output / f'{MODELS[name]}_tim_tham_so.csv', index=False, encoding='utf-8-sig')
        else:
            fitted = estimator
            scores = -cross_val_score(estimator, X_train, y_train, cv=cv,
                                      scoring='neg_root_mean_squared_error', n_jobs=jobs,
                                      error_score='raise')
            params = {}
        pred = fitted.predict(X_test)
        train_pred = fitted.predict(X_train)
        row = {'Mo hinh': name, 'MAE': mean_absolute_error(y_test, pred),
               'RMSE': root_mean_squared_error(y_test, pred), 'R2': r2_score(y_test, pred),
               'CV_RMSE': float(scores.mean()), 'CV_RMSE_std': float(scores.std()),
               'Train_RMSE': root_mean_squared_error(y_train, train_pred),
               'Train_R2': r2_score(y_train, train_pred)}
        results.append(row)
        predictions[name] = pred
        for k, score in enumerate(scores, 1):
            cv_rows.append({'Mo hinh': name, 'Fold': k, 'RMSE': float(score)})
        joblib.dump(fitted, model_dir / f'{MODELS[name]}.joblib', compress=3)
        draw_predictions(y_test, pred, output / f'{MODELS[name]}.png', name)
        model = fitted.named_steps['model']
        if hasattr(model, 'feature_importances_'):
            importance = pd.DataFrame({
                'Dac trung': fitted.named_steps['prep'].get_feature_names_out(),
                'Do quan trong': model.feature_importances_,
            }).sort_values('Do quan trong', ascending=False)
            importance.to_csv(output / f'{MODELS[name]}_dac_trung.csv', index=False, encoding='utf-8-sig')
        details[name] = {'best_params': params, 'seconds': round(time.time() - begin, 2),
                         'model_file': Path(os.path.relpath(model_dir / f'{MODELS[name]}.joblib', output)).as_posix()}
        print(f"MAE={row['MAE']:.2f}; RMSE={row['RMSE']:.2f}; R²={row['R2']:.4f}; CV={row['CV_RMSE']:.2f}", flush=True)
    table = pd.DataFrame(results)
    table.to_csv(output / 'so_sanh_mo_hinh.csv', index=False, encoding='utf-8-sig')
    predictions.to_csv(output / 'ket_qua_du_doan.csv', index=False, encoding='utf-8-sig')
    pd.DataFrame(cv_rows).to_csv(output / 'ket_qua_tung_fold.csv', index=False, encoding='utf-8-sig')
    for metric in ['MAE', 'RMSE', 'R2']:
        fig, ax = plt.subplots(figsize=(9, 5))
        bars = ax.bar(table['Mo hinh'], table[metric], color=['steelblue', 'orange', 'green', 'purple'][:len(table)])
        ax.bar_label(bars, fmt='%.4f' if metric == 'R2' else '%.2f')
        ax.set(title=f'So sánh {metric}', ylabel=metric)
        ax.tick_params(axis='x', rotation=12)
        fig.tight_layout()
        fig.savefig(output / f'so_sanh_{metric}.png', dpi=160)
        plt.close(fig)
    best = str(table.loc[table['CV_RMSE'].idxmin(), 'Mo hinh'])
    metadata = {
        'created_utc': datetime.now(timezone.utc).isoformat(), 'python': platform.python_version(),
        'versions': {name: importlib.metadata.version(name) for name in
                     ['numpy', 'pandas', 'scipy', 'scikit-learn', 'joblib', 'matplotlib']},
        'raw_sha256': sha256(RAW_CSV), 'clean_sha256': sha256(CLEAN_CSV),
        'rows': len(clean), 'train_rows': len(X_train), 'test_rows': len(X_test),
        'train_indices': X_train.index.tolist(), 'test_indices': X_test.index.tolist(),
        'cv': {'n_splits': N_SPLITS, 'shuffle': False,
               'preprocessing_refit_in_each_fold': True,
               'selection': 'CV_RMSE thấp nhất trong train'},
        'models': details, 'best_model': best, 'seconds': round(time.time() - started, 2),
    }
    write_json(output / 'thong_tin_huan_luyen.json', metadata)
    print(f'Đã lưu {len(selected)} mô hình. Lựa chọn theo CV: {best}.', flush=True)
    return table


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--jobs', type=int, default=2, help='Số tiến trình tìm tham số, mặc định 2.')
    parser.add_argument('--models', nargs='+', choices=list(MODELS), default=list(MODELS))
    args = parser.parse_args()
    output = OUTPUT if set(args.models) == set(MODELS) else OUTPUT / 'thu_rieng' / 'lua_chon'
    train(args.models, jobs=args.jobs, output=output)


if __name__ == '__main__':
    main()
