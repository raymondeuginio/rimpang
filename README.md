<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="frontend/img/rimpang-logo-gelap.svg">
  <img src="frontend/img/rimpang-logo-terang.svg" alt="rimpang." width="300">
</picture>

## Dashboard Analitik Meteorologi dan Panen Jahe

**432 kabupaten/kota. 8 tahun data. 2 metode analisis. Satu aplikasi web.**

<table>
  <tr>
    <td align="center" width="50%">
      <h3>Clustering GMM</h3>
      Mengelompokkan kabupaten/kota yang memiliki pola serupa<br>
      <sub>9 fitur × 8 tahun = 72 kolom, Z-score, jumlah klaster K = 2 sampai 10 dipilih otomatis dengan BIC terkecil</sub>
    </td>
    <td align="center" width="50%">
      <h3>Regresi Data Panel</h3>
      FEM atau REM, dipilih dengan uji Hausman<br>
      <sub>14 pasangan (2 variabel hasil panen × 7 variabel meteorologi), satuan asli, uji t pada model terpilih</sub>
    </td>
  </tr>
</table>

<sub>Hasil aplikasi ini menyajikan relasi statistik, bukan bukti sebab-akibat. Data bawaan: ERA5-Land (melalui Open-Meteo), BDSP Kementerian Pertanian, dan batas wilayah GADM 4.1, periode 2018 sampai 2025.</sub>

Data cukup diunggah satu kali, lalu kedua analisis dapat langsung dijalankan. Aplikasi berjalan di komputer sendiri, tanpa akun dan tanpa API key.

