# Evaluasi independen klasifikasi OULAD

**Temuan utama.** Pada 12 kombinasi yang dinilai, Decision Tree 90:10 mencapai accuracy testing tertinggi, 92,42%. Sebanyak 3.013 dari 3.260 pendaftaran benar. Prediksi dari model arsip dan hasil latih ulang untuk kombinasi ini sama persis. Kesimpulan terbatas pada klasifikasi dengan aktivitas yang telah terkumpul sepanjang semester.

## Apa yang diverifikasi

Pada 16 Desember 2026, Pytest membangun ulang dataset dan split dari sumber, menjalankan experiment.py di folder sementara lalu membaca 12 model lama dan 12 model baru. Pemetaan label pembanding menggunakan keanggotaan Pass atau Distinction. Penghitung TP, FN, FP, TN di [evaluation.py](../tests/evaluation.py) memakai operasi boolean tanpa fungsi metrik Scikit-learn. Masing-masing model diuji pada train dan test yang sesuai. Perbandingan tampilan memakai empat angka desimal, perbandingan label dilakukan per baris tanpa toleransi. Tidak ada pencarian hiperparameter ataupun perubahan algoritma.

[Bukti per kombinasi](evidence/evaluation.csv) mencakup akurasi, precision, recall, F1, empat sel matriks, irisan ID, perbedaan prediksi, dan statistik RF. Awalan saved_ berarti model arsip. Kolom metrik tanpa awalan berarti latih ulang. Lihat juga [log eksperimen](evidence/experiment.log), [rekonsiliasi UCI](evidence/raw.json) dan [HTML lokal](../reports/ml-evaluation/index.html).

## Dataset dan split

Arsip UCI berisi 22 courses, 206 assessments, 173.912 studentAssessment, 32.593 studentInfo, 32.593 studentRegistration, 10.655.280 studentVle dan 6.364 vle. SHA-256 tercatat pada bukti. Tujuh tabel diproses kembali dengan program kelompok. Seluruh nilai pada 32.593 × 22 sel data hasil pemrosesan sama dengan CSV final, termasuk urutan. Pemeriksaan tambahan menghitung ulang jumlah assessment, rerata nilai dan rerata klik per hari. Identitas pendaftaran terdiri dari code_module, code_presentation dan id_student. Ada 28.785 ID, nol kunci duplikat, nol sel kosong setelah preprocessing dan 1.111 nilai imd_band berlabel Unknown.

Empat kelas terdiri dari Pass 12.361, Distinction 3.024, Fail 7.052, Withdrawn 10.156. Setelah mapping, 15.385 Lulus (47,20%) dan 17.208 Tidak Lulus (52,80%). Baseline kelas mayoritas 52,80%. Distribusi biner relatif seimbang. Skor tetap perlu dilihat per kelas karena Withdrawn dan Fail memiliki makna berbeda.

|Split|Train|Test|Irisan pendaftaran|ID di kedua sisi|Baris test terkait|Null tanggal train / test|
|---|---:|---:|---:|---:|---:|---:|
|75:25|24.444|8.149|0|1.384|1.425|31 / 14|
|80:20|26.074|6.519|0|1.175|1.202|33 / 12|
|90:10|29.333|3.260|0|657|661|41 / 4|

Ketiga gabungan sama dengan seluruh dataset. Stratifikasi label asli berbeda kurang dari atau sama dengan satu pendaftaran per kelas dari proporsi ideal. Pemutaran ulang split.py dengan seed 42 memberi urutan yang identik.

## Hasil arsip yang dihitung ulang

Seluruh angka dalam persen kecuali gap dalam poin persentase. Precision, recall dan F1 menggunakan kelas positif Lulus. Gap dihitung dari nilai penuh sebelum pembulatan. F1 ditambahkan oleh QA.

