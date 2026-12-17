# Register test case · 16 Desember 2026

Daftar ini merekam eksekusi akhir, termasuk variasi berparameter. Nama berbahasa Inggris mengikuti automation. ID keluarga mengacu ke [matriks](requirement-traceability.md). Klik nama kasus untuk membuka berkas implementasi. Setiap baris memiliki status automation PW (Playwright, Chromium) atau PY (Pytest).

Prasyarat **PW** adalah dua server lokal terisolasi dengan salinan 12 model dan hasil eksperimen. Data kecil mengambil 160 baris awal train_90 dan 120 baris awal test_10 kecuali dinyatakan lain. Nama file menunjukkan varian. missing menghapus region, unlabeled menghapus target, invalid memberi label asing, single memakai satu kelas, new_region menambah kategori asing dan one memakai satu baris. Periksa output valid dengan menghitung label, mencocokkan kolom input, preview maksimal 100, memeriksa gambar dan menghitung ulang metrik CSV.

Prasyarat **PY** adalah environment QA aktif, file sumber utuh, dan direktori sementara terpisah untuk operasi tulis. DATA03–04 memerlukan ZIP UCI. MODEL01 dan METRIC02–04 memakai satu eksekusi eksperimen untuk menghindari training berulang. [Panduan](README.md) memuat perintah, [defect](defect-report.md) memuat bukti kegagalan.


## Dashboard

|ID|Test scenario dan kode|Prioritas / tipe|Prasyarat dan data|Langkah|Ekspektasi|Aktual|Status|Automation|
|---|---|---|---|---|---|---|---|---|
|DASH01-01|[`DASH01 compare all metrics and best badge with the experiment`](../e2e/tests/dashboard.spec.ts)|P0 Konsistensi|PW · 12 eksperimen|Cocokkan tabel dan badge dengan CSV|12 kombinasi, 4 metrik, label dan satu pemenang tepat|Seluruh nilai cocok, DT 90:10|Passed|PW Automated|
|DASH02-01|[`DASH02 load the original chart and open it in a new tab`](../e2e/tests/dashboard.spec.ts)|P1 Grafik|PW · comparison.png|Buka grafik di tab baru dan cek byte|PNG asli dapat dimuat|Byte identik dan gambar terbaca|Passed|PW Automated|
|DASH03-01|[`DASH03 navigate all pages at width 1280`](../e2e/tests/dashboard.spec.ts)|P2 Navigasi|PW · Viewport pada judul|Buka Training, Testing lalu Beranda|Judul dan menu aktif benar, tanpa overflow halaman|Semua perpindahan benar|Passed|PW Automated|
|DASH03-02|[`DASH03 navigate all pages at width 390`](../e2e/tests/dashboard.spec.ts)|P2 Navigasi|PW · Viewport pada judul|Buka Training, Testing lalu Beranda|Judul dan menu aktif benar, tanpa overflow halaman|Semua perpindahan benar|Passed|PW Automated|

## Testing

