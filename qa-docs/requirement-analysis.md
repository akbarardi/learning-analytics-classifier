# Dasar pengujian

Acuan utama ialah Deskripsi Tugas Artificial Intelligence Informatika Universitas Widyatama 2025–2026, halaman 1–3, dan kode kelompok pada commit `7766632`. Pengujian dilakukan di branch `feature/qa-automation`. Nomor REQ adalah penanda QA lokal.

|ID|Ketentuan dan interpretasi|Bukti yang diperlukan|
|---|---|---|
|01–05|Klasifikasi dari sumber terverifikasi, ≥5.000 instance, ≥10 atribut, semua data dipakai|Sumber UCI, tujuh tabel, rekonsiliasi pendaftaran, fitur model|
|06–08|Split 75:25, 80:20, 90:10|Identitas dan nilai setiap baris, stratifikasi empat kelas, seed 42|
|09–12|Preprocessing jika perlu, classifier, evaluasi accuracy/precision/recall dan prediksi kelas|Uji transformasi, 4 algoritma × 3 rasio, hitung independen|
|13–15|Input training, model, kelas dan akurasi training|Form dan CLI, file Joblib, CSV, metrik|
|16–17|Input testing, kelas dan akurasi test|Data berlabel untuk penilaian, CSV dan metrik. Tanpa label hanya prediksi|
|18–19|Grafik dan GUI opsional|Grafik eksperimen, matriks, navigasi|
|20–23|Petunjuk, eksekusi laptop standar, prediksi yang dikumpulkan, contoh perhitungan|Panduan QA, eksekusi lokal, ekspor, contoh hitung|
|24–27|Poster, presentasi, tabel pekerjaan anggota, pernyataan anti-plagiarisme|Tinjauan manual oleh kelompok, di luar penyebut automation|

Format pada Tabel 2 memakai kata “atau”. Cakupan aplikasi ialah CSV/XLS/XLSX. MAT dan TXT tidak menjadi syarat tambahan. Data sumber tetap utuh, keluaran prediksi menambah satu kolom. Ambang accuracy pada bagian penilaian tidak menjadi ambang kelulusan tes perangkat lunak. Dosen mengizinkan memilih hasil terbaik, namun keterbatasan seleksi harus dijelaskan saat presentasi.

Alur data ialah tujuh tabel → prepare_data → oulad_final → split → pipeline common → experiment atau CLI atau Flask. Dashboard membaca snapshot hasil eksperimen. Form training menulis model dan prediksi, sedangkan testing memuat model dan menulis prediksi. F1 dihitung oleh QA. Validasi integritas file gagal, batas data rusak dan isolasi pengguna merupakan kriteria kualitas tambahan QA.
