# Kontribusi untuk poster dan presentasi

## Tabel pekerjaan anggota sesuai Tabel 1 dosen

|NPM|Nama|Pekerjaan|Rincian Pekerjaan|
|---|---|---|---|
|240621011|Zhanpar Isman Andria|Quality Assurance & Machine Learning Evaluator|Analisis requirement, eksplorasi, desain dan keterlacakan 76 kasus. Otomasi 36 kasus Chromium dan 40 kasus Python, investigasi enam defect aplikasi serta selisih Random Forest.|
|240621011|Zhanpar Isman Andria|Validasi data dan evaluasi model|Rekonsiliasi tujuh tabel UCI, identitas pendaftaran, tiga rasio dan seed. Analisis 12 kombinasi, hitung ulang metrik, tinjau dampak fitur sepanjang semester dan pemilihan model.|
|240621011|Zhanpar Isman Andria|Pelaporan|Laporan HTML, screenshot, bukti kegagalan, evaluasi ML, rekomendasi dan ringkasan untuk demo.|

Tabel ini mendeskripsikan pekerjaan QA dalam branch. Dataset, preprocessing, classifier, hasil eksperimen asli dan GUI dibuat anggota lain. Pengerjaan QA memakai bantuan Codex untuk menyusun serta menjalankan pengujian dan menulis dokumentasi. Tinjau bukti, jelaskan dengan pemahaman sendiri dan ikuti ketentuan pengungkapan bantuan dari dosen.

## Teks siap pakai untuk poster

**Validasi kualitas dan evaluasi model**

Tujuh tabel OULAD direkonstruksi menjadi 32.593 pendaftaran dengan 19 fitur input. Seluruh pendaftaran digunakan pada setiap rasio tanpa irisan pendaftaran antara training dan testing. Dari 12 eksperimen, Decision Tree 90:10 memberi akurasi testing tertinggi 92,42% (3.013/3.260), precision 90,17%, recall 94,22% dan F1 92,15% untuk kelas Lulus. Model memanfaatkan aktivitas sepanjang semester sehingga hasil ini berlaku untuk klasifikasi akhir. Pengujian perangkat lunak mencatat 66 dari 76 kasus lulus. Sepuluh kegagalan mencakup enam cacat aplikasi dan satu perbedaan reproduksi Random Forest yang memicu empat pemeriksaan.

**Visual yang disarankan** — [matriks DT](../results/cm_test_dt_90.png), [grafik asli](../results/comparison.png) dan [hasil Testing](evidence/testing.png). Cantumkan sumber dataset dan keterangan bahwa F1 dihitung oleh QA.

## Isi slide dan catatan pembicara

### Slide 1 · Apa yang diverifikasi?

- 32.593 pendaftaran dari 28.785 mahasiswa, 7 tabel UCI, 19 fitur.
- Stratifikasi empat label asli, seed 42, tiga rasio. Satu kunci = mahasiswa × modul × periode.
- 36 pengujian Chromium melalui Playwright TypeScript, 40 pengujian Pytest. Folder sementara melindungi penelitian asli.

**Narasi.** “Saya memeriksa kebenaran proses dari sumber data sampai file hasil. Saya menggabungkan kembali setiap pasangan train dan test lalu mencocokkan seluruh nilai. Mahasiswa boleh muncul lagi pada mata kuliah lain. Di rasio 90:10 ada 657 ID yang muncul di kedua sisi, tetapi tidak ada satu pun pendaftaran yang sama.”

### Slide 2 · Contoh input sampai output Gaussian Naive Bayes

Gunakan baris data pertama [test_20.csv](../splits/test_20.csv). Tiga contoh inputnya adalah 420 klik, 3 assessment dan avg_score 80,6667. Buang target dan identitas dari X, pilih 19 fitur, ubah kategori menjadi 43 kolom indikator, gabung 12 numerik. Perhitungan manual memakai [parameter asli](../results/nb_params_80.csv), numerik pada skala asal dan log natural.

Untuk setiap fitur x dan kelas c, kontribusi log likelihood adalah **−½ ln(2πv) − (x − μ)²/(2v)** dengan v varians kelas. Jumlahkan 55 kontribusi dan log prior, lalu pilih skor terbesar.

|Kelas|Prior|μ dan v untuk avg_score|Kontribusi avg_score|Jumlah 55 kontribusi|Skor dengan log prior|
|---|---:|---|---:|---:|---:|
|Lulus|0,472041|78,560524 dan 121,839975|−3,338497|−70,448280|−71,198970|
|Tidak Lulus|0,527959|38,964514 dan 1.205,160430|−5,187633|−67,378195|−68,016932|

