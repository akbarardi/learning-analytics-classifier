"""
Eksperimen perbandingan: 3 rasio split x 4 algoritma.

Jalankan sekali:
    python experiment.py

Output:
    models/<model>_<rasio>.joblib
    results/comparison.csv dan results/comparison.png
    results/cm_test_<model>_<rasio>.png
    results/rf_feature_importance.png  (Random Forest rasio 80)
    results/nb_params_80.csv           (parameter Naive Bayes untuk hitung manual)
"""
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import (MODEL_NAMES, NUMERIC_COLS, build_pipeline, compute_metrics, get_features,
                    load_data, make_target, plot_confusion_matrix)

RATIOS = ["75", "80", "90"]
TEST_RATIO = {"75": "25", "80": "20", "90": "10"}
SPLITS_DIR = Path("splits")
MODELS_DIR = Path("models")
RESULTS_DIR = Path("results")

MODEL_COLORS = {"nb": "#257de0", "dt": "#f47230", "rf": "#00b894", "lr": "#f2a600"}


def run_all():
    """Latih dan evaluasi semua kombinasi rasio x model. Kembalikan tabel hasil."""
    rows = []
    for ratio in RATIOS:
        train_df = load_data(SPLITS_DIR / f"train_{ratio}.csv")
        test_df = load_data(SPLITS_DIR / f"test_{TEST_RATIO[ratio]}.csv")
        X_train, y_train = get_features(train_df), make_target(train_df)
        X_test, y_test = get_features(test_df), make_target(test_df)

        for model_name in MODEL_NAMES:
            print(f"Melatih {MODEL_NAMES[model_name]:<20} rasio {ratio}:{TEST_RATIO[ratio]} ...")
            pipeline = build_pipeline(model_name)
            pipeline.fit(X_train, y_train)
            joblib.dump(pipeline, MODELS_DIR / f"{model_name}_{ratio}.joblib", compress=3)

            train_m = compute_metrics(y_train, pipeline.predict(X_train))
            test_m = compute_metrics(y_test, pipeline.predict(X_test))
            plot_confusion_matrix(test_m["confusion_matrix"],
                                  f"Test - {MODEL_NAMES[model_name]} ({ratio}:{TEST_RATIO[ratio]})",
                                  RESULTS_DIR / f"cm_test_{model_name}_{ratio}.png")
            rows.append({
                "rasio": f"{ratio}:{TEST_RATIO[ratio]}",
                "model": model_name,
                "train_accuracy": round(train_m["accuracy"], 4),
                "test_accuracy": round(test_m["accuracy"], 4),
                "test_precision": round(test_m["precision"], 4),
                "test_recall": round(test_m["recall"], 4),
            })
    return pd.DataFrame(rows)


def plot_comparison(results, save_path):
    """Bar chart test accuracy per model, dikelompokkan per rasio."""
    ratios = list(results["rasio"].unique())
    models = list(MODEL_NAMES)
    width = 0.2
    fig, ax = plt.subplots(figsize=(9, 5))
    for i, model_name in enumerate(models):
        values = [results.query("rasio == @r and model == @model_name")["test_accuracy"].iloc[0]
                  for r in ratios]
        positions = [x + (i - 1.5) * width for x in range(len(ratios))]
        bars = ax.bar(positions, values, width * 0.9, label=MODEL_NAMES[model_name],
                      color=MODEL_COLORS[model_name])
        ax.bar_label(bars, fmt="%.3f", fontsize=8, padding=2, color="#191919")
    ax.set_xticks(range(len(ratios)), [f"Rasio {r}" for r in ratios])
    ax.set_ylabel("Test accuracy")
    ax.set_ylim(0, 1.0)
    ax.set_title("Perbandingan test accuracy per model dan rasio split", pad=28)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncols=4, frameon=False, fontsize=9)
    ax.grid(axis="y", color="#e6e6e6")
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    fig.savefig(save_path, dpi=120)
    plt.close(fig)


def plot_rf_importance(model_path, save_path, top_n=15):
    """Top 15 feature importance dari Random Forest."""
    pipeline = joblib.load(model_path)
    names = pipeline.named_steps["preprocessor"].get_feature_names_out()
    importance = pd.Series(pipeline.named_steps["model"].feature_importances_, index=names)
    top = importance.sort_values().tail(top_n)

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.barh(top.index, top.values, color="#257de0")
    ax.set_xlabel("Importance")
    ax.set_title(f"Top {top_n} feature importance - Random Forest (rasio 80:20)")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    fig.savefig(save_path, dpi=120)
    plt.close(fig)