|Rasio|Model|Train|Test|Gap|Precision|Recall|F1|
|---|---|---:|---:|---:|---:|---:|---:|
|75:25|Naive Bayes|84,18|84,57|-0,39|84,26|82,79|83,52|
|75:25|Decision Tree|93,69|92,37|1,32|89,47|95,01|92,16|
|75:25|Random Forest|95,35|92,34|3,01|88,95|95,66|92,18|
|75:25|Logistic Regression|90,88|90,81|0,07|88,30|92,83|90,51|
|80:20|Naive Bayes|84,21|84,52|-0,32|83,97|83,07|83,52|
|80:20|Decision Tree|93,76|92,21|1,55|89,63|94,41|91,96|
|80:20|Random Forest|95,47|92,22|3,25|88,66|95,78|92,08|
|80:20|Logistic Regression|90,88|90,70|0,17|88,17|92,75|90,40|
|90:10|Naive Bayes|84,20|83,65|0,54|83,40|81,61|82,50|
|90:10|Decision Tree|93,80|92,42|1,37|90,17|94,22|92,15|
|90:10|Random Forest|95,52|92,02|3,49|88,55|95,45|91,87|
|90:10|Logistic Regression|90,89|90,06|0,83|87,76|91,75|89,71|

**Interpretasi.** DT memimpin pada 75:25 dan 90:10, RF pada 80:20 di arsip. Selisih di 80:20 hanya sekitar 0,02 poin pada nilai penuh. Setelah training lokal RF juga unggul tipis pada 75:25. LR berada sekitar 90–91% dan NB sekitar 84%. Seluruhnya melampaui baseline mayoritas. Tidak ada bukti cukup untuk menyimpulkan underfitting hanya dari rendahnya skor NB. Aktivitas, jumlah assessment dan nilai saling berkaitan sehingga asumsi independensi NB patut dikaji dengan kurva belajar bila diperlukan.

RF memiliki gap terbesar, sekitar 3,0–3,5 poin. Ini indikasi yang perlu dipantau, bukan bukti overfitting berat. DT 90:10 memiliki gap sekitar 1,37 poin. Perbedaan headline berdasarkan nilai empat desimal bisa sekitar 1,38 poin. Satu seed dan tiga test set yang saling berkaitan tidak memadai untuk menyatakan keunggulan signifikan. Gunakan validasi silang di dalam training untuk mengukur variasi sebelum evaluasi akhir pada data yang belum disentuh.

## Detail Decision Tree 90:10

|Aktual / prediksi|Lulus|Tidak Lulus|
|---|---:|---:|
|Lulus|1.450 (TP)|89 (FN)|
|Tidak Lulus|158 (FP)|1.563 (TN)|

- Accuracy = (1.450 + 1.563) / 3.260 = 92,4233%.
- Precision = 1.450 / (1.450 + 158) = 90,1741%.
- Recall = 1.450 / (1.450 + 89) = 94,2170%.
- F1 = 2 × 1.450 / (2 × 1.450 + 158 + 89) = 92,1513%.
- Dari 247 kesalahan, 158 mahasiswa yang sebenarnya tidak lulus diprediksi lulus. Jika fokusnya deteksi risiko, recall kelas Tidak Lulus adalah 1.563 / 1.721 = 90,82%. Recall Lulus tidak dapat langsung dipakai untuk mengukur kemampuan mendeteksi kegagalan.

[CSV hasil evaluasi](../reports/ml-evaluation/test_pred_dt_90.csv) memuat seluruh kolom asli dan prediksi. [Tampilan](evidence/testing.png) dan matriks WEB06 diperiksa terhadap label aktual. WEB06 menggunakan renderer program untuk memeriksa pengiriman gambar dari matriks yang dihitung QA. Tidak dilakukan OCR semua PNG.

## REP-01 · Investigasi Random Forest

|Rasio|Test arsip|Test lokal|Prediksi train berbeda|Prediksi test berbeda|Pohon dengan jumlah node berbeda dari 200|
|---|---:|---:|---:|---:|---:|
|75:25|92,34%|92,38%|57|25|49|
|80:20|92,22%|92,27%|59|19|53|
|90:10|92,02%|91,99%|70|17|60|

