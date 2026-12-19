"""Thành viên 1: đọc dữ liệu Ames và xuất kết quả khảo sát ban đầu.

Chạy tại máy cá nhân:
    python ma_nguon/01_khao_sat_du_lieu.py
Hoặc chỉ định đầu vào/đầu ra:
    python ma_nguon/01_khao_sat_du_lieu.py --data du_lieu/Du_lieu_gia_nha_Ames_da_xu_ly.csv --out ket_qua/khao_sat

Chương trình đọc tệp đã xử lý ô trống. Không sửa dữ liệu, xóa dòng, mã hóa,
chuẩn hóa, chia tập hoặc huấn luyện mô hình.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import platform

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import pandas as pd
from pandas.api.types import is_numeric_dtype

from cau_hinh import CLEAN_CSV, SURVEY_OUTPUT


EXPECTED_COLUMNS = [
    "ma_nha", "dien_tich_dat_ft2", "chieu_rong_mat_tien_ft",
    "dien_tich_su_dung_ft2", "dien_tich_tang_ham_ft2", "so_phong_ngu",
    "so_phong_tam_day_du", "so_phong_tam_nua", "tong_so_phong",
    "so_cho_do_xe", "dien_tich_gara_ft2", "nam_xay_dung", "nam_cai_tao",
    "chat_luong_tong_the", "tinh_trang_tong_the", "khu_vuc", "kieu_nha",
    "loai_cong_trinh", "dieu_hoa_trung_tam", "thang_ban", "nam_ban",
    "gia_ban_usd",
]
CATEGORICAL = ["khu_vuc", "kieu_nha", "loai_cong_trinh", "dieu_hoa_trung_tam"]
TARGET = "gia_ban_usd"
IDENTIFIER = "ma_nha"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_data(path: Path) -> pd.DataFrame:
    """Giữ mã nhà dạng chuỗi để bảo toàn số 0 đầu; ô rỗng là thiếu."""
    if not path.is_file():
        raise FileNotFoundError(f"Không tìm thấy CSV: {path}")
    df = pd.read_csv(
        path, encoding="utf-8-sig",
        dtype={col: "string" for col in [IDENTIFIER, *CATEGORICAL]},
    )
    if df.empty:
        raise ValueError("Tệp CSV không có bản ghi dữ liệu.")
    if df.columns.tolist() != EXPECTED_COLUMNS:
        missing = sorted(set(EXPECTED_COLUMNS) - set(df.columns))
        extra = sorted(set(df.columns) - set(EXPECTED_COLUMNS))
        raise ValueError(
            f"Cấu trúc CSV khác bộ dữ liệu đã thống nhất. Thiếu: {missing}; "
            f"thừa: {extra}. Kiểm tra cả thứ tự 22 cột."
        )
    numeric = [c for c in EXPECTED_COLUMNS if c not in [IDENTIFIER, *CATEGORICAL]]
    invalid = [c for c in numeric if not is_numeric_dtype(df[c])]
    if invalid:
        raise ValueError(f"Cột số chứa giá trị không phải số: {invalid}")
    return df


def configure_plots() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 15,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.titleweight": "bold", "figure.facecolor": "white",
        "savefig.facecolor": "white", "axes.unicode_minus": False,
    })


def export_figures(df: pd.DataFrame, summary: dict, out: Path) -> None:
    """Xuất hình từ kết quả chạy thực, không tạo dữ liệu minh họa giả."""
    configure_plots()
    fig, ax = plt.subplots(figsize=(12.4, 5.2))
    ax.axis("off")
    ax.text(0, 1.02, "KẾT QUẢ ĐỌC VÀ KIỂM TRA DỮ LIỆU", transform=ax.transAxes,
            fontsize=22, weight="bold", color="#17324d")
    cols = ["ma_nha", "dien_tich_su_dung_ft2", "so_phong_ngu", "nam_xay_dung", TARGET]
    preview = df[cols].head(5).copy()
    preview.columns = ["Mã nhà", "DT sử dụng (ft²)", "Phòng ngủ", "Năm xây", "Giá bán (USD)"]
    table = ax.table(cellText=preview.values, colLabels=preview.columns,
                     loc="center", cellLoc="center", bbox=[0, 0.20, 1, 0.57],
                     colWidths=[.24, .24, .14, .15, .23])
    table.auto_set_font_size(False)
    table.set_fontsize(17)
    for (r, c), cell in table.get_celld().items():
        cell.set_edgecolor("#d5dde5")
        if r == 0:
            cell.set_facecolor("#17324d")
            cell.set_text_props(color="white", weight="bold")
        else:
            cell.set_facecolor("#f1f5f8" if r % 2 else "white")
    ax.text(0, .87,
            f"{summary['rows']:,} bản ghi   |   {summary['columns']} cột   |   "
            f"{summary['features']} đặc trưng đầu vào", transform=ax.transAxes, fontsize=18)
    ax.text(0, .09,
            f"Ô thiếu: {summary['missing_cells']}   |   Dòng trùng đủ 22 cột: "
            f"{summary['duplicate_full_rows']}   |   Mã nhà trùng: {summary['duplicate_ids']}",
            transform=ax.transAxes, fontsize=15)
    ax.text(0, .01, "Bảng hiển thị 5 dòng đầu và 5 cột để dễ đọc. CSV gốc có đủ 22 cột.",
            transform=ax.transAxes, fontsize=14, color="#4b5563")
    fig.tight_layout()
    fig.savefig(out / "01_ket_qua_doc_du_lieu.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    missing = df.isna().sum()
    missing = missing[missing > 0].sort_values()
    fig, ax = plt.subplots(figsize=(10.5, 4.5))
    if missing.empty:
        ax.text(.5, .5, "Không có ô thiếu", ha="center", transform=ax.transAxes)
    else:
        names = {"chieu_rong_mat_tien_ft": "Chiều rộng mặt tiền",
                 "dien_tich_tang_ham_ft2": "Diện tích tầng hầm",
                 "so_cho_do_xe": "Số chỗ đỗ xe", "dien_tich_gara_ft2": "Diện tích gara"}
        ax.barh([names.get(c, c) for c in missing.index], missing.values,
                color="#27678c", height=.56)
        for i, n in enumerate(missing.values):
            ax.text(n + max(missing.max() * .015, 1), i, str(n), va="center")
        ax.set_xlim(0, max(missing.max() * 1.15, 5))
    ax.set_title("Số ô thiếu theo thuộc tính", loc="left", pad=16)
    ax.set_xlabel("Số ô thiếu")
    ax.grid(axis="x", alpha=.18)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(out / "02_du_lieu_thieu.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    y = df[TARGET].dropna()
    fig, ax = plt.subplots(figsize=(10.5, 5))
    ax.hist(y, bins=35, color="#27678c", edgecolor="white")
    ax.axvline(y.median(), color="#a34a25", ls="--", lw=2,
               label=f"Trung vị: {y.median():,.0f} USD")
    ax.axvline(y.mean(), color="#286149", ls=":", lw=2,
               label=f"Trung bình: {y.mean():,.2f} USD")
    ax.set_title("Phân bố giá bán nhà trong bộ dữ liệu Ames", loc="left", pad=14)
    ax.set_xlabel("Giá bán (USD)")
    ax.set_ylabel("Số căn nhà")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=.16)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(out / "03_phan_bo_gia_ban.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10.5, 5))
    ax.scatter(df.dien_tich_su_dung_ft2, df[TARGET], s=13,
                alpha=.38, color="#27678c", edgecolors="none")
    ax.set_title("Diện tích sử dụng và giá bán", loc="left", pad=14)
    ax.set_xlabel("Diện tích sử dụng trên mặt đất (ft²)")
    ax.set_ylabel("Giá bán (USD)")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.grid(alpha=.16)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(out / "04_dien_tich_va_gia_ban.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def run(data_path: Path, out: Path) -> dict:
    data_path, out = Path(data_path), Path(out)
    original_hash = sha256(data_path) if data_path.is_file() else None
    df = load_data(data_path)
    out.mkdir(parents=True, exist_ok=True)
    x = df.drop(columns=[IDENTIFIER, TARGET])
    price_stats = {key: float(value) for key, value in df[TARGET].describe().items()}
    no_id = df.drop(columns=[IDENTIFIER])
    candidate_mask = no_id.duplicated(keep=False)
    summary = {
        "rows": int(len(df)), "columns": int(df.shape[1]), "features": int(x.shape[1]),
        "numeric_features": int(sum(is_numeric_dtype(x[c]) for c in x)),
        "categorical_features": CATEGORICAL,
        "missing_cells": int(df.isna().sum().sum()),
        "rows_with_missing": int(df.isna().any(axis=1).sum()),
        "missing_target": int(df[TARGET].isna().sum()),
        "missing_ids": int(df[IDENTIFIER].isna().sum()),
        "duplicate_full_rows": int(df.duplicated().sum()),
        "duplicate_ids": int(df[IDENTIFIER].duplicated().sum()),
        "duplicate_excess_ignoring_id": int(no_id.duplicated().sum()),
        "candidate_rows_ignoring_id": int(candidate_mask.sum()),
        "sale_year_min": int(df.nam_ban.min()), "sale_year_max": int(df.nam_ban.max()),
        "missing_by_column": {c: int(v) for c, v in df.isna().sum().items()},
        "price_stats_usd": price_stats,
        "csv_sha256": original_hash,
        "execution_utc": datetime.now(timezone.utc).isoformat(),
        "runtime": {"python": platform.python_version(), "pandas": pd.__version__,
                    "matplotlib": matplotlib.__version__},
    }
    schema = pd.DataFrame({"ten_cot": df.columns,
                           "kieu_pandas": [str(df[c].dtype) for c in df],
                           "so_o_thieu": df.isna().sum().values,
                           "ty_le_thieu_phan_tram": (df.isna().mean() * 100).round(4).values,
                           "so_gia_tri_khac_nhau": [df[c].nunique(dropna=True) for c in df]})
    schema.to_csv(out / "01_kieu_du_lieu_va_o_thieu.csv", index=False, encoding="utf-8-sig")
    df.head(5).to_csv(out / "02_nam_dong_dau.csv", index=False, encoding="utf-8-sig")
    df.describe().T.to_csv(out / "03_thong_ke_cot_so.csv", encoding="utf-8-sig")
    df.loc[candidate_mask].to_csv(out / "04_ban_ghi_can_kiem_tra_trung.csv",
                                 index=False, encoding="utf-8-sig")
    info = io.StringIO()
    df.info(buf=info)
    text = ["KHAO SAT DU LIEU AMES - THANH VIEN 1", "",
            f"So ban ghi: {summary['rows']}", f"So cot: {summary['columns']}",
            f"So dac trung: {summary['features']}",
            f"Tong o thieu: {summary['missing_cells']}",
            f"So dong co o thieu: {summary['rows_with_missing']}",
            f"Trung toan bo 22 cot: {summary['duplicate_full_rows']}",
            f"Ma nha trung: {summary['duplicate_ids']}",
            f"So dong lap du khi bo ma nha: {summary['duplicate_excess_ignoring_id']}",
            "", "5 DONG DAU (DU 22 COT)", df.head().to_string(index=False),
            "", "KIEU DU LIEU", info.getvalue(), "SO O THIEU", df.isna().sum().to_string(),
            "", "THONG KE GIA BAN USD", df[TARGET].describe().to_string(),
            "", "Luu y: cac ban ghi giong nhau khi bo ma nha chi la ung vien can kiem tra.",
            "Chuong trinh khong tu dong xoa ban ghi hoac thay doi tep dau vao."]
    (out / "05_ket_qua_chay.txt").write_text("\n".join(text), encoding="utf-8")
    export_figures(df, summary, out)
    summary["csv_unchanged"] = sha256(data_path) == original_hash
    if not summary["csv_unchanged"]:
        raise RuntimeError("Tep CSV dau vao da thay doi trong qua trinh chay.")
    (out / "06_tom_tat_khao_sat.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n".join(text[:13]))
    print(f"Gia trung binh: {price_stats['mean']:,.2f} USD")
    print(f"Gia trung vi: {price_stats['50%']:,.0f} USD")
    print(f"Da xuat ket qua vao: {out}")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Khao sat bo du lieu gia nha Ames")
    parser.add_argument("--data", type=Path, default=CLEAN_CSV)
    parser.add_argument("--out", type=Path, default=SURVEY_OUTPUT)
    args = parser.parse_args()
    try:
        run(args.data, args.out)
    except (FileNotFoundError, ValueError, RuntimeError) as exc:
        parser.exit(1, f"Loi: {exc}\n")


if __name__ == "__main__":
    main()
