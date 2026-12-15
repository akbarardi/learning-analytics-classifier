"""
Fungsi-fungsi bersama untuk train.py, test.py, experiment.py, dan webapp.

Semua logika machine learning (kolom fitur, label, preprocessing, model, metrik)
ada di file ini supaya tidak ditulis berulang-ulang.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # backend tanpa jendela, aman untuk server/terminal
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, precision_score, recall_score
from sklearn.naive_bayes import GaussianNB
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

# ----------------------------------------------------------------------------
# Konstanta
# ----------------------------------------------------------------------------
RANDOM_STATE = 42
TARGET_COL = "final_result"

# Kolom yang tidak dipakai sebagai fitur (tetap ada di file):
#   id_student        -> hanya nomor identitas
#   code_presentation -> hanya penanda tahun/semester
#   final_result      -> target
CATEGORICAL_COLS = [
    "code_module", "gender", "region", "highest_education",
    "imd_band", "age_band", "disability",
]
NUMERIC_COLS = [
    "num_of_prev_attempts", "studied_credits", "date_registration",
    "module_presentation_length", "total_vle_materials", "total_clicks",
    "active_days", "unique_vle_accessed", "avg_clicks_per_day",
    "avg_score", "num_assessments", "num_banked",
]

# Empat kelas asli dipetakan menjadi dua kelas (Withdrawn tidak dibuang)
LABEL_MAP = {
    "Pass": "Lulus",
    "Distinction": "Lulus",
    "Fail": "Tidak Lulus",
    "Withdrawn": "Tidak Lulus",
}
POS_LABEL = "Lulus"
LABELS = ["Lulus", "Tidak Lulus"]  # urutan baris/kolom confusion matrix

MODEL_NAMES = {
    "nb": "Naive Bayes",
    "dt": "Decision Tree",
    "rf": "Random Forest",
    "lr": "Logistic Regression",
}


# ----------------------------------------------------------------------------
# Data
# ----------------------------------------------------------------------------
def load_data(path):
    """Baca file .csv, .xlsx, atau .xls berdasarkan ekstensinya."""
    ext = Path(path).suffix.lower()
    if ext == ".csv":
        return pd.read_csv(path)
    if ext in (".xlsx", ".xls"):
        return pd.read_excel(path)
    raise ValueError(f"Format file '{ext}' tidak didukung. Gunakan .csv, .xlsx, atau .xls.")


def make_target(df):
    """Ubah final_result menjadi 'Lulus' / 'Tidak Lulus'."""
    if TARGET_COL not in df.columns:
        raise ValueError(f"Kolom target '{TARGET_COL}' tidak ditemukan di file.")
    y = df[TARGET_COL].map(LABEL_MAP)
    if y.isna().any():
        unknown = sorted(df.loc[y.isna(), TARGET_COL].astype(str).unique())
        raise ValueError(
            f"Nilai final_result tidak dikenal: {unknown}. "
            f"Nilai yang valid: {list(LABEL_MAP)}."
        )
    return y


def check_columns(df):
    """Hentikan program dengan pesan jelas jika ada kolom fitur yang hilang."""
    missing = [c for c in CATEGORICAL_COLS + NUMERIC_COLS if c not in df.columns]
    if missing:
        raise ValueError("Kolom berikut tidak ditemukan di file: " + ", ".join(missing))


def get_features(df):
    """Ambil kolom fitur saja (kolom lain di file dibiarkan, tidak dihapus)."""
    check_columns(df)
    X = df[CATEGORICAL_COLS + NUMERIC_COLS].copy()
    # Pengaman: kategorikal diperlakukan sebagai teks, numerik sebagai angka.
    X[CATEGORICAL_COLS] = X[CATEGORICAL_COLS].astype("object")
    X[NUMERIC_COLS] = X[NUMERIC_COLS].apply(pd.to_numeric, errors="coerce")
    return X


# ----------------------------------------------------------------------------
# Model
# ----------------------------------------------------------------------------
def make_model(model_name):
    """Buat objek model berdasarkan singkatan nb / dt / rf / lr."""
    if model_name == "nb":
        return GaussianNB()
    if model_name == "dt":
        return DecisionTreeClassifier(min_samples_leaf=20, random_state=RANDOM_STATE)
    if model_name == "rf":
        return RandomForestClassifier(
            n_estimators=200, min_samples_leaf=5, n_jobs=-1, random_state=RANDOM_STATE
        )
    if model_name == "lr":
        return LogisticRegression(max_iter=1000)
    raise ValueError(f"Model '{model_name}' tidak dikenal. Pilih salah satu: {list(MODEL_NAMES)}.")


def build_pipeline(model_name):
    """Pipeline = preprocessing + model. Di-fit hanya dengan data train."""
    categorical = Pipeline([
        # Imputer hanya pengaman jika file baru punya sel kosong
        ("imputer", SimpleImputer(strategy="constant", fill_value="Unknown")),
        ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
    ])
    numeric = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    preprocessor = ColumnTransformer(
        [("cat", categorical, CATEGORICAL_COLS), ("num", numeric, NUMERIC_COLS)],
        verbose_feature_names_out=False,  # nama fitur tanpa awalan "cat__"/"num__"
    )
    return Pipeline([("preprocessor", preprocessor), ("model", make_model(model_name))])


# ----------------------------------------------------------------------------
# Evaluasi dan output
# ----------------------------------------------------------------------------
def compute_metrics(y_true, y_pred):
    """Hitung accuracy, precision, recall (kelas positif = Lulus) dan confusion matrix."""
    return {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred, pos_label=POS_LABEL, zero_division=0),
        "recall": recall_score(y_true, y_pred, pos_label=POS_LABEL, zero_division=0),
        "confusion_matrix": confusion_matrix(y_true, y_pred, labels=LABELS),
    }


def print_metrics(metrics, title):
    """Cetak metrik dan confusion matrix ke terminal."""
    cm = metrics["confusion_matrix"]
    print(f"\n=== {title} ===")
    print(f"Accuracy  : {metrics['accuracy']:.4f}")
    print(f"Precision : {metrics['precision']:.4f}  (kelas positif = Lulus)")
    print(f"Recall    : {metrics['recall']:.4f}  (kelas positif = Lulus)")
    print("Confusion matrix (baris = aktual, kolom = prediksi):")
    print(pd.DataFrame(cm, index=LABELS, columns=LABELS).to_string())


def plot_confusion_matrix(cm, title, save_path):
    """Gambar confusion matrix dan simpan sebagai PNG (save_path: path file atau BytesIO)."""
    fig, ax = plt.subplots(figsize=(5, 4.2))
    ax.imshow(cm, cmap="Blues")
    ax.set_xticks(range(len(LABELS)), LABELS)
    ax.set_yticks(range(len(LABELS)), LABELS)
    ax.set_xlabel("Prediksi")
    ax.set_ylabel("Aktual")
    ax.set_title(title)
    for i in range(len(LABELS)):
        for j in range(len(LABELS)):
            color = "white" if cm[i, j] > cm.max() / 2 else "#191919"
            ax.text(j, i, f"{cm[i, j]:,}", ha="center", va="center", color=color, fontsize=12)
    fig.tight_layout()
    if isinstance(save_path, (str, Path)):
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(save_path, dpi=120, format="png")
    plt.close(fig)


def save_predictions(df, y_pred, path):
    """Simpan semua kolom asli ditambah kolom 'prediksi'."""
    out = df.copy()
    out["prediksi"] = y_pred
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(path, index=False)
    return out


def ratio_from_filename(path):
    """Ambil rasio dari nama file, misalnya 'train_80.csv' -> '80'."""
    stem = Path(path).stem
    return stem.split("_")[-1] if "_" in stem else stem
