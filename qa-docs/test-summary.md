# Ringkasan akhir QA · OULAD

**16 Desember 2026 · feature/qa-automation · basis aplikasi 7766632**  
Zhanpar Isman Andria, 240621011 — Quality Assurance & Machine Learning Evaluator.

**Keputusan.** Bukti QA siap diserahkan untuk ditinjau dan jalur demo valid berhasil. Aplikasi masih memiliki enam defect terbuka dan satu temuan reproduksi. Gunakan salinan demo, satu sesi, satu unduhan per eksekusi, model terverifikasi dan data berlabel valid. Jangan mengganti model arsip. Pengumpulan kelompok tetap memerlukan finalisasi dokumen administratif dan presentasi.

## Hasil eksekusi final

|Suite|Total|Lulus|Gagal|Dilewati|Pass rate|Durasi|
|---|---:|---:|---:|---:|---:|---:|
|Playwright Chromium, dua worker|36|33|3|0|91,67%|18,89 detik|
|Pytest|40|33|7|0|82,50%|31,91 detik|
|Gabungan|76|66|10|0|86,84%|—|

Pass rate = lulus / (lulus + gagal). Tidak ada retry, xfail atau kasus yang dilewati. Pemeriksaan tipe TypeScript lulus. Cakupan katalog berjumlah 38 keluarga, 76 variasi yang seluruhnya diotomasi. Tidak diukur persentase baris kode atau cakupan semua kemungkinan input. Eksplorasi manual dan dokumen administratif tidak dihitung sebagai automation. Dua suite dapat berjalan bersamaan, jadi durasi tidak dijumlahkan.

|Area|Jumlah kasus|Gagal|Rujukan|
|---|---:|---:|---|
|Beranda|4|0|DASH01–03|
|Training|12|1|TRN03 → BUG-003|
|Testing|10|2|TST04 → BUG-001 dan TST05 → BUG-002|
|Upload lintas halaman|10|0|UP01–03|
|Dataset, preprocessing, split|10|0|DATA01–04, PREP01–02, SPLIT01–02|
|Metrik|7|1|METRIC02 → REP-01|
|Model dan CLI|16|4|MODEL01 RF × 3 → REP-01, MODEL05 → BUG-006|
|Backend|7|2|WEB04 → BUG-004, WEB05 → BUG-005|

## Temuan dan tindak lanjut

- P0 · BUG-001 hasil invalid tetap dipublikasikan, BUG-002 unduhan tertukar lintas sesi, BUG-005 model eksperimen tertimpa. Tindak lanjut yang disarankan adalah validasi sebelum penulisan, ID run unik dan pemisahan arsip.
- P1 · BUG-003 fitur numerik rusak diterima, BUG-004 Joblib kosong menghasilkan 500, BUG-006 CLI gagal tetapi mengeluarkan CSV. Tangani input dan kegagalan secara konsisten.
- REP-01 · Tiga kegagalan RF dan satu perbandingan tabel. Selidiki perbedaan lingkungan pelatihan bersama pembuat model. Semua 12 model lama tetap cocok dengan tabel asli dan semua 12 model baru cocok dengan hasil lokalnya.
- Verifikasi checksum SHA-256 sebelum dan setelah eksekusi mencakup 52 file asli selain .gitignore. Semuanya identik. [Manifest](evidence/original.sha256). Hanya .gitignore berubah di antara file yang sebelumnya tercatat di Git.

## Hasil data dan ML

Tujuh tabel mentah direkonstruksi persis. Terdapat 32.593 pendaftaran unik, 28.785 mahasiswa, 19 fitur dan 55 kolom transformasi pada model eksperimen. Seluruh baris dipakai pada setiap rasio. Tidak ada pendaftaran sama di kedua subset. ID beririsan sebanyak 1.384, 1.175 dan 657. Kelas Lulus 47,20%. Median sebelum split sama dengan median training untuk semua rasio. Data memuat aktivitas seluruh semester serta penilaian ujian. Klaim early warning belum didukung.

**Akurasi model** DT 90:10 mencapai 92,42% pada 3.260 baris, berbeda satuan dari pass rate QA. Hasil train 93,80%, precision 90,17%, recall 94,22% dan F1 92,15%. Sebanyak 9 dari 12 kombinasi mereproduksi label secara identik. Selisih test RF 25, 19 dan 17 label. Pemilihan skor test tertinggi adalah hasil perbandingan pada sampel ini dan dapat bias untuk generalisasi.

## Akses laporan dan kelengkapan

- [Playwright](../reports/playwright/index.html) · [Pytest](../reports/pytest/index.html) · [Evaluasi ML](../reports/ml-evaluation/index.html) · [CSV prediksi DT](../reports/ml-evaluation/test_pred_dt_90.csv).
- [Kasus](test-scenarios.md) · [RTM](requirement-traceability.md) · [defect](defect-report.md) · [kegagalan](evidence/failures.txt) · [angka ML](evidence/evaluation.csv) · [analisis](ml-evaluation.md) · [materi presentasi](contribution.md).
- [Runbook](README.md) untuk instalasi, rerun, laporan dan demo. HTML lokal dan artefak besar tidak dikirim melalui Git.
- Verifikasi mandiri di platform lain dan pemeriksaan performa di bawah beban belum dilakukan. Benturan file upload yang benar-benar serentak masih dugaan. Hasil demo pada server lokal tidak mewakili deployment multiuser.
- Ketua kelompok perlu menyertakan pernyataan anti-plagiarisme bertanda tangan, poster dan slide final, data train/test, source code, panduan, executable jika ada dan prediksi test. Gunakan format nama arsip tugas.AI.Reg[A, B1, B2].Kelas.NIM1.NIM2.NIM3 sesuai kelas dan identitas kelompok, lalu periksa minggu ke-15. Tidak ada pengiriman atau publikasi dalam pekerjaan ini.
