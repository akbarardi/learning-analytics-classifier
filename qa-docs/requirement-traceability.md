# Matriks keterlacakan

Acuan [REQ](requirement-analysis.md). Kode di bawah menunjuk keluarga kasus dalam [register](test-scenarios.md). Sufiks -01, -02 dan seterusnya menunjukkan variasi terpisah dalam suatu keluarga. Kegagalan pada syarat mutu tambahan tidak otomatis berarti pelanggaran Tabel 2 dosen.

|REQ|Cakupan|Kasus|Hasil dan batasan|
|---|---|---|---|
|01–02|Sumber dan klasifikasi|DATA02–04, PREP01|UCI dan label terverifikasi. Cantumkan atribusi|
|03–05|Ukuran, tipe, identitas, semua baris|DATA01–04, SPLIT01|32.593 pendaftaran dan 19 fitur. Tujuh tabel direkonsiliasi|
|06, 07, 08|75:25, 80:20, 90:10|SPLIT01-01, -02, -03 dan SPLIT02|Seluruh pasangan dapat direproduksi|
|09|Preprocessing|PREP01–02, DATA03–04, TRN04, TST01|Transformasi konsisten. Lihat ML-01 hingga ML-03|
|10|Klasifikasi, fit dan reload|MODEL01–04, TRN01|Semua model berfungsi. RF berbeda saat dilatih ulang (REP-01)|
|11|Metrik|METRIC01–04, WEB06, DASH01, TST02|Angka publikasi cocok dengan arsip. Perbandingan lintas training gagal pada RF|
|12|Kelas dan jumlah prediksi|MODEL01, MODEL03, TRN01, TST01–02|CSV berlabel dan tanpa target tersedia|
|13–15|Input training, model dan kelas|TRN01–04, WEB02–03, WEB05, UP01–03|Jalur normal berjalan. BUG-003, BUG-005|
|16–17|Input testing, kelas dan akurasi|TST01–05, MODEL03–05, WEB02–04, WEB06, UP01–03|Jalur normal berjalan. BUG-001, BUG-002, BUG-004, BUG-006|
|18–19|GUI dan grafik opsional|DASH01–03, TRN01, TST01–02, WEB01, WEB06, UP03|Grafik, navigasi, preview dan status proses diuji|
|20–21|Petunjuk dan portabilitas|MODEL03, eksekusi Chromium, panduan|macOS ARM64 teruji. Perangkat dan OS lain belum diuji|
|22|Prediksi untuk dikumpulkan|TST02, WEB06, METRIC03–04|CSV DT 90:10 disiapkan di laporan lokal, sertakan di arsip tugas|
|23|Contoh hitung|MODEL02, METRIC01, WEB06|Contoh dalam materi presentasi|
|24–27|Poster, slide, kontribusi dan deklarasi|Tinjauan manual|Bahan QA siap. Finalisasi bersama kelompok|

Kriteria mutu tambahan berasal dari risiko penggunaan. Output tidak boleh tertukar antarpermintaan, validasi gagal tidak boleh memublikasikan hasil, dan model eksperimen perlu terlindungi dari nama file yang kebetulan sama. Seluruh [temuan](defect-report.md) dicatat tanpa mengubah aplikasi.