|ID|Test scenario dan kode|Prioritas / tipe|Prasyarat dan data|Langkah|Ekspektasi|Aktual|Status|Automation|
|---|---|---|---|---|---|---|---|---|
|TST01-01|[`TST01 predict and export test_qa.csv`](../e2e/tests/testing.spec.ts)|P0 Positif dan batas|PW · DT 90, varian pada judul|Pilih model, uji, bandingkan input, preview dan CSV|Jumlah dan label valid, metrik hanya untuk input berlabel|CSV sesuai input dan metrik sesuai ketersediaan target|Passed|PW Automated|
|TST01-02|[`TST01 predict and export test_qa.xlsx`](../e2e/tests/testing.spec.ts)|P0 Positif dan batas|PW · DT 90, varian pada judul|Pilih model, uji, bandingkan input, preview dan CSV|Jumlah dan label valid, metrik hanya untuk input berlabel|CSV sesuai input dan metrik sesuai ketersediaan target|Passed|PW Automated|
|TST01-03|[`TST01 predict and export test_qa.xls`](../e2e/tests/testing.spec.ts)|P0 Positif dan batas|PW · DT 90, varian pada judul|Pilih model, uji, bandingkan input, preview dan CSV|Jumlah dan label valid, metrik hanya untuk input berlabel|CSV sesuai input dan metrik sesuai ketersediaan target|Passed|PW Automated|
|TST01-04|[`TST01 predict and export unlabeled.csv`](../e2e/tests/testing.spec.ts)|P0 Positif dan batas|PW · DT 90, varian pada judul|Pilih model, uji, bandingkan input, preview dan CSV|Jumlah dan label valid, metrik hanya untuk input berlabel|CSV sesuai input dan metrik sesuai ketersediaan target|Passed|PW Automated|
|TST01-05|[`TST01 predict and export new_region.csv`](../e2e/tests/testing.spec.ts)|P0 Positif dan batas|PW · DT 90, varian pada judul|Pilih model, uji, bandingkan input, preview dan CSV|Jumlah dan label valid, metrik hanya untuk input berlabel|CSV sesuai input dan metrik sesuai ketersediaan target|Passed|PW Automated|
|TST01-06|[`TST01 predict and export one.csv`](../e2e/tests/testing.spec.ts)|P0 Positif dan batas|PW · DT 90, varian pada judul|Pilih model, uji, bandingkan input, preview dan CSV|Jumlah dan label valid, metrik hanya untuk input berlabel|CSV sesuai input dan metrik sesuai ketersediaan target|Passed|PW Automated|
|TST02-01|[`TST02 reproduce the published decision tree on all held-out rows`](../e2e/tests/testing.spec.ts)|P0 Reproduksi|PW · test_10.csv lengkap|Muat dt_90 dan hitung ulang dari CSV|3.260 prediksi dan metrik sesuai dashboard|0,9242 / 0,9017 / 0,9422|Passed|PW Automated|
|TST03-01|[`TST03 reject missing features`](../e2e/tests/testing.spec.ts)|P0 Negatif|PW · Tanpa region|Kirim ke dt_90|Tolak dan sebut region|Pesan benar tanpa hasil|Passed|PW Automated|
|TST04-01|[`TST04 reject invalid labels and preserve the last valid export`](../e2e/tests/testing.spec.ts)|P0 Regresi|PW · 120 valid lalu satu Invalid|Kirim keduanya ke dt_90, unduh ulang URL awal|Hanya error, unduhan pertama utuh|BUG-001, sukses dan error, 16.083 menjadi 469 byte|Failed|PW Automated|
|TST05-01|[`TST05 keep valid exports distinct across browser sessions`](../e2e/tests/testing.spec.ts)|P0 Isolasi|PW · A 120 baris, B satu baris|Uji A lalu B dengan model sama, unduh dari A|A memperoleh 120 baris|BUG-002, A memperoleh satu baris|Failed|PW Automated|

## Training