def nb_feature_table(pipeline, df):
    """
    Tabel 55 fitur yang dilihat GaussianNB: 12 numerik + 43 kolom one-hot.
    Kolom numerik diganti nilai ASLI (belum di-scale). GaussianNB tidak terpengaruh
    scaling, jadi prediksinya tetap sama. Kolom one-hot tetap bernilai 0/1.
    """
    preprocessor = pipeline.named_steps["preprocessor"]
    X_raw = get_features(df)
    X = pd.DataFrame(preprocessor.transform(X_raw),
                     columns=preprocessor.get_feature_names_out(), index=df.index)
    X[NUMERIC_COLS] = X_raw[NUMERIC_COLS]
    return X


def save_nb_params(train_path, model_path, save_path):
    """
    Simpan parameter Naive Bayes (semua 55 fitur) untuk contoh perhitungan manual.
    Mean dan varians dihitung per kelas dari data train, varians memakai ddof=0
    (varians populasi), sama seperti GaussianNB.
    """
    df = load_data(train_path)
    y = make_target(df)
    pipeline = joblib.load(model_path)
    X = nb_feature_table(pipeline, df)
    model = pipeline.named_steps["model"]
    priors = dict(zip(model.classes_, model.class_prior_))

    rows = []
    for kelas, group in X.groupby(y):
        for col in X.columns:
            rows.append({
                "kelas": kelas,
                "class_prior": round(priors[kelas], 6),
                "fitur": col,
                "jenis": "numerik" if col in NUMERIC_COLS else "kategorikal one-hot",
                "mean": round(group[col].mean(), 6),
                "var": round(group[col].var(ddof=0), 6),
            })
    pd.DataFrame(rows).to_csv(save_path, index=False)


def check_nb_params(params_path, model_path, test_path):
    """
    Hitung prediksi Naive Bayes secara manual dari file parameter, lalu bandingkan
    dengan nb_80.predict. Skor tiap kelas = log(prior) + jumlah log-likelihood Gaussian.
    """
    params = pd.read_csv(params_path)
    df = load_data(test_path)
    pipeline = joblib.load(model_path)
    X = nb_feature_table(pipeline, df)

    scores = {}
    for kelas, p in params.groupby("kelas"):
        p = p.set_index("fitur").loc[X.columns]
        mean, var = p["mean"].values, p["var"].values
        log_likelihood = -0.5 * np.log(2 * np.pi * var) - (X.values - mean) ** 2 / (2 * var)
        scores[kelas] = np.log(p["class_prior"].iloc[0]) + log_likelihood.sum(axis=1)
    manual = pd.DataFrame(scores).idxmax(axis=1).values

    model_pred = pipeline.predict(get_features(df))
    cocok = (manual == model_pred).mean() * 100
    print(f"\nCek parameter Naive Bayes ({len(X.columns)} fitur, {len(df):,} baris {test_path}):")
    print(f"Prediksi manual cocok dengan nb_80.predict: {cocok:.2f}%")
    return cocok


def main():
    MODELS_DIR.mkdir(exist_ok=True)
    RESULTS_DIR.mkdir(exist_ok=True)

    results = run_all()
    results.to_csv(RESULTS_DIR / "comparison.csv", index=False)
    plot_comparison(results, RESULTS_DIR / "comparison.png")
    plot_rf_importance(MODELS_DIR / "rf_80.joblib", RESULTS_DIR / "rf_feature_importance.png")
    save_nb_params(SPLITS_DIR / "train_80.csv", MODELS_DIR / "nb_80.joblib",
                   RESULTS_DIR / "nb_params_80.csv")
    check_nb_params(RESULTS_DIR / "nb_params_80.csv", MODELS_DIR / "nb_80.joblib",
                    SPLITS_DIR / "test_20.csv")

    table = results.copy()
    table["selisih"] = (table["train_accuracy"] - table["test_accuracy"]).round(4)
    print("\n=== HASIL PERBANDINGAN ===")
    print(table.to_string(index=False))

    best = results.loc[results["test_accuracy"].idxmax()]
    print(f"\nModel terbaik: {MODEL_NAMES[best['model']]} rasio {best['rasio']} "
          f"(test accuracy {best['test_accuracy']:.4f})")
    print(f"Hasil disimpan di folder {RESULTS_DIR}/ dan model di {MODELS_DIR}/")


if __name__ == "__main__":
    main()
