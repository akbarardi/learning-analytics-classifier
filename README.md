# learning-analytics-classifier

Klasifikasi kelulusan mahasiswa memakai dataset **OULAD** (Open University Learning Analytics
Dataset). Tugas Besar mata kuliah Artificial Intelligence.

Model memprediksi apakah seorang mahasiswa **Lulus** atau **Tidak Lulus** pada satu modul,
berdasarkan data demografi, data registrasi, aktivitas di VLE, dan nilai assessment.
Empat algoritma dibandingkan: Naive Bayes, Decision Tree, Random Forest, dan Logistic Regression,
masing-masing pada tiga rasio split (75:25, 80:20, 90:10).

## Struktur folder

```
prepare_data.py       Task 1: gabungkan tabel OULAD -> oulad_final.csv
split.py              Task 1: stratified split -> splits/
oulad_final.csv       dataset final (32.593 baris x 22 kolom)
splits/               train_75/test_25, train_80/test_20, train_90/test_10

common.py             fungsi bersama (kolom fitur, label, pipeline, metrik, plot)
train.py              training satu model dari file train
test.py               testing satu model pada file test
experiment.py         perbandingan 4 model x 3 rasio
models/               model tersimpan (<model>_<rasio>.joblib)
results/              comparison.csv/png, confusion matrix, feature importance, parameter NB
predictions/          CSV prediksi (tidak di-commit, dibuat ulang saat program dijalankan)
webapp/               GUI website (Flask + Bootstrap + Alpine.js)
requirements.txt
```

## Instalasi

Membutuhkan Python 3.11 atau lebih baru (pandas 3.x).

```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux / macOS
pip install -r requirements.txt
```

## Urutan menjalankan

```bash
python prepare_data.py     # (Task 1) hanya jika oulad_final.csv belum ada
python split.py            # (Task 1) hanya jika splits/ belum ada
python experiment.py       # latih & bandingkan semua model, isi models/ dan results/

# Training satu model
python train.py --train splits/train_80.csv --model rf
python train.py --train splits/train_80.csv --model rf --out models/rf_80.joblib

# Testing
python test.py --test splits/test_20.csv --model-file models/rf_80.joblib

# GUI website, lalu buka http://127.0.0.1:5000
python webapp/app.py
```

Pilihan `--model`: `nb` (Naive Bayes), `dt` (Decision Tree), `rf` (Random Forest),
`lr` (Logistic Regression). File input boleh `.csv`, `.xlsx`, atau `.xls`.

`train.py` menghasilkan file model `.joblib`, `predictions/train_pred_<model>_<rasio>.csv`,
metrik training di terminal, dan `results/cm_train_<model>_<rasio>.png`.
`test.py` menghasilkan `predictions/test_pred_<nama model>.csv`, metrik di terminal, dan
`results/cm_test_<nama model>.png`. Jika file test tidak punya kolom `final_result`,
hanya prediksi yang disimpan.

## Hasil

Hasil lengkap ada di `results/comparison.csv` dan `results/comparison.png` (juga tampil di beranda
webapp). Decision Tree dan Random Forest memberi test accuracy tertinggi (sekitar 0,92), diikuti
Logistic Regression (sekitar 0,90) dan Naive Bayes (sekitar 0,84). Selisih akurasi train dan test
semua model di bawah 4 poin.

## Catatan keputusan

**Label biner.** `final_result` punya empat nilai dan dipetakan di dalam program
(file CSV tidak diubah):

| final_result | Label |
|---|---|
| Pass, Distinction | Lulus |
| Fail, Withdrawn | Tidak Lulus |

Withdrawn tidak dibuang karena mahasiswa yang mengundurkan diri juga tidak lulus modul.
Precision dan recall dihitung dengan kelas positif **Lulus**.

**Kolom yang tidak dipakai sebagai fitur** (kolomnya tetap ada di file):

- `id_student`: hanya nomor identitas, tidak punya arti untuk prediksi.
- `code_presentation`: hanya penanda tahun/semester (misalnya 2013J); model tidak boleh
  bergantung pada semester tertentu.
- `final_result`: ini target yang diprediksi.

**Preprocessing.** Satu sklearn `Pipeline` yang di-fit hanya dengan data train:
kategorikal → `SimpleImputer(constant "Unknown")` + `OneHotEncoder(handle_unknown="ignore")`;
numerik → `SimpleImputer(median)` + `StandardScaler`. Imputer hanya pengaman untuk file baru
yang punya sel kosong (dataset final tidak punya missing value). Preprocessing dan model
disimpan bersama dalam satu file `.joblib`.

**Model.** `GaussianNB()`, `DecisionTreeClassifier(min_samples_leaf=20)`,
`RandomForestClassifier(n_estimators=200, min_samples_leaf=5)`, `LogisticRegression(max_iter=1000)`,
semua dengan `random_state=42` jika ada. Batas `min_samples_leaf` dipakai agar Decision Tree dan
Random Forest tidak menghafal data train (akurasi train 100%). Tidak ada tuning hyperparameter.

**Parameter Naive Bayes.** `results/nb_params_80.csv` berisi prior kelas serta mean dan varians
(ddof=0) per kelas untuk **55 fitur** yang dilihat model, untuk contoh perhitungan manual:
12 fitur numerik dalam nilai asli (sebelum scaling) dan 43 fitur kategorikal yang dihitung sebagai
kolom one-hot bernilai 0/1 (misalnya `gender_M`, `code_module_AAA`). GaussianNB tidak terpengaruh
scaling, jadi hitungan manual dari file ini memberi prediksi yang sama dengan model
(`experiment.py` mengeceknya pada `test_20.csv`: cocok 100%).

## Keterbatasan

- Fitur aktivitas (klik VLE, hari aktif, nilai assessment) dihitung untuk **seluruh semester**.
  Jadi model ini mengklasifikasikan hasil akhir, **bukan** sistem peringatan dini di awal semester.
- Imputasi median `date_registration` (±45 baris) di Task 1 dilakukan sebelum split, sehingga ada
  kebocoran informasi dari data test ke data train, walaupun sangat kecil.
- Sebagian mahasiswa muncul di data train dan test pada modul/semester yang berbeda, karena split
  dilakukan per baris (per pendaftaran), bukan per mahasiswa. Pada split 80:20 ada 1.175 mahasiswa
  seperti ini (1.202 baris data test).