[Instalasi](#instalasi-dan-cara-menjalankan) · [Manual Book](docs/manual-book/Manual_Book_RIMPANG.pdf) · [Fitur](#fitur) · [Struktur proyek](#struktur-repositori) · [API](#dokumentasi-api)

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-backend-009688?logo=fastapi&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-GMM-F7931E?logo=scikitlearn&logoColor=white)
![Leaflet](https://img.shields.io/badge/Leaflet-peta-199900?logo=leaflet&logoColor=white)

</div>

---

## Tentang proyek

RIMPANG adalah aplikasi web hasil rancang bangun skripsi **Analisis Data Meteorologi dan Panen Jahe Menggunakan Clustering Gaussian Mixture Model dan Panel Regression** (Teknik Informatika, Fakultas Teknologi Informasi, Universitas Tarumanagara).

Dari data yang sama, aplikasi ini menjawab dua pertanyaan:

1. **Kabupaten/kota mana yang memiliki pola serupa, dan seperti apa karakter kelompoknya?** Dijawab oleh clustering *Gaussian Mixture Model* (GMM) pada data meteorologi dan hasil panen jahe per tahun.
2. **Variabel meteorologi mana yang berhubungan dengan produksi dan luas panen jahe, ke arah mana, dan sebesar apa?** Dijawab oleh regresi data panel, dengan memilih *Fixed Effect Model* (FEM) atau *Random Effect Model* (REM) melalui uji Hausman.

Data cukup diunggah satu kali untuk kedua modul. Aplikasi memakai data bawaan skripsi (2018 sampai 2025), dan data panel milik sendiri juga bisa dipakai selama formatnya sesuai template.

## Tampilan

<div align="center">

![Beranda](docs/screenshots/beranda.png)

![Clustering](docs/screenshots/clustering.png)

![Regresi panel](docs/screenshots/regresi.png)

![Data](docs/screenshots/data.png)

</div>

## Fitur

| Halaman | Isi |
|---|---|
| **Home** | Ringkasan aplikasi dan alur kerjanya: Data → Clustering → Regresi. |
| **Data** | Empat kartu ringkasan, tabel data panel dan data *wide* (dengan kotak pencarian), unggah data sendiri, dan unduh template Excel. |
| **Clustering** | Pilih fitur (minimal 2) dan K (otomatis dengan BIC atau manual 2 sampai 10), tombol *Pakai Variabel Signifikan* dari regresi nasional, peta klaster (klik wilayah untuk melihat detail dan probabilitas keanggotaan), kartu K, BIC, Silhouette, dan Davies-Bouldin Index, observasi tiap klaster, tabel rata-rata per klaster, serta grafik per variabel berupa *line graph* tren tahunan atau *boxplot* per tahun per klaster. |
| **Regresi** | Cakupan nasional atau per klaster, dengan tabel 14 pasangan FEM, REM, dan Hausman. Klik satu baris untuk melihat penjelasan empat bagian: model terpilih, koefisien dan arah, signifikansi, dan cara membacanya. |
| **About** | Tentang aplikasi, sumber data dan lisensi, teknologi, dan pembuat. |

## Persyaratan sistem

| Komponen | Kebutuhan |
|---|---|
| Sistem operasi | Windows 10/11 (memakai `setup.bat` dan `jalankan.bat`). macOS dan Linux dapat memakai perintah manual di bawah. |
| Python | 3.11 atau lebih baru. Versi yang diuji: **3.13**. |
| Internet | Hanya diperlukan saat memasang paket. Setelah itu aplikasi berjalan sepenuhnya secara lokal. |
| Ruang disk | Sekitar 1 GB untuk lingkungan virtual dan paket. |
| Browser | Chrome, Edge, atau Firefox versi terbaru. |

## Instalasi dan cara menjalankan

### Windows (disarankan)

1. Unduh repositori ini melalui **Code → Download ZIP**, lalu ekstrak ke folder mana saja.
2. Pasang **Python 3.13** dari [python.org](https://www.python.org/downloads/windows/) jika belum ada. Centang **Add python.exe to PATH** saat instalasi.
3. Klik dua kali **`setup.bat`**. Skrip ini membuat lingkungan virtual `.venv`, memasang semua paket, lalu memeriksa bahwa data dan modul dapat dimuat. Prosesnya memakan waktu 3 sampai 10 menit, tergantung koneksi internet.
4. Klik dua kali **`jalankan.bat`**. Server menyala dan browser terbuka otomatis di **http://127.0.0.1:8000**.

Setelah server menyala, hasil bawaan (clustering dan regresi) dihitung lebih dulu di belakang layar. Terminal menampilkan `Pemanasan selesai: hasil default sudah siap.` saat semuanya siap. Halaman tetap bisa dibuka sebelum itu, hanya saja perhitungan pertamanya terasa sedikit lebih lama.

Untuk menghentikan aplikasi, tutup jendela terminal `jalankan.bat` atau tekan `Ctrl + C`.

> Windows SmartScreen terkadang menampilkan peringatan untuk file `.bat` hasil unduhan. Klik **More info → Run anyway**. Skrip ini hanya membuat `.venv`, memasang paket dari `requirements.txt`, dan menjalankan server lokal. Isinya dapat dibaca langsung di repositori.

### Perintah manual

Windows (PowerShell):

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --only-binary=:all: -r requirements.txt -c constraints.txt
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --only-binary=:all: -r requirements.txt -c constraints.txt
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Lalu buka **http://127.0.0.1:8000**. Dokumentasi API otomatis tersedia di **http://127.0.0.1:8000/docs**.

## Cara penggunaan

1. **Data.** Buka halaman *Data* untuk melihat data bawaan, atau unggah data sendiri (lihat [Format data unggahan](#format-data-unggahan)).
2. **Clustering.** Buka halaman *Clustering*, pilih fitur dan K, lalu klik **Jalankan GMM**. Klik wilayah di peta untuk melihat klaster dan probabilitas keanggotaannya. Variabel dan jenis grafik dapat diganti pada bagian *Tren Tahunan per Klaster*.
3. **Regresi.** Buka halaman *Regresi*, pilih cakupan **Nasional** atau **Per Klaster**, lalu klik **Jalankan Regresi**. Klik baris tabel untuk membaca penjelasan tiap pasangan variabel.
4. **Panduan lengkap.** Langkah demi langkah beserta gambar tersedia di [Manual Book](docs/manual-book/Manual_Book_RIMPANG.pdf).

## Format data unggahan

Template dapat diunduh lewat tombol **Unduh template** di halaman *Data* (atau `GET /api/data/template`). Template berisi sheet **Data** (kosong, hanya judul kolom) dan sheet **Petunjuk** (aturan, contoh satu baris, dan arti tiap kolom).

Kolom wajib:

```
kode_bps, provinsi, nama_kab, tahun, suhu_rata, suhu_maks, suhu_min, rh_rata,
curah_hujan_total, radiasi_total, kelembapan_tanah, produksi, luas_panen
```

| Variabel | Satuan |
|---|---|
| `suhu_rata`, `suhu_maks`, `suhu_min` | °C |
| `rh_rata` | % |
| `curah_hujan_total` | mm/tahun |
| `radiasi_total` | MJ/m²/tahun |
| `kelembapan_tanah` | m³/m³ |
| `produksi` | ton |
| `luas_panen` | m² |

File diperiksa secara berurutan dan proses berhenti pada kesalahan pertama. Pesannya tampil di halaman *Data*.

1. File sudah dipilih (diperiksa di browser).
2. Format `.xlsx`, `.xls`, atau `.csv`, dengan ukuran maksimal 20 MB.
3. Semua kolom wajib ada.
4. Tidak ada sel kosong atau nilai yang bukan angka (nilai 0 diperbolehkan).
5. Tidak ada pasangan `kode_bps` dan `tahun` yang ganda.
6. Panel seimbang: setiap kabupaten/kota memiliki jumlah tahun yang sama.
7. Minimal 2 tahun.
8. Minimal 100 kabupaten/kota.

Data unggahan disimpan di memori server (bukan di file) dan dipisahkan per pengunjung melalui cookie `sesi`. Data akan hilang jika server dimatikan, tombol **Kembali ke data default** diklik, atau sesi tidak aktif selama 60 menit. Server menyimpan paling banyak 20 data unggahan sekaligus. Pita di bawah menu menunjukkan data yang sedang dipakai: putih untuk data bawaan, hijau untuk data unggahan.

## Metode singkat

**Data.** 432 kabupaten/kota di 34 provinsi, periode 2018 sampai 2025, dengan total 3.456 observasi panel. Terdapat sembilan variabel: tujuh variabel meteorologi (agregasi tahunan dari data harian) dan dua variabel hasil panen jahe (produksi dan luas panen).

**Clustering.** Data dibentuk menjadi format *wide* (9 variabel × 8 tahun = 72 kolom), lalu distandarkan dengan Z-score. Model yang dipakai adalah `GaussianMixture` dari scikit-learn dengan kovarians *full*, inisialisasi K-Means, `n_init=10`, `max_iter=500`, dan `random_state=42`. K dipilih dari 2 sampai 10 dengan BIC terkecil. Silhouette Score dan Davies-Bouldin Index hanya dipakai sebagai evaluasi, bukan untuk menentukan K.

**Regresi data panel.** Setiap pasangan terdiri dari satu variabel hasil panen (Y) dan satu variabel meteorologi (X), sehingga ada 2 × 7 = 14 pasangan. Tidak ada regresi berganda. Data memakai satuan asli (tanpa Z-score dan tanpa transformasi logaritma). Pada tiap pasangan, FEM (`PanelOLS` dengan *entity effects*) dan REM (`RandomEffects`) sama-sama diestimasi, lalu **uji Hausman** (α = 0,05) memilih modelnya: p < 0,05 berarti FEM, p ≥ 0,05 berarti REM. Uji t dilakukan pada model terpilih.

**Hasil bawaan (data skripsi).**

| Metrik | Nilai |
|---|---|
| Jumlah klaster terpilih | K = 2 (klaster 0 = 334 kabupaten/kota, klaster 1 = 98) |
| BIC | −23.671,7 |
| Silhouette Score | 0,341 |
| Davies-Bouldin Index | 1,414 |
| Model terpilih uji Hausman | REM 12 pasangan, FEM 2 pasangan |
| Pasangan signifikan (α = 0,05) | 6 dari 14: suhu rata-rata, suhu maksimum, dan suhu minimum terhadap produksi dan luas panen, semuanya berkoefisien negatif |

**Batasan interpretasi.** Hasil regresi berupa relasi bivariat, sehingga variabel lain yang tidak masuk model masih dapat memengaruhi koefisien. Periode data hanya delapan tahun, hubungan diasumsikan linear, dan banyak uji dijalankan sekaligus. Karena itu hasil dibaca sebagai relasi statistik, bukan pengaruh murni atau sebab-akibat. REM dibaca sebagai perbandingan antarkabupaten, sedangkan FEM dibaca sebagai perubahan antartahun di kabupaten yang sama.

## Struktur repositori

```
rimpang/
├── backend/
│   └── app/
│       ├── main.py          API, sesi per pengunjung, cache, pemanasan, penyaji folder frontend
│       ├── data.py          baca data panel, bentuk data wide, validasi unggahan, template Excel
│       ├── clustering.py    Z-score, pemilihan K dengan BIC, GMM, Silhouette, DBI, profil klaster
│       └── regresi.py       14 pasangan FEM dan REM, uji Hausman, penjelasan hasil
├── frontend/
│   ├── index.html           Home
│   ├── data.html            Data
│   ├── clustering.html      Clustering
│   ├── regression.html      Regresi
│   ├── about.html           About
│   ├── js/                  common.js, data.js, clustering.js, regression.js
│   ├── css/style.css
│   ├── img/                 logo, favicon, foto pembuat
│   └── vendor/              Leaflet, Chart.js, chartjs-chart-boxplot
├── data/
│   └── processed/
│       ├── final/03_regresi_panel.xlsx     data panel yang dibaca aplikasi (sheet panel_regresi)
│       └── geo/                            GeoJSON kabupaten/kota, crosswalk kode BPS ke GID_2, titik kabupaten pemekaran
├── docs/
│   ├── manual-book/         Manual Book (PDF)
│   └── screenshots/         tangkapan layar untuk README
├── requirements.txt         paket yang dibutuhkan aplikasi
├── constraints.txt          versi paket pendukung yang sudah diuji
├── setup.bat                membuat .venv dan memasang paket (Windows)
└── jalankan.bat             menjalankan server lokal (Windows)
```

`clustering.py` dan `regresi.py` sama-sama menerima data dari `data.py` lewat parameter dan tidak saling mengimpor. Untuk regresi per klaster, `main.py` menyimpan label hasil clustering terakhir tiap pengunjung. Jika belum pernah menjalankan clustering, dipakai clustering bawaan (semua fitur, K otomatis).

Nama tampilan variabel (misalnya `rh_rata` menjadi "Kelembapan relatif") diatur di `NAMA_FITUR` dalam `backend/app/data.py`. Tabel, popup peta, dan grafik mengikuti perubahan tersebut.

## Dokumentasi API

Dokumentasi interaktif (Swagger UI) tersedia di `/docs` selama server berjalan.

| Method | Endpoint | Fungsi |
|---|---|---|
| GET | `/api/health` | Cek server dan sumber data yang dipakai pengunjung |
| GET | `/api/data/ringkasan` | Jumlah kabupaten, provinsi, observasi, tahun, dan kolom wide |
| GET | `/api/data/panel` | Data panel |
| GET | `/api/data/wide` | Data wide per tahun |
| GET | `/api/data/template` | Unduh template Excel |
| POST | `/api/data/upload` | Unggah data sendiri (`multipart/form-data`, field `file`) |
| POST | `/api/data/reset` | Kembali ke data bawaan |
| GET | `/api/geojson` | Batas wilayah untuk peta |
| POST | `/api/cluster` | Jalankan GMM. Body: `{"fitur": [...], "k": 2}` (`k` kosong = otomatis dengan BIC) |
| POST | `/api/regress` | Jalankan regresi. Body: `{"mode": "nasional"}` atau `{"mode": "klaster"}` |

Contoh:

```bash
curl -X POST http://127.0.0.1:8000/api/cluster \
  -H "Content-Type: application/json" \
  -d '{"fitur": ["suhu_rata", "curah_hujan_total", "produksi"], "k": 3}'
```

## Konfigurasi

| Pengaturan | Lokasi | Nilai bawaan |
|---|---|---|
| Alamat dan port server | argumen `--host` dan `--port` di `jalankan.bat` | `127.0.0.1:8000` |
| Ukuran maksimal file unggahan | `BATAS_UKURAN_FILE` di `backend/app/main.py` | 20 MB |
| Masa aktif sesi data unggahan | `BATAS_MENIT` di `backend/app/data.py` | 60 menit |
| Jumlah maksimal data unggahan di memori | `BATAS_JUMLAH_UPLOAD` di `backend/app/data.py` | 20 |
| Taraf signifikansi | `ALPHA` di `backend/app/regresi.py` | 0,05 |

Setelah mengubah file `.py`, server perlu dijalankan ulang. Jika yang diubah HTML, CSS, atau JavaScript, cukup muat ulang di browser dengan `Ctrl + F5`.

## Pemecahan masalah

| Gejala | Penyebab dan solusi |
|---|---|
| `setup.bat` menampilkan "Python 3.11 atau lebih baru tidak ditemukan" | Pasang Python dari python.org dan centang **Add python.exe to PATH**, lalu jalankan `setup.bat` lagi. |
| `pip install` gagal | Pastikan koneksi internet aktif dan Python yang dipakai versi 3.11 atau lebih baru (disarankan 3.13). Hapus folder `.venv`, lalu jalankan `setup.bat` lagi. |
| `jalankan.bat` meminta menjalankan setup | Folder `.venv` belum ada. Jalankan `setup.bat` terlebih dahulu. |
| Muncul pesan "address already in use" | Port 8000 sedang dipakai aplikasi lain. Ganti `--port 8000` menjadi port lain (misalnya `8001`) di `jalankan.bat`, lalu buka alamat dengan port tersebut. |
| Halaman menampilkan "Server belum jalan" | Jendela `jalankan.bat` sudah tertutup. Jalankan lagi dan tunggu sampai server siap. |
| Peta kosong atau tidak muncul | Muat ulang halaman dengan `Ctrl + F5`. Pastikan alamat yang dibuka adalah `http://127.0.0.1:8000`, bukan file HTML yang dibuka langsung. |
| Unggahan ditolak | Baca pesan di halaman *Data* dan cocokkan dengan [aturan validasi](#format-data-unggahan). Gunakan template resmi sebagai acuan. |

## Sumber data dan atribusi

| Data | Sumber |
|---|---|
| Data meteorologi | Reanalisis ERA5-Land (dan ERA5 untuk wilayah yang tidak tercakup) dari Copernicus Climate Change Service (C3S), diambil melalui [Open-Meteo](https://open-meteo.com/en/docs) Historical Weather API. Weather data by Open-Meteo.com, lisensi [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Mengandung informasi Copernicus Climate Change Service yang telah dimodifikasi. |
| Produksi dan luas panen jahe | Basis Data Statistik Pertanian (BDSP), Kementerian Pertanian Republik Indonesia. |
| Batas wilayah kabupaten/kota | [GADM](https://gadm.org/download_country.html) versi 4.1 (level 2), untuk keperluan akademik non-komersial. |
| Huruf logo | [Plus Jakarta Sans](https://github.com/tokotype/PlusJakartaSans) (Tokotype). |

**Catatan penggunaan data.** Repositori ini tidak menyertakan lisensi kode. Data di folder `data/` bukan milik pembuat dan mengikuti syarat sumber aslinya: data meteorologi wajib mencantumkan atribusi Open-Meteo dan Copernicus (CC BY 4.0), batas wilayah GADM hanya untuk keperluan akademik non-komersial, dan data produksi serta luas panen berasal dari BDSP Kementerian Pertanian. Gunakan data tersebut sesuai syarat masing-masing sumber.

Pustaka pihak ketiga yang disertakan di `frontend/vendor/`: [Leaflet](https://leafletjs.com/), [Chart.js](https://www.chartjs.org/), dan [chartjs-chart-boxplot](https://github.com/sgratzl/chartjs-chart-boxplot) (lisensinya ada di `chartjs-chart-boxplot.LICENSE.txt`).

## Pembuat

| Peran | Nama |
|---|---|
| Penulis dan pengembang | Raymond Euginio Kent Sanjaya (535230044) |
| Dosen Pembimbing Utama | Teny Handhayani, S.Kom., M.Kom., Ph.D. |
| Dosen Pembimbing Kedua | Irvan Lewenusa, S.Kom., M.Kom. |

Program Studi Teknik Informatika, Fakultas Teknologi Informasi, Universitas Tarumanagara.
