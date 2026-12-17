# QA dan evaluasi Machine Learning OULAD

Mulai dari [ringkasan](test-summary.md), [laporan defect](defect-report.md), [evaluasi ML](ml-evaluation.md) dan [materi poster dan slide](contribution.md). Untuk audit tersedia [analisis](requirement-analysis.md), [rencana dan eksplorasi](test-plan.md), [register 76 kasus](test-scenarios.md), [keterlacakan](requirement-traceability.md), [referensi](references.md) serta [bukti ringan](evidence/).

## Instalasi sekali dari root repository

Diuji pada macOS 15.3.2 ARM64, Python 3.13.15, Node 26.5.0, npm 11.17.0, Playwright 1.66.0 dan Chromium headless 160.0.8195.19. Siapkan Python 3.13, Node dan npm. Gunakan environment terpisah. Versi library ML mengikuti requirements.txt, dengan tambahan versi QA dalam requirements-qa.txt. Hindari memuat model Joblib dari sumber tidak tepercaya.

~~~bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-qa.txt
npm --prefix e2e ci
(cd e2e && PLAYWRIGHT_SKIP_BROWSER_GC=1 npx playwright install chromium --only-shell)
mkdir -p reports
curl -fLSs --retry 2 -o reports/oulad.zip 'https://archive.ics.uci.edu/static/public/349/open+university+learning+analytics+dataset.zip'
~~~

Windows PowerShell memakai `py -3.13 -m venv .venv`, lalu `.venv\Scripts\Activate.ps1`. Gunakan `$env:PLAYWRIGHT_SKIP_BROWSER_GC="1"`, masuk e2e untuk perintah npx lalu kembali ke root. Buat reports dengan `New-Item -ItemType Directory -Force reports` dan gunakan curl.exe untuk unduhan. Perintah Windows ini belum dijalankan pada perangkat Windows.

UCI hanya diperlukan sekali untuk uji data mentah. Jangan mengekstrak ke data/ project. Tanpa ZIP, DATA03 dan DATA04 dilaporkan skipped. Hash versi sumber diperiksa oleh DATA03. Jika hash berbeda, periksa asal dan revisi data sebelum memperbarui baseline. Beri ruang penyimpanan untuk ekstraksi sementara sekitar 465 MB, beberapa salinan dan environment. Tabel VLE berukuran lebih dari 10 juta baris.

## Menjalankan pengujian

Di MacBook yang sudah disiapkan, cukup jalankan dari root. Jalankan setiap baris sekalipun suite sebelumnya keluar dengan kode 1.

~~~bash
source .venv/bin/activate
python -m pytest -q
npm --prefix e2e run typecheck
npm --prefix e2e test
npm --prefix e2e run report
~~~

Pytest juga membuat evaluasi ML dan prediksi DT 90:10 saat marker full dijalankan. Perintah terakhir membuka laporan Playwright melalui server lokal. Hentikan dengan Ctrl+C. Tes yang menemukan defect sengaja tetap berstatus gagal. Gunakan log dan laporan baru untuk menilai hasil aktual. Jangan menganggap semua exit code 1 selalu berasal dari defect yang sama.

|Tujuan|Perintah dari root dengan venv aktif|
|---|---|
|Tes cepat, tanpa rebuild mentah dan 12 eksperimen|`python -m pytest -m "not raw and not full" -q`|
|Rekonsiliasi UCI saja|`python -m pytest -m raw -q`|
|Latih ulang dan bandingkan eksperimen|`python -m pytest -m full -q`|
|Fokus pada kasus E2E tertentu|`npm --prefix e2e test -- --grep TST04`|
|Laptop terbatas, satu worker|`npm --prefix e2e test -- --workers=1`|
|Port lokal eksplisit|`BASE_URL=http://127.0.0.1:5051 npm --prefix e2e test`|

Eksekusi parsial dapat menggantikan laporan lokal dengan hasil subset. Jalankan suite lengkap untuk laporan final. Direktori qa-docs/evidence adalah snapshot yang disengaja dan tidak diperbarui otomatis.

## Isolasi dan bukti

- Tidak perlu menjalankan app.py, experiment.py, split.py atau train.py lebih dulu. Menjalankannya manual di root berisiko mengganti keluaran asli. Pytest memakai tmp_path dan subprocess dengan direktori kerja sementara. Flask test client mengalihkan hanya jalur penyimpanan.
- Playwright menyalin kode Flask, common, models dan results ke folder sementara per worker. post, fit, predict, file Excel, download dan rendering berjalan sungguhan. Setiap kasus mendapat context baru. Model fixture dan prediksi dibersihkan setelah kasus. Dua worker berjalan paralel. Port default dialokasikan OS. BASE_URL mengatur alamat awal HTTP loopback, worker kedua menggunakan port berikutnya. Tidak menyambung ke server eksternal atau server pengguna yang sedang aktif. Gunakan QA_PYTHON berupa path absolut jika Python tidak berada di .venv.
- `reports/pytest/index.html` dan `results.xml` memuat hasil Pytest. `reports/playwright/index.html`, `reports/playwright-results.json` serta `reports/test-results/` memuat HTML, hasil mesin, video, trace dan screenshot kegagalan.
- `reports/ml-evaluation/` berisi index.html, evaluation.csv, experiment.log dan test_pred_dt_90.csv. Baca HTML Pytest dan ML langsung dari browser. Gunakan perintah report untuk Playwright agar lampiran terbuka.
- Seluruh reports, .venv, cache dan node_modules diabaikan Git. Jika memindahkan laporan, sertakan folder playwright beserta data dan trace, lalu pytest dan ml-evaluation. Untuk pengumpulan, salin CSV prediksi terpilih ke arsip terpisah. Jangan membagikan trace secara publik tanpa meninjau data yang termuat.
- Jika demo interaktif diperlukan, jalankan salinan aplikasi terisolasi. Port default 5000 dipakai Control Center pada perangkat ini. Gunakan terminal baru dari root dengan venv aktif.

~~~bash
DEMO_DIR=$(mktemp -d)
cp -R common.py webapp models results "$DEMO_DIR/"
(cd "$DEMO_DIR" && python -m flask --app webapp.app run --host 127.0.0.1 --port 5051 --no-reload)
~~~

Pilih dt_90.joblib dan splits/test_10.csv dari repo melalui browser. Unduh prediksi segera. Untuk demonstrasi training gunakan nama seperti train_demo.csv di salinan. Setelah Ctrl+C, simpan hasil demo yang dibutuhkan lalu bersihkan hanya folder sementara yang tercetak dengan `echo "$DEMO_DIR"`. Gunakan demo ini terpisah dari proses E2E pada port yang sama.