|ID|Test scenario dan kode|Prioritas / tipe|Prasyarat dan data|Langkah|Ekspektasi|Aktual|Status|Automation|
|---|---|---|---|---|---|---|---|---|
|TRN01-01|[`TRN01 train and reload dt with csv`](../e2e/tests/training.spec.ts)|P0 E2E positif|PW · 160 train dan 120 test|Pilih model, latih, unduh, muat model baru lalu uji dan unduh|Joblib ada, semua baris dan metrik kedua fase konsisten|160 dan 120 prediksi, preview masing-masing 100|Passed|PW Automated|
|TRN01-02|[`TRN01 train and reload nb with csv`](../e2e/tests/training.spec.ts)|P0 E2E positif|PW · 160 train dan 120 test|Pilih model, latih, unduh, muat model baru lalu uji dan unduh|Joblib ada, semua baris dan metrik kedua fase konsisten|160 dan 120 prediksi, preview masing-masing 100|Passed|PW Automated|
|TRN01-03|[`TRN01 train and reload rf with csv`](../e2e/tests/training.spec.ts)|P0 E2E positif|PW · 160 train dan 120 test|Pilih model, latih, unduh, muat model baru lalu uji dan unduh|Joblib ada, semua baris dan metrik kedua fase konsisten|160 dan 120 prediksi, preview masing-masing 100|Passed|PW Automated|
|TRN01-04|[`TRN01 train and reload lr with csv`](../e2e/tests/training.spec.ts)|P0 E2E positif|PW · 160 train dan 120 test|Pilih model, latih, unduh, muat model baru lalu uji dan unduh|Joblib ada, semua baris dan metrik kedua fase konsisten|160 dan 120 prediksi, preview masing-masing 100|Passed|PW Automated|
|TRN01-05|[`TRN01 train and reload dt with xlsx`](../e2e/tests/training.spec.ts)|P0 E2E positif|PW · 160 train dan 120 test|Pilih model, latih, unduh, muat model baru lalu uji dan unduh|Joblib ada, semua baris dan metrik kedua fase konsisten|160 dan 120 prediksi, preview masing-masing 100|Passed|PW Automated|
|TRN01-06|[`TRN01 train and reload dt with xls`](../e2e/tests/training.spec.ts)|P0 E2E positif|PW · 160 train dan 120 test|Pilih model, latih, unduh, muat model baru lalu uji dan unduh|Joblib ada, semua baris dan metrik kedua fase konsisten|160 dan 120 prediksi, preview masing-masing 100|Passed|PW Automated|
|TRN02-01|[`TRN02 reject missing.csv before saving a model`](../e2e/tests/training.spec.ts)|P0 Negatif|PW · LR dan file pada judul|Unggah input tidak valid dan periksa daftar model|Pesan sesuai sebab, tidak ada hasil tambahan|Error sesuai input, 12 model tetap|Passed|PW Automated|
|TRN02-02|[`TRN02 reject unlabeled.csv before saving a model`](../e2e/tests/training.spec.ts)|P0 Negatif|PW · LR dan file pada judul|Unggah input tidak valid dan periksa daftar model|Pesan sesuai sebab, tidak ada hasil tambahan|Error sesuai input, 12 model tetap|Passed|PW Automated|
|TRN02-03|[`TRN02 reject invalid.csv before saving a model`](../e2e/tests/training.spec.ts)|P0 Negatif|PW · LR dan file pada judul|Unggah input tidak valid dan periksa daftar model|Pesan sesuai sebab, tidak ada hasil tambahan|Error sesuai input, 12 model tetap|Passed|PW Automated|
|TRN02-04|[`TRN02 reject single.csv before saving a model`](../e2e/tests/training.spec.ts)|P0 Negatif|PW · LR dan file pada judul|Unggah input tidak valid dan periksa daftar model|Pesan sesuai sebab, tidak ada hasil tambahan|Error sesuai input, 12 model tetap|Passed|PW Automated|
|TRN03-01|[`TRN03 reject a fully nonnumeric column before saving a model`](../e2e/tests/training.spec.ts)|P1 Negatif|PW · total_clicks=oops pada 160 baris|Latih DT kemudian periksa hasil dan folder model|Tolak input, tanpa penyimpanan|BUG-003, tersimpan dt_numeric.joblib|Failed|PW Automated|
|TRN04-01|[`TRN04 impute missing categorical values`](../e2e/tests/training.spec.ts)|P1 Batas|PW · 160 region kosong|Latih DT dan baca CSV|Imputasi berjalan, CSV dan metrik konsisten|160 prediksi valid|Passed|PW Automated|

## Upload