**Narasi.** “Nilai assessment yang tinggi sendiri mendukung Lulus, tetapi semua fitur ikut dihitung. Skor −68,016932 lebih besar, sehingga prediksi Tidak Lulus. Label aktual Fail dipetakan ke Tidak Lulus. Perhitungan manual dan model menghasilkan prediksi yang sama pada 6.519 baris. Kecocokan itu mengukur kesesuaian dua cara menghitung. Akurasi NB terhadap label sebenarnya di rasio ini 84,52%.”

### Slide 3 · Mengapa 92,42%?

Tampilkan [Beranda](evidence/dashboard.png) dan [hasil kelas](evidence/testing.png). Model dengan skor tertinggi adalah DT 90:10. Gunakan matriks dengan baris aktual dan kolom prediksi, urutan Lulus lalu Tidak Lulus.

| |Lulus|Tidak Lulus|
|---|---:|---:|
|Lulus|1.450|89|
|Tidak Lulus|158|1.563|

**Narasi.** “Saya menghitung ulang jumlah benar pada diagonal, yaitu 1.450 + 1.563. Dibagi 3.260 hasilnya 92,42%. Precision Lulus adalah 1.450/1.608 dan recall Lulus 1.450/1.539. Masih ada 158 kasus aktual Tidak Lulus yang diprediksi Lulus. Memilih skor maksimum dari 12 eksperimen dapat memberi estimasi optimistis. Hasilnya belum membuktikan kemampuan prediksi dini.”

### Slide 4 · Mengapa beberapa tes gagal?

- Playwright 33/36 dan Pytest 33/40. Pass rate keseluruhan 86,84%.
- Tunjukkan [BUG-001](evidence/bug-001.png) dan [bukti kegagalan](evidence/failures.txt). Input dengan target asing tetap menerbitkan CSV.
- Semua model tersimpan cocok dengan tabel. Setelah latih ulang, hanya RF yang memiliki perbedaan, masing-masing 25, 19 dan 17 label test.
- Mitigasi demo dengan workspace sementara, satu sesi dan ekspor berkas segera. Validasi sebelum publikasi serta identitas unik tiap proses merupakan prioritas perbaikan.

**Narasi.** “Pass rate menghitung banyaknya pemeriksaan software yang memenuhi ekspektasi. Accuracy menghitung kelas yang diprediksi dengan benar. Karena penyebutnya berbeda, kedua angka tidak bisa saling menggantikan.”

## Indeks implementasi QA

|Berkas|Class, fungsi atau tanggung jawab|
|---|---|
|[DashboardPage.ts](../e2e/pages/DashboardPage.ts)|DashboardPage.open, navigate, rows, chart|
|[ClassificationPage.ts](../e2e/pages/ClassificationPage.ts)|ClassificationPage.open, submit, reject dan locator bersama Training/Testing|
|[test.ts](../e2e/fixtures/test.ts), [serve.py](../e2e/helpers/serve.py)|Fixture server, dir, baseURL dan write_files, salinan terisolasi serta fixture Excel/CSV|
|[predictions.ts](../e2e/helpers/predictions.ts)|rows dan checkPredictions untuk unduhan, metrik, kolom, kelas dan preview|
|[dashboard](../e2e/tests/dashboard.spec.ts), [training](../e2e/tests/training.spec.ts), [testing](../e2e/tests/testing.spec.ts), [upload](../e2e/tests/upload.spec.ts)|Skenario DASH01–03, TRN01–04, TST01–05 dan UP01–03|
|[conftest.py](../tests/conftest.py), [evaluation.py](../tests/evaluation.py)|dataset, splits, labels, evaluation, evaluate, measure|
|[test_dataset.py](../tests/test_dataset.py), [test_preprocessing.py](../tests/test_preprocessing.py), [test_splitting.py](../tests/test_splitting.py)|DATA01–04, PREP01–02, SPLIT01–02 untuk kualitas sumber, transformasi, pembagian|
|[test_models.py](../tests/test_models.py), [test_metrics.py](../tests/test_metrics.py), [test_webapp.py](../tests/test_webapp.py)|MODEL01–05, METRIC01–04, WEB01–06, fixture client. Nama fungsi dan parameter individual ada di [register](test-scenarios.md)|
|[playwright.config.ts](../e2e/playwright.config.ts), [pytest.ini](../pytest.ini), requirements-qa.txt, e2e/package*.json dan tsconfig.json|Konfigurasi, dependency, isolasi, laporan|
|qa-docs dan evidence|Analisis, rencana, kasus, matriks requirement, defect, evaluasi, ringkasan, referensi dan materi presentasi|
