"""
GUI website untuk training dan testing model.

Jalankan dari folder utama proyek:
    python webapp/app.py
lalu buka http://127.0.0.1:5000
"""
import base64
import io
import sys
import uuid
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, render_template, request, send_from_directory
from werkzeug.utils import secure_filename

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from common import (MODEL_NAMES, TARGET_COL, build_pipeline, compute_metrics,
                    get_features, load_data, make_target, plot_confusion_matrix,
                    ratio_from_filename, save_predictions)

MODELS_DIR = BASE_DIR / "models"
RESULTS_DIR = BASE_DIR / "results"
PREDICTIONS_DIR = BASE_DIR / "predictions"
UPLOAD_DIR = Path(__file__).resolve().parent / "uploads"
ALLOWED_EXT = {".csv", ".xlsx", ".xls"}

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024  # batas upload 50 MB


# ----------------------------------------------------------------------------
# Fungsi bantu
# ----------------------------------------------------------------------------
def read_upload(file):
    """Simpan file upload sementara, baca dengan load_data, lalu hapus filenya."""
    if file is None or file.filename == "":
        raise ValueError("Pilih file terlebih dahulu.")
    filename = secure_filename(file.filename) or "upload.csv"
    if Path(filename).suffix.lower() not in ALLOWED_EXT:
        raise ValueError("Format file tidak didukung. Gunakan .csv, .xlsx, atau .xls.")
    UPLOAD_DIR.mkdir(exist_ok=True)
    path = UPLOAD_DIR / filename
    file.save(path)
    try:
        return load_data(path), filename
    except Exception:
        raise ValueError("File tidak bisa dibaca. Pastikan isinya tabel CSV/Excel yang valid.")
    finally:
        path.unlink(missing_ok=True)


def cm_to_base64(cm, title):
    """Gambar confusion matrix ke memori lalu ubah menjadi teks base64 untuk <img>."""
    buffer = io.BytesIO()
    plot_confusion_matrix(cm, title, buffer)
    return base64.b64encode(buffer.getvalue()).decode("ascii")


def preview_html(pred_df):
    """Tabel HTML 100 baris pertama, kolom prediksi ditaruh paling depan."""
    cols = ["prediksi"] + [c for c in pred_df.columns if c != "prediksi"]
    return pred_df[cols].head(100).to_html(
        index=False, classes="table table-sm table-striped table-hover mb-0", border=0
    )


def save_run_predictions(df, y_pred, filename):
    """Simpan prediksi di subfolder unik per eksekusi agar sesi lain tidak menimpanya."""
    pred_file = f"{uuid.uuid4().hex}/{filename}"
    return save_predictions(df, y_pred, PREDICTIONS_DIR / pred_file), pred_file


def unused_model_name(name):
    """Nama model yang belum dipakai, supaya model yang sudah ada tidak tertimpa."""
    candidate, i = name, 2
    while (MODELS_DIR / f"{candidate}.joblib").exists():
        candidate, i = f"{name}_{i}", i + 1
    return candidate


def load_model(model_file):
    try:
        return joblib.load(MODELS_DIR / model_file)
    except Exception:
        app.logger.exception("Gagal memuat model %s", model_file)
        raise ValueError(f"Model '{model_file}' tidak bisa dibaca. File mungkin rusak, "
                         "latih ulang model tersebut.")


def list_models():
    return sorted(p.name for p in MODELS_DIR.glob("*.joblib"))


# ----------------------------------------------------------------------------
# Halaman
# ----------------------------------------------------------------------------
@app.route("/")
def index():
    comparison_path = RESULTS_DIR / "comparison.csv"
    rows, best_index = None, None
    if comparison_path.exists():
        table = pd.read_csv(comparison_path)
        table["nama_model"] = table["model"].map(MODEL_NAMES)
        best_index = int(table["test_accuracy"].idxmax())
        rows = table.to_dict("records")
    has_chart = (RESULTS_DIR / "comparison.png").exists()
    return render_template("index.html", rows=rows, best_index=best_index, has_chart=has_chart)


@app.route("/train", methods=["GET", "POST"])
def train():
    context = {"model_names": MODEL_NAMES, "selected": request.form.get("model", "rf")}
    if request.method == "POST":
        try:
            model_name = request.form.get("model")
            if model_name not in MODEL_NAMES:
                raise ValueError("Pilih algoritma yang valid.")
            df, filename = read_upload(request.files.get("file"))
            X = get_features(df)
            y = make_target(df)

            pipeline = build_pipeline(model_name)
            pipeline.fit(X, y)
            name = unused_model_name(f"{model_name}_{ratio_from_filename(filename)}")
            MODELS_DIR.mkdir(exist_ok=True)
            joblib.dump(pipeline, MODELS_DIR / f"{name}.joblib", compress=3)

            y_pred = pipeline.predict(X)
            metrics = compute_metrics(y, y_pred)
            pred_df, pred_file = save_run_predictions(df, y_pred, f"train_pred_{name}.csv")

            context.update(
                result=True, metrics=metrics, n_rows=len(df), filename=filename,
                model_file=f"{name}.joblib", pred_file=pred_file,
                cm_image=cm_to_base64(metrics["confusion_matrix"],
                                      f"Train - {MODEL_NAMES[model_name]}"),
                preview=preview_html(pred_df),
            )
        except ValueError as e:
            context["error"] = str(e)
    return render_template("train.html", **context)


@app.route("/test", methods=["GET", "POST"])
def test():
    models = list_models()
    context = {"models": models, "selected": request.form.get("model_file", "")}
    if request.method == "POST":
        try:
            model_file = request.form.get("model_file")
            if model_file not in models:
                raise ValueError("Pilih model yang valid. Latih model dulu jika daftar kosong.")
            df, filename = read_upload(request.files.get("file"))
            X = get_features(df)
            y = make_target(df) if TARGET_COL in df.columns else None

            pipeline = load_model(model_file)
            y_pred = pipeline.predict(X)
            name = Path(model_file).stem
            pred_df, pred_file = save_run_predictions(df, y_pred, f"test_pred_{name}.csv")

            context.update(result=True, n_rows=len(df), filename=filename,
                           pred_file=pred_file, preview=preview_html(pred_df))
            if y is not None:
                metrics = compute_metrics(y, y_pred)
                context.update(metrics=metrics,
                               cm_image=cm_to_base64(metrics["confusion_matrix"],
                                                     f"Test - {name}"))
        except ValueError as e:
            context["error"] = str(e)
    return render_template("test.html", **context)


@app.route("/download/<path:filename>")
def download(filename):
    return send_from_directory(PREDICTIONS_DIR, filename, as_attachment=True)


@app.route("/results/<path:filename>")
def results_file(filename):
    return send_from_directory(RESULTS_DIR, filename)


@app.errorhandler(413)
def too_large(_):
    return render_template("base.html", page_error="File terlalu besar (maksimal 50 MB)."), 413


@app.errorhandler(404)
def not_found(_):
    return render_template("base.html", page_error="Halaman atau file tidak ditemukan."), 404


if __name__ == "__main__":
    app.run(debug=False, port=5000)