|ID|Test scenario dan kode|Prioritas / tipe|Prasyarat dan data|Langkah|Ekspektasi|Aktual|Status|Automation|
|---|---|---|---|---|---|---|---|---|
|UP01-01|[`UP01 require a file on train`](../e2e/tests/upload.spec.ts)|P0 Mandatory|PW · Tanpa file|Klik submit|validity.valueMissing benar, tanpa hasil|Submit dicegah|Passed|PW Automated|
|UP02-01|[`UP02 reject wrong.txt on train`](../e2e/tests/upload.spec.ts)|P1 Negatif|PW · File pada judul|Pilih file lalu submit|Ekstensi atau isi ditolak tanpa unduhan|Validasi sesuai penyebab|Passed|PW Automated|
|UP02-02|[`UP02 reject empty.csv on train`](../e2e/tests/upload.spec.ts)|P1 Negatif|PW · File pada judul|Pilih file lalu submit|Ekstensi atau isi ditolak tanpa unduhan|Validasi sesuai penyebab|Passed|PW Automated|
|UP02-03|[`UP02 reject broken.xlsx on train`](../e2e/tests/upload.spec.ts)|P1 Negatif|PW · File pada judul|Pilih file lalu submit|Ekstensi atau isi ditolak tanpa unduhan|Validasi sesuai penyebab|Passed|PW Automated|
|UP01-02|[`UP01 require a file on test`](../e2e/tests/upload.spec.ts)|P0 Mandatory|PW · Tanpa file|Klik submit|validity.valueMissing benar, tanpa hasil|Submit dicegah|Passed|PW Automated|
|UP02-04|[`UP02 reject wrong.txt on test`](../e2e/tests/upload.spec.ts)|P1 Negatif|PW · File pada judul|Pilih file lalu submit|Ekstensi atau isi ditolak tanpa unduhan|Validasi sesuai penyebab|Passed|PW Automated|
|UP02-05|[`UP02 reject empty.csv on test`](../e2e/tests/upload.spec.ts)|P1 Negatif|PW · File pada judul|Pilih file lalu submit|Ekstensi atau isi ditolak tanpa unduhan|Validasi sesuai penyebab|Passed|PW Automated|
|UP02-06|[`UP02 reject broken.xlsx on test`](../e2e/tests/upload.spec.ts)|P1 Negatif|PW · File pada judul|Pilih file lalu submit|Ekstensi atau isi ditolak tanpa unduhan|Validasi sesuai penyebab|Passed|PW Automated|
|UP03-01|[`UP03 disable the train button during submission`](../e2e/tests/upload.spec.ts)|P1 Interaksi|PW · CSV valid|Pantau perubahan tombol saat POST|Disabled dan teks sibuk lalu aktif kembali|Kedua status terekam|Passed|PW Automated|
|UP03-02|[`UP03 disable the test button during submission`](../e2e/tests/upload.spec.ts)|P1 Interaksi|PW · CSV valid|Pantau perubahan tombol saat POST|Disabled dan teks sibuk lalu aktif kembali|Kedua status terekam|Passed|PW Automated|

## Dataset

|ID|Test scenario dan kode|Prioritas / tipe|Prasyarat dan data|Langkah|Ekspektasi|Aktual|Status|Automation|
|---|---|---|---|---|---|---|---|---|
|DATA01-01|[`test_data01_schema_and_domains`](../tests/test_dataset.py)|P0 Struktur|PY · Dataset final|Hitung fitur, cek tipe dan domain|22 kolom dengan 19 fitur, 32.593 baris, domain sah|Seluruh pemeriksaan cocok|Passed|PY Automated|
|DATA02-01|[`test_data02_integrity_and_class_balance`](../tests/test_dataset.py)|P0 Integritas|PY · Dataset final|Periksa null, kunci dan frekuensi label|Tanpa null dan duplikat, distribusi sesuai|28.785 ID, 15.385 Lulus, 17.208 Tidak Lulus|Passed|PY Automated|
|DATA03-01|[`test_data03_rebuild_from_seven_uci_tables`](../tests/test_dataset.py)|P0 Rekonsiliasi|PY · ZIP UCI|Verifikasi hash, bangun ulang tujuh tabel, cocokkan setiap nilai|Identitas, label dan dataset utuh|Identik, 45 tanggal kosong, median -57|Passed|PY Automated|
|DATA04-01|[`test_data04_independent_feature_and_timing_audit`](../tests/test_dataset.py)|P0 Agregasi|PY · Tabel nilai UCI dan dataset final|Hitung ulang nilai, jumlah assessment dan klik per hari|Agregat sesuai, lacak waktu dan ujian|Sesuai, 4.959 pendaftaran memiliki nilai ujian|Passed|PY Automated|

## Metrik

