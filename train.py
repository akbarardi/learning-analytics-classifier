"""
Training model klasifikasi kelulusan.

Contoh:
    python train.py --train splits/train_80.csv --model rf
    python train.py --train splits/train_80.csv --model rf --out models/rf_80.joblib
"""
import argparse
import sys
from pathlib import Path

import joblib

from common import (MODEL_NAMES, build_pipeline, compute_metrics, get_features, load_data,
                    make_target, plot_confusion_matrix, print_metrics, ratio_from_filename,
                    save_predictions)


def main():
    parser = argparse.ArgumentParser(description="Latih model klasifikasi kelulusan mahasiswa.")
    parser.add_argument("--train", required=True, help="File data train (.csv/.xlsx/.xls)")
    parser.add_argument("--model", required=True, choices=list(MODEL_NAMES), help="Algoritma")
    parser.add_argument("--out", help="Lokasi file model (default: models/<model>_<rasio>.joblib)")
    args = parser.parse_args()

    ratio = ratio_from_filename(args.train)
    name = f"{args.model}_{ratio}"
    model_path = Path(args.out) if args.out else Path("models") / f"{name}.joblib"

    try:
        df = load_data(args.train)
        X = get_features(df)
        y = make_target(df)
    except (ValueError, OSError) as e:
        sys.exit(f"Error: {e}")

    print(f"Data train : {args.train} ({len(df):,} baris)")
    print(f"Algoritma  : {MODEL_NAMES[args.model]}")

    pipeline = build_pipeline(args.model)
    pipeline.fit(X, y)  # preprocessing + model di-fit hanya dengan data train

    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, model_path, compress=3)

    y_pred = pipeline.predict(X)
    metrics = compute_metrics(y, y_pred)
    print_metrics(metrics, f"Hasil training {MODEL_NAMES[args.model]} ({ratio})")

    pred_path = Path("predictions") / f"train_pred_{name}.csv"
    cm_path = Path("results") / f"cm_train_{name}.png"
    save_predictions(df, y_pred, pred_path)
    plot_confusion_matrix(metrics["confusion_matrix"],
                          f"Train - {MODEL_NAMES[args.model]} ({ratio})", cm_path)

    print(f"\nModel disimpan       : {model_path}")
    print(f"Prediksi disimpan    : {pred_path}")
    print(f"Confusion matrix PNG : {cm_path}")


if __name__ == "__main__":
    main()
