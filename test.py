"""
Testing model yang sudah dilatih.

Contoh:
    python test.py --test splits/test_20.csv --model-file models/rf_80.joblib

Jika file test tidak punya kolom final_result, program hanya menyimpan prediksi.
"""
import argparse
import sys
from pathlib import Path

import joblib

from common import (TARGET_COL, compute_metrics, get_features, load_data, make_target,
                    plot_confusion_matrix, print_metrics, save_predictions)


def main():
    parser = argparse.ArgumentParser(description="Uji model klasifikasi kelulusan mahasiswa.")
    parser.add_argument("--test", required=True, help="File data test (.csv/.xlsx/.xls)")
    parser.add_argument("--model-file", required=True, help="File model .joblib hasil train.py")
    args = parser.parse_args()

    model_path = Path(args.model_file)
    if not model_path.exists():
        sys.exit(f"Error: file model '{model_path}' tidak ditemukan. Jalankan train.py dulu.")

    try:
        df = load_data(args.test)
        X = get_features(df)
        y = make_target(df) if TARGET_COL in df.columns else None
    except (ValueError, OSError) as e:
        sys.exit(f"Error: {e}")

    try:
        pipeline = joblib.load(model_path)
    except Exception:
        sys.exit(f"Error: file model '{model_path}' tidak bisa dibaca. Latih ulang model tersebut.")
    y_pred = pipeline.predict(X)

    name = model_path.stem
    pred_path = Path("predictions") / f"test_pred_{name}.csv"
    save_predictions(df, y_pred, pred_path)

    print(f"Data test : {args.test} ({len(df):,} baris)")
    print(f"Model     : {model_path}")

    if y is None:
        print(f"\nKolom '{TARGET_COL}' tidak ada, jadi metrik tidak bisa dihitung.")
        print("Hanya prediksi yang disimpan.")
        print(f"Prediksi disimpan : {pred_path}")
        return

    metrics = compute_metrics(y, y_pred)
    print_metrics(metrics, f"Hasil testing {name}")

    cm_path = Path("results") / f"cm_test_{name}.png"
    plot_confusion_matrix(metrics["confusion_matrix"], f"Test - {name}", cm_path)
    print(f"\nPrediksi disimpan    : {pred_path}")
    print(f"Confusion matrix PNG : {cm_path}")


if __name__ == "__main__":
    main()