|ID|Test scenario dan kode|Prioritas / tipe|Prasyarat dan data|Langkah|Ekspektasi|Aktual|Status|Automation|
|---|---|---|---|---|---|---|---|---|
|METRIC01-01|[`test_metric01_independent_counts_and_zero_division[1100011-1001111]`](../tests/test_metrics.py)|P0 Batas|PY · Bit aktual-prediksi, 1=Lulus|Hitung TP FN FP TN lalu cek program|Accuracy, precision, recall, matriks, pembagi nol benar|Semua nilai sesuai|Passed|PY Automated|
|METRIC01-02|[`test_metric01_independent_counts_and_zero_division[1110-0000]`](../tests/test_metrics.py)|P0 Batas|PY · Bit aktual-prediksi, 1=Lulus|Hitung TP FN FP TN lalu cek program|Accuracy, precision, recall, matriks, pembagi nol benar|Semua nilai sesuai|Passed|PY Automated|
|METRIC01-03|[`test_metric01_independent_counts_and_zero_division[000-111]`](../tests/test_metrics.py)|P0 Batas|PY · Bit aktual-prediksi, 1=Lulus|Hitung TP FN FP TN lalu cek program|Accuracy, precision, recall, matriks, pembagi nol benar|Semua nilai sesuai|Passed|PY Automated|
|METRIC01-04|[`test_metric01_independent_counts_and_zero_division[000-000]`](../tests/test_metrics.py)|P0 Batas|PY · Bit aktual-prediksi, 1=Lulus|Hitung TP FN FP TN lalu cek program|Accuracy, precision, recall, matriks, pembagi nol benar|Semua nilai sesuai|Passed|PY Automated|
|METRIC02-01|[`test_metric02_all_experiment_values_and_ranking`](../tests/test_metrics.py)|P0 Reproduksi|PY · Dua tabel eksperimen|Bandingkan kunci, pemenang dan nilai|12 baris dan metrik sama persis|REP-01, pemenang sama tetapi 3 baris RF berbeda|Failed|PY Automated|
|METRIC03-01|[`test_metric03_saved_models_match_published_results`](../tests/test_metrics.py)|P0 Arsip|PY · 12 Joblib asli|Hitung metrik dari prediksi arsip|Sesuai tabel sampai 4 desimal|Seluruh 12 cocok|Passed|PY Automated|
|METRIC04-01|[`test_metric04_fresh_output_matches_independent_values`](../tests/test_metrics.py)|P0 Latih ulang|PY · 12 Joblib baru|Hitung metrik dari prediksi lokal|Sesuai tabel lokal dan ranking|Seluruh 12 cocok|Passed|PY Automated|

## Model

|ID|Test scenario dan kode|Prioritas / tipe|Prasyarat dan data|Langkah|Ekspektasi|Aktual|Status|Automation|
|---|---|---|---|---|---|---|---|---|
|MODEL01-01|[`test_model01_fit_reload_and_replay[nb_75]`](../tests/test_models.py)|P0 Reproduksi|PY · Kombinasi pada judul|Fit, reload, bandingkan fitur dan prediksi dengan arsip|55 fitur, dua kelas dan semua label sama|Seluruh prediksi train dan test identik|Passed|PY Automated|
|MODEL01-02|[`test_model01_fit_reload_and_replay[dt_75]`](../tests/test_models.py)|P0 Reproduksi|PY · Kombinasi pada judul|Fit, reload, bandingkan fitur dan prediksi dengan arsip|55 fitur, dua kelas dan semua label sama|Seluruh prediksi train dan test identik|Passed|PY Automated|
|MODEL01-03|[`test_model01_fit_reload_and_replay[rf_75]`](../tests/test_models.py)|P0 Reproduksi|PY · Kombinasi pada judul|Fit, reload, bandingkan fitur dan prediksi dengan arsip|55 fitur, dua kelas dan semua label sama|REP-01, prediksi berbeda train/test 57/25|Failed|PY Automated|
|MODEL01-04|[`test_model01_fit_reload_and_replay[lr_75]`](../tests/test_models.py)|P0 Reproduksi|PY · Kombinasi pada judul|Fit, reload, bandingkan fitur dan prediksi dengan arsip|55 fitur, dua kelas dan semua label sama|Seluruh prediksi train dan test identik|Passed|PY Automated|
|MODEL01-05|[`test_model01_fit_reload_and_replay[nb_80]`](../tests/test_models.py)|P0 Reproduksi|PY · Kombinasi pada judul|Fit, reload, bandingkan fitur dan prediksi dengan arsip|55 fitur, dua kelas dan semua label sama|Seluruh prediksi train dan test identik|Passed|PY Automated|
|MODEL01-06|[`test_model01_fit_reload_and_replay[dt_80]`](../tests/test_models.py)|P0 Reproduksi|PY · Kombinasi pada judul|Fit, reload, bandingkan fitur dan prediksi dengan arsip|55 fitur, dua kelas dan semua label sama|Seluruh prediksi train dan test identik|Passed|PY Automated|
|MODEL01-07|[`test_model01_fit_reload_and_replay[rf_80]`](../tests/test_models.py)|P0 Reproduksi|PY · Kombinasi pada judul|Fit, reload, bandingkan fitur dan prediksi dengan arsip|55 fitur, dua kelas dan semua label sama|REP-01, prediksi berbeda train/test 59/19|Failed|PY Automated|
|MODEL01-08|[`test_model01_fit_reload_and_replay[lr_80]`](../tests/test_models.py)|P0 Reproduksi|PY · Kombinasi pada judul|Fit, reload, bandingkan fitur dan prediksi dengan arsip|55 fitur, dua kelas dan semua label sama|Seluruh prediksi train dan test identik|Passed|PY Automated|
|MODEL01-09|[`test_model01_fit_reload_and_replay[nb_90]`](../tests/test_models.py)|P0 Reproduksi|PY · Kombinasi pada judul|Fit, reload, bandingkan fitur dan prediksi dengan arsip|55 fitur, dua kelas dan semua label sama|Seluruh prediksi train dan test identik|Passed|PY Automated|
|MODEL01-10|[`test_model01_fit_reload_and_replay[dt_90]`](../tests/test_models.py)|P0 Reproduksi|PY · Kombinasi pada judul|Fit, reload, bandingkan fitur dan prediksi dengan arsip|55 fitur, dua kelas dan semua label sama|Seluruh prediksi train dan test identik|Passed|PY Automated|
|MODEL01-11|[`test_model01_fit_reload_and_replay[rf_90]`](../tests/test_models.py)|P0 Reproduksi|PY · Kombinasi pada judul|Fit, reload, bandingkan fitur dan prediksi dengan arsip|55 fitur, dua kelas dan semua label sama|REP-01, prediksi berbeda train/test 70/17|Failed|PY Automated|
|MODEL01-12|[`test_model01_fit_reload_and_replay[lr_90]`](../tests/test_models.py)|P0 Reproduksi|PY · Kombinasi pada judul|Fit, reload, bandingkan fitur dan prediksi dengan arsip|55 fitur, dua kelas dan semua label sama|Seluruh prediksi train dan test identik|Passed|PY Automated|
|MODEL02-01|[`test_model02_manual_nb_all_predictions`](../tests/test_models.py)|P1 Manual NB|PY · nb_params_80 dan test_20|Bandingkan parameter dan perhitungan log likelihood|110 parameter kelas-fitur dan prediksi cocok|6.519 dari 6.519 cocok|Passed|PY Automated|