METRIC03 memverifikasi 12 model arsip terhadap tabel asli. METRIC04 memverifikasi 12 model baru terhadap tabel baru. Keduanya lulus. METRIC02 membandingkan kedua tabel secara ketat dan gagal, begitu pula tiga MODEL01 RF yang membandingkan prediksi. Sembilan kombinasi lain mereproduksi semua label.

Pada ketiga RF, parameter, seed 200 pohon dan hasil transformasi test sama (selisih maksimum nol). Struktur sebagian pohon berbeda. Metrik dan jumlah perbedaan pada [latih ulang pertama](evidence/first-replay.csv) identik dengan kolom yang sama pada [eksekusi akhir](evidence/evaluation.csv). Keputusan teratas tetap DT 90:10. Belum ada bukti tentang penyebab tingkat lingkungan atau riwayat pelatihan. Minta catatan environment pembuat model, versi NumPy/SciPy, platform dan hash data sebelum menyimpulkan penyebab. Simpan manifest tersebut bersama artefak berikutnya. Jangan menimpa arsip untuk menghilangkan selisih.

## Keterbatasan

1. **ML-01 · Imputasi sebelum split.** Ada 45 tanggal registrasi kosong. Median global dan ketiga median training sama-sama -57 hari. Menggunakan median training pada pembagian ini menghasilkan nol nilai berbeda. Tetap tempatkan kalkulasi median hanya pada training untuk eksperimen mendatang. PREP02 membuktikan imputer dan scaler pipeline mengikuti training, sedangkan risiko tadi muncul lebih awal di prepare_data.py.
2. **ML-02 · Generalisasi per mahasiswa.** Split acak dilakukan per pendaftaran. Pada DT 90:10, accuracy untuk ID yang sudah pernah muncul 91,68% dan untuk ID baru 92,61%. Angka ini tidak menunjukkan keuntungan jelas pada kelompok ID berulang. Kelompok dapat berbeda komposisinya. Gunakan pemisahan berdasarkan ID jika populasi tujuan mahasiswa baru. Untuk semester mendatang, pertimbangkan holdout kronologis. Walaupun code_presentation dikeluarkan, 22 jumlah materi VLE yang berbeda dapat menandai 22 penawaran modul pada dataset ini.
3. **ML-03 · Ketersediaan fitur saat prediksi.** final_result dan id_student tidak masuk X, date_unregistration dibuang. Namun, rata-rata nilai dan jumlah assessment menghimpun seluruh periode, termasuk 4.959 record nilai Exam milik 4.959 pendaftaran. Sebanyak 102.861 pengumpulan terjadi setelah hari ke-90. Aktivitas VLE juga tanpa cutoff. Ini risiko kebocoran waktu untuk peringatan dini. Untuk tujuan itu tetapkan hari prediksi, bangun ulang agregat hingga hari tersebut, keluarkan nilai ujian akhir yang belum tersedia, lalu validasi terpisah. Tanpa Withdrawn, accuracy DT 90:10 pada subset test tersisa 89,97%. Perhitungan ini hanya analisis subkelompok, seluruh data tetap digunakan dalam eksperimen utama.
4. **ML-04 · Pemilihan berdasarkan test set.** idxmax atas 12 test accuracy dibulatkan memilih hasil tertinggi untuk kebutuhan tugas. Ini berpotensi optimistis sebagai estimasi kinerja masa depan. Tidak ada tuning baru oleh QA. Untuk klaim generalisasi gunakan validasi internal untuk pemilihan, lalu satu holdout baru untuk evaluasi final. Jangan menyebut test set sekarang sebagai data validasi independen yang belum pernah dilihat.

Semua rekomendasi metodologi adalah usulan. Model, split dan transformasi aktual tetap utuh. Lihat [referensi](references.md).
