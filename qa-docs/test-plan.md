# Rencana dan catatan eksplorasi

Utamakan P0 (akurasi, kelas, integritas data dan model), kemudian P1 (penanganan kesalahan, interoperabilitas) dan P2 (kemudahan penggunaan). Unit observasi adalah pendaftaran (modul, periode, mahasiswa). Label positif adalah Lulus. Precision dan recall dihitung kembali dari jumlah kejadian. Uji metamorfik mengubah kolom terlarang tanpa mengubah fitur model. Uji batas mencakup 100 baris preview, 50 MiB request dan kelas tunggal.

- Pytest menjalankan kode asli, memeriksa seluruh CSV, merekonstruksi split dan data mentah, membandingkan prediksi setelah fit dan reload serta menjalankan CLI di direktori sementara. Pekerjaan berat diserialkan agar RF tidak berebut CPU.
- Playwright menjalankan Chromium dan Flask lokal per worker. Satu browser context per kasus. Data kecil berasal dari split terpisah dengan salinan yang dinamai khusus. Perubahan hanya dalam direktori sementara. Hindari berbagi output antar worker. Tidak ada mocking inferensi.
- Syarat selesai ialah seluruh skenario dieksekusi atau hambatan dicatat, setiap kegagalan diinvestigasi, artefak asli utuh, HTML dan ringkasan tersedia. Kegagalan produk tetap merah. Kesiapan demo memerlukan jalur valid bekerja dan mitigasi temuan terbuka.
- Uji valid semua algoritma, input invalid terpilih per jalur validasi, unduhan setelah request gagal, nama file bentrok, konsistensi CSV dengan tampilan dan pemilihan model. Parameterisasi dihitung per kombinasi yang benar-benar dijalankan. Eksplorasi tidak ditambahkan ke total automation.

## Eksplorasi lokal 16 Desember 2026

|Area|Langkah dan observasi|Bukti atau tindak lanjut|
|---|---|---|
|Beranda|Buka / di Chromium. Tampil 12 baris, navigasi ke Training dan Testing berhasil.|[Beranda](evidence/dashboard.png)|
|Training|Klik Latih tanpa file. Browser melaporkan valueMissing. POST 120 baris DT melalui Flask menerima CSV valid dan menolak label asing, header saja dan region hilang. Semua total_clicks berupa teks diterima dengan peringatan fitur diabaikan.|Uji data numerik dan model tersimpan|
|Testing|Pilih dt_90.joblib dan test_10.csv. Terlihat 0,9242 / 0,9017 / 0,9422. Percobaan terpisah dengan target asing menampilkan status kontradiktif.|[Testing](evidence/testing.png), uji validasi sebelum ekspor|
|Lingkungan|Port 5000 dipakai macOS. Salinan sementara berjalan pada port 5051.|Worker mengalokasikan port lokal sendiri|

Di luar cakupan ialah beban produksi, perubahan algoritma, model baru untuk deployment, dan pengujian browser lintas platform. Hasil eksternal lama tidak dicampur dengan eksekusi ini.