## CLI

|ID|Test scenario dan kode|Prioritas / tipe|Prasyarat dan data|Langkah|Ekspektasi|Aktual|Status|Automation|
|---|---|---|---|---|---|---|---|---|
|MODEL03-01|[`test_model03_cli_round_trip`](../tests/test_models.py)|P0 E2E|PY · DT, 120 baris per fase|Jalankan train.py dan test.py lalu cek ekspor|Joblib, kelas, accuracy dan PNG benar|Kedua fase konsisten|Passed|PY Automated|
|MODEL04-01|[`test_model04_invalid_model_and_missing_file`](../tests/test_models.py)|P1 Negatif|PY · Nama algoritma asing dan model absen|Panggil factory lalu CLI|Error terkontrol tanpa output|Ditolak tanpa output|Passed|PY Automated|
|MODEL05-01|[`test_model05_cli_does_not_publish_invalid_output`](../tests/test_models.py)|P1 Negatif|PY · DT 90 dan satu label asing|Jalankan test.py lalu periksa folder output|Status gagal tanpa CSV|BUG-006, proses gagal namun CSV terbit|Failed|PY Automated|

## Preprocessing

|ID|Test scenario dan kode|Prioritas / tipe|Prasyarat dan data|Langkah|Ekspektasi|Aktual|Status|Automation|
|---|---|---|---|---|---|---|---|---|
|PREP01-01|[`test_prep01_labels_and_feature_exclusion`](../tests/test_preprocessing.py)|P0 Metamorfik|PY · Dataset final dan label asing|Ubah target, periode dan ID lalu bandingkan X|Fitur tidak berubah, label asing ditolak|19 fitur stabil|Passed|PY Automated|
|PREP02-01|[`test_prep02_train_only_transform_and_unknowns`](../tests/test_preprocessing.py)|P0 Transformasi|PY · 80:20 dengan null dan region baru|Fit train, cek statistik lalu transform dua baris test|Median, mean, varians dari train, kategori asing aman|56 fitur dengan tambahan region_Unknown|Passed|PY Automated|

