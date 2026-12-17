"""Independent checks on paired predictions. Never fit in the repository."""
import shutil
import subprocess
import sys

import joblib
import numpy as np
import pandas as pd

import common
from conftest import FEATURES, MODELS, REPORTS, ROOT, labels


def measure(actual, predicted):
    positive = np.asarray(actual) == "Lulus"
    yes = np.asarray(predicted) == "Lulus"
    tp, fn = int((positive & yes).sum()), int((positive & ~yes).sum())
    fp, tn = int((~positive & yes).sum()), int((~positive & ~yes).sum())
    return dict(tp=tp, fn=fn, fp=fp, tn=tn, accuracy=(tp+tn)/len(yes),
                precision=tp/(tp+fp) if tp+fp else 0, recall=tp/(tp+fn) if tp+fn else 0,
                f1=2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0)


def evaluate(splits, work):
    out = REPORTS / "ml-evaluation"
    out.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / "splits", work / "splits")
    with (out / "experiment.log").open("w") as log:
        subprocess.run([sys.executable, ROOT / "experiment.py"], cwd=work, stdout=log,
                       stderr=subprocess.STDOUT, check=True)
    rows = []
    for ratio, (train, test) in splits.items():
        seen = test.id_student.isin(train.id_student)
        for model in MODELS:
            name = f"{model}_{ratio}"
            original = joblib.load(ROOT / f"models/{name}.joblib")
            fresh = joblib.load(work / f"models/{name}.joblib")
            row = dict(name=name, algorithm=type(fresh["model"]).__name__,
                       columns_match=list(original.feature_names_in_) == FEATURES == list(fresh.feature_names_in_),
                       features=len(fresh["preprocessor"].get_feature_names_out()),
                       repeated_ids=int(test.loc[seen, "id_student"].nunique()), repeated_rows=int(seen.sum()))
            if model == "rf":
                pairs = list(zip(original["model"].estimators_, fresh["model"].estimators_))
                row.update(same_params=original["model"].get_params() == fresh["model"].get_params(),
                           same_seeds=sum(a.random_state == b.random_state for a, b in pairs),
                           different_sizes=sum(a.tree_.node_count != b.tree_.node_count for a, b in pairs))
            for phase, frame in [("train", train), ("test", test)]:
                x, y = common.get_features(frame), labels(frame)
                predicted = fresh.predict(x)
                saved = original.predict(x)
                row.update({f"saved_{phase}_{k}": v for k, v in measure(y, saved).items()})
                row[f"{phase}_n"] = len(predicted)
                row[f"{phase}_different"] = int((predicted != saved).sum())
                row[f"{phase}_classes"] = set(predicted) == {"Lulus", "Tidak Lulus"}
                row.update({f"{phase}_{k}": v for k, v in measure(y, predicted).items()})
                if phase == "test":
                    row["transform_delta"] = np.abs(original[0].transform(x) - fresh[0].transform(x)).max()
                    correct = y.eq(predicted)
                    row.update(seen_accuracy=correct[seen].mean(), new_accuracy=correct[~seen].mean(),
                               nonwithdrawn_accuracy=correct[frame.final_result.ne("Withdrawn")].mean())
                    if name == "dt_90":
                        frame.assign(prediksi=predicted).to_csv(out / "test_pred_dt_90.csv", index=False)
            rows.append(row)
    table = pd.DataFrame(rows).set_index("name")
    table.to_csv(out / "evaluation.csv")
    columns = ["train_accuracy", "test_accuracy", "test_precision", "test_recall", "test_f1",
               "test_tp", "test_fn", "test_fp", "test_tn"]
    slices = ["repeated_ids", "repeated_rows", "seen_accuracy", "new_accuracy", "nonwithdrawn_accuracy",
              "train_different", "test_different"]
    html = """<!doctype html><html lang="id"><meta charset="utf-8"><title>Evaluasi OULAD</title>
    <style>body{font:16px system-ui;color:#183444;margin:4%}table{border-collapse:collapse}
    td,th{padding:9px;border:1px solid #dae4ed}th{background:#133e59;color:white}
    tr:nth-child(even){background:#edf6fa}</style><h1>Evaluasi klasifikasi OULAD</h1>
    <p>Empat algoritma, tiga rasio. Nilai pecahan 0–1. Kelas positif Lulus. Kolom TP, FN, FP, TN dalam jumlah pendaftaran.
    Nama baris memuat kode algoritma dan persen training.</p>"""
    html += "<h2>Latih ulang lokal</h2>" + table[columns].round(6).to_html()
    html += "<h2>Model arsip kelompok</h2>" + table[["saved_" + c for c in columns]].round(6).to_html()
    html += """<h2>Generalisasi dan reproduksi</h2><p>Seen dan new membandingkan baris test dengan ID yang muncul
    dan tidak muncul di training. Nonwithdrawn mengecualikan Withdrawn hanya saat menghitung metrik subkelompok.
    Different menghitung prediksi berbeda antara model lama dan hasil latih ulang. Perbandingan bersifat deskriptif.
    Model memakai fitur seluruh semester. Pemilihan skor maksimum menggunakan test set dapat memberi estimasi optimistis.</p>"""
    html += table[slices].round(6).to_html()
    html += '<p><a href="evaluation.csv">CSV lengkap</a> · <a href="experiment.log">Log eksperimen</a></p></html>'
    (out / "index.html").write_text(html, encoding="utf-8")
    return table, work
