# Laporan defect dan investigasi

Snapshot 16 Desember 2026, commit aplikasi 7766632. Seluruh defect di bawah terkonfirmasi pada snapshot tersebut. **Pembaruan 17 Desember 2026:** BUG-001 sampai BUG-006 sudah diperbaiki di branch dev-akbar (commit 281d46e dan fcdc3dd) dan diverifikasi dengan reproduksi manual. Suite Pytest dan Playwright belum dijalankan ulang, sehingga status di register kasus masih mencerminkan snapshot awal. REP-01 tetap terbuka. Severity menilai dampak, priority menilai urutan penanganan. P0 berpotensi mengganti artefak penilaian atau mengirim hasil yang keliru. Reproduksi hanya di salinan QA dengan fixture yang disebutkan. Lihat [register kasus](test-scenarios.md), [Playwright](../reports/playwright/index.html) dan [Pytest](../reports/pytest/index.html). HTML dihasilkan lokal. Bukti ringan tersedia di [evidence](evidence/).

## BUG-001 · Testing menampilkan sukses dan gagal sekaligus serta mengganti unduhan

**Testing · High · P0 · TST04 · Fixed (281d46e)**

- Prasyarat dan langkah — pilih dt_90.joblib, uji 120 baris valid, simpan URL unduhan. Kirim satu baris dengan final_result=Invalid, lalu akses kembali URL yang sama.
- Harapan — satu pesan target tidak dikenal, tanpa sukses maupun tautan baru. Unduhan awal tetap utuh.
- Aktual — tiga pesan muncul bersamaan, termasuk sukses dan klaim kolom tidak tersedia. File 16.083 byte berubah menjadi 469 byte. [Tangkapan layar](evidence/bug-001.png).
- Penyebab — [test()](../webapp/app.py#L138) memanggil save_predictions dan menyetel result sebelum make_target. Template menganggap semua kondisi tanpa metrik sebagai kolom hilang.
- Saran — bedakan target absen dan invalid. Validasi lebih dulu dan publikasikan hasil secara atomik setelah evaluasi berhasil.
- Perbaikan — make_target dipanggil tepat setelah get_features, sebelum prediksi disimpan. Label invalid hanya menampilkan alert error.

## BUG-002 · Sesi berbeda mengunduh hasil milik sesi terakhir

**Testing / Download · High · P0 · TST05 · Fixed (fcdc3dd)**

- Prasyarat dan langkah — dua browser context memakai server dan dt_90.joblib yang sama. A menguji 120 baris, B menguji satu baris valid, kemudian A mengunduh file dari halaman pertama.
- Harapan — A mendapatkan 120 baris miliknya. Aktual — hanya satu baris milik B. Tidak perlu request bersamaan untuk memunculkan masalah. [A](evidence/bug-002-session-a.png) dan [B](evidence/bug-002-session-b.png).
- Penyebab — [penamaan output](../webapp/app.py#L140) hanya memakai nama model. Semua sesi mengarah ke file yang sama.
- Saran — gunakan identitas eksekusi unik dan batasi akses setiap hasil ke sesi pemiliknya. Untuk demo lokal, gunakan satu sesi dan segera simpan unduhan dengan nama unik.
- Perbaikan — setiap eksekusi web menyimpan prediksi di `predictions/<id acak>/`, nama file unduhan tetap sama.

## BUG-003 · Training menerima kolom angka yang seluruhnya rusak

**Training / Preprocessing · High · P1 · TRN03 · Fixed (fcdc3dd)**

- Prasyarat dan langkah — ganti seluruh total_clicks pada 160 baris training dengan teks oops. Unggah bad_numeric.csv dan pilih Decision Tree.
- Harapan QA — tolak kolom numerik yang sama sekali tidak dapat dibaca dan jangan simpan model.
- Aktual — proses sukses, dt_numeric.joblib ada dan accuracy training 0,8750 ditampilkan. [Bukti](evidence/bug-003.png). Ini cacat validasi mutu data, bukan aturan format tambahan dari dosen.
- Penyebab — [get_features](../common.py#L92) memakai errors=coerce. Seluruh kolom menjadi NaN. Pada eksplorasi, SimpleImputer memperingatkan fitur dilewati.
- Saran — bedakan sel kosong yang didukung dari kegagalan parsing. Laporkan nama kolom dan jumlah nilai rusak sebelum fit.
- Perbaikan — get_features menolak kolom numerik tanpa satu pun angka terbaca dan menyebut nama kolom serta jumlah nilainya. Sel kosong tetap diimputasi.

## BUG-004 · Model kosong menghasilkan HTTP 500

**Testing / Backend · Medium · P1 · WEB04 · Fixed (fcdc3dd)**

- Prasyarat dan langkah — buat broken.joblib kosong di folder model sementara. Kirim satu baris test valid dengan pilihan tersebut.
- Harapan — pesan model tidak bisa dibaca dan respons terkontrol. Aktual — HTTP 500, EOFError dalam joblib.load. [Log terpilih](evidence/failures.txt).
- Penyebab — [handler](../webapp/app.py#L138) menangani ValueError saja. Saran — tangani kegagalan deserialisasi model internal, tampilkan pesan yang dapat ditindaklanjuti dan log detail. Muat hanya model tepercaya.
- Perbaikan — kegagalan memuat model ditangkap dan ditampilkan sebagai alert error, detail dicatat di log. test.py keluar dengan pesan yang jelas.

## BUG-005 · Upload berbeda menimpa model eksperimen

**Training / Penyimpanan · High · P0 · WEB05 · Fixed (fcdc3dd)**

- Prasyarat dan langkah — sediakan salinan dt_80.joblib. Latih DT dari 120 baris pertama train_80.csv bernama unrelated_80.csv. Bandingkan byte sebelum dan setelah POST.
- Harapan — pertahankan model arsip atau minta keputusan eksplisit untuk menggantinya. Aktual — byte file berubah tanpa konfirmasi. [Log terpilih](evidence/failures.txt).
- Penyebab — [ratio_from_filename](../common.py#L184) hanya mengambil sufiks dan [training](../webapp/app.py#L105) menulis ke nama yang sama. Dashboard tetap membaca snapshot comparison.csv.
- Saran — pisahkan direktori eksperimen dari model interaktif, gunakan ID eksekusi dan tampilkan asal setiap model. Saat demo gunakan salinan terpisah.
- Perbaikan — training web tidak pernah menimpa file model yang ada, nama baru diberi akhiran _2, _3, dan seterusnya.

## BUG-006 · CLI testing menulis hasil invalid walaupun keluar dengan error

**CLI Testing · High · P1 · MODEL05 · Fixed (281d46e)**

- Prasyarat dan langkah — jalankan test.py terhadap dt_90.joblib dan satu baris dengan final_result=Invalid di folder kosong.
- Harapan — status non-nol dan tanpa output. Aktual — status non-nol dengan pesan tidak dikenal, namun predictions/test_pred_dt_90.csv sudah terbit. [Log terpilih](evidence/failures.txt).
- Penyebab — [test.py](../test.py#L39) menyimpan output sebelum make_target pada baris 52. Saran — validasi target yang tersedia sebelum penulisan. Pertahankan dukungan input tanpa target.
- Perbaikan — test.py memvalidasi target sebelum prediksi dan penulisan CSV. Input tanpa target tetap didukung.

## REP-01 · Ketidaksesuaian reproduksi Random Forest

**Eksperimen · Medium · P1 · MODEL01 untuk RF dan METRIC02 · investigasi terbuka**

Latih ulang 12 kombinasi pada split asli di folder sementara. Harapan ketat adalah setiap prediksi arsip cocok dan setiap nilai tabel kembali identik. Tiga RF berbeda dalam 25, 19, 17 prediksi test. METRIC02 mencatat perbedaan tabel yang sama. Empat kegagalan ini merupakan satu temuan reproduksi, terpisah dari enam cacat aplikasi. Sumber perbedaan saat pelatihan belum terbukti. [Analisis](ml-evaluation.md) dan [angka lengkap](evidence/evaluation.csv).

## Potensi masalah dan usulan

- POT-01 · P1 · Upload sementara menggunakan nama file dari pengguna. Benturan nama pada request serentak masih perlu uji konkurensi. Gunakan file sementara unik. Berbeda dari BUG-002 yang sudah dibuktikan secara berurutan.
- POT-02 · P1 · Dashboard adalah snapshot eksperimen. Setelah training interaktif, jangan menganggap nilai tabel menjelaskan model yang baru tersimpan. Sertakan versi atau checksum pada manifest.
- IMP-01 · P2 · Sertakan atribusi UCI dan penjelasan waktu prediksi di slide dan panduan. F1 dapat ditambahkan di laporan evaluasi.
- ML-01 sampai ML-04 dibahas sebagai keterbatasan metodologi di [evaluasi](ml-evaluation.md). Tidak ada kesimpulan bahwa semua isu tersebut pasti meningkatkan skor.