## Splitting

|ID|Test scenario dan kode|Prioritas / tipe|Prasyarat dan data|Langkah|Ekspektasi|Aktual|Status|Automation|
|---|---|---|---|---|---|---|---|---|
|SPLIT01-01|[`test_split01_partition_and_stratification[75]`](../tests/test_splitting.py)|P0 Partisi|PY · Rasio pada judul|Gabungkan dan cocokkan nilai per kunci serta proporsi kelas|Semua baris utuh, irisan pendaftaran nol, deviasi ≤1 baris per kelas|Terpenuhi, rincian overlap pada evaluasi|Passed|PY Automated|
|SPLIT01-02|[`test_split01_partition_and_stratification[80]`](../tests/test_splitting.py)|P0 Partisi|PY · Rasio pada judul|Gabungkan dan cocokkan nilai per kunci serta proporsi kelas|Semua baris utuh, irisan pendaftaran nol, deviasi ≤1 baris per kelas|Terpenuhi, rincian overlap pada evaluasi|Passed|PY Automated|
|SPLIT01-03|[`test_split01_partition_and_stratification[90]`](../tests/test_splitting.py)|P0 Partisi|PY · Rasio pada judul|Gabungkan dan cocokkan nilai per kunci serta proporsi kelas|Semua baris utuh, irisan pendaftaran nol, deviasi ≤1 baris per kelas|Terpenuhi, rincian overlap pada evaluasi|Passed|PY Automated|
|SPLIT02-01|[`test_split02_replay_seeded_script`](../tests/test_splitting.py)|P0 Reproduksi|PY · Data final, seed 42|Jalankan split.py di folder sementara|Keenam file identik termasuk urutan|Enam tabel sama persis|Passed|PY Automated|

## Backend

|ID|Test scenario dan kode|Prioritas / tipe|Prasyarat dan data|Langkah|Ekspektasi|Aktual|Status|Automation|
|---|---|---|---|---|---|---|---|---|
|WEB01-01|[`test_web01_empty_state_and_missing_download`](../tests/test_webapp.py)|P1 Negatif|PY · Direktori kosong|Buka halaman dan dua file absen|Peringatan kosong dan 404|Respons sesuai|Passed|PY Automated|
|WEB02-01|[`test_web02_invalid_choice_and_missing_file[/train-model]`](../tests/test_webapp.py)|P1 Negatif|PY · Pilihan invalid, lalu file absen|POST dua kali ke route pada judul|Tolak keduanya|Kedua pesan validasi tepat|Passed|PY Automated|
|WEB02-02|[`test_web02_invalid_choice_and_missing_file[/test-model_file]`](../tests/test_webapp.py)|P1 Negatif|PY · Pilihan invalid, lalu file absen|POST dua kali ke route pada judul|Tolak keduanya|Kedua pesan validasi tepat|Passed|PY Automated|
|WEB03-01|[`test_web03_request_limit`](../tests/test_webapp.py)|P1 Batas|PY · 50 MiB ditambah multipart|POST training|HTTP 413 dan tak ada upload tertinggal|413 dan folder kosong|Passed|PY Automated|
|WEB04-01|[`test_web04_corrupt_local_model`](../tests/test_webapp.py)|P1 Negatif|PY · Joblib kosong|POST testing satu baris|Error terkontrol di bawah 500|BUG-004, HTTP 500 EOFError|Failed|PY Automated|
|WEB05-01|[`test_web05_protect_existing_experiment`](../tests/test_webapp.py)|P0 Isolasi|PY · Salinan dt_80 dan unrelated_80.csv|Latih 120 baris lalu bandingkan byte arsip|Model asli terjaga|BUG-005, byte model berubah|Failed|PY Automated|
|WEB06-01|[`test_web06_full_matrix_and_preview`](../tests/test_webapp.py)|P0 Integrasi|PY · DT 90 dan test_10|Bandingkan ekspor dengan input, hitung empat sel dan render matriks pembanding|Isi CSV utuh, matriks dan 100 preview sesuai|PNG cocok untuk 1450, 89, 158, 1563|Passed|PY Automated|
