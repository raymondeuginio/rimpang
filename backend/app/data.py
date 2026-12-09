import io
import time
from pathlib import Path

import pandas as pd

FOLDER_UTAMA = Path(__file__).resolve().parents[2]
FILE_PANEL = FOLDER_UTAMA / "data" / "processed" / "final" / "03_regresi_panel.xlsx"
FILE_CROSSWALK = FOLDER_UTAMA / "data" / "processed" / "geo" / "crosswalk_kode_bps_gid2.csv"
FILE_TITIK = FOLDER_UTAMA / "data" / "processed" / "geo" / "titik_pemekaran.csv"
FILE_GEOJSON = FOLDER_UTAMA / "data" / "processed" / "geo" / "kabupaten_sederhana.geojson"
FOLDER_FRONTEND = FOLDER_UTAMA / "frontend"

FITUR_METEO = [
    "suhu_rata",
    "suhu_maks",
    "suhu_min",
    "rh_rata",
    "curah_hujan_total",
    "radiasi_total",
    "kelembapan_tanah",
]
FITUR_JAHE = ["produksi", "luas_panen"]
SEMUA_FITUR = FITUR_METEO + FITUR_JAHE

NAMA_FITUR = {
    "suhu_rata": ("Suhu rata-rata", "°C"),
    "suhu_maks": ("Suhu maksimum", "°C"),
    "suhu_min": ("Suhu minimum", "°C"),
    "rh_rata": ("Kelembapan relatif", "%"),
    "curah_hujan_total": ("Curah hujan total", "mm/tahun"),
    "radiasi_total": ("Radiasi total", "MJ/m²/tahun"),
    "kelembapan_tanah": ("Kelembapan tanah", "m³/m³"),
    "produksi": ("Produksi jahe", "ton"),
    "luas_panen": ("Luas panen jahe", "m²"),
}

KOLOM_WAJIB = ["kode_bps", "provinsi", "nama_kab", "tahun"] + SEMUA_FITUR

KOLOM_ANGKA = ["kode_bps", "tahun"] + SEMUA_FITUR

data_default = {}
data_upload = {}

BATAS_MENIT = 60
BATAS_JUMLAH_UPLOAD = 20
terakhir_dipakai = {}


def catat_pakai(kode_sesi):
    terakhir_dipakai[kode_sesi] = time.time()


def bersihkan_kedaluwarsa():
    batas_waktu = time.time() - BATAS_MENIT * 60

    daftar_sesi_lama = []
    for kode_sesi in terakhir_dipakai:
        waktu_terakhir = terakhir_dipakai[kode_sesi]
        if waktu_terakhir < batas_waktu:
            daftar_sesi_lama.append(kode_sesi)

    for kode_sesi in daftar_sesi_lama:
        terakhir_dipakai.pop(kode_sesi, None)
        data_upload.pop(kode_sesi, None)

    return daftar_sesi_lama


def ambil_data(kode_sesi):
    if kode_sesi in data_upload:
        return data_upload[kode_sesi]
    return data_default


def cek_dan_rapikan(tabel):
    nama_kolom_baru = []
    for nama_kolom in tabel.columns:
        nama_kolom_baru.append(str(nama_kolom).strip())
    tabel.columns = nama_kolom_baru

    kolom_kurang = []
    for nama_kolom in KOLOM_WAJIB:
        if nama_kolom not in tabel.columns:
            kolom_kurang.append(nama_kolom)
    if len(kolom_kurang) > 0:
        raise ValueError("Kolom wajib tidak ditemukan: " + ", ".join(kolom_kurang))

    tabel = tabel[KOLOM_WAJIB].copy()
    tabel = tabel[tabel["kode_bps"].notna()]

    for nama_kolom in KOLOM_ANGKA:
        tabel[nama_kolom] = pd.to_numeric(tabel[nama_kolom], errors="coerce")
    if tabel.isna().any().any():
        raise ValueError("Masih ada nilai kosong / bukan angka. Tangani missing value dulu sebelum diunggah.")

    tabel["kode_bps"] = tabel["kode_bps"].astype(int)
    tabel["tahun"] = tabel["tahun"].astype(int)

    if tabel.duplicated(["kode_bps", "tahun"]).any():
        raise ValueError("Ada pasangan kode_bps dan tahun yang dobel.")

    jumlah_tahun_per_kabupaten = tabel.groupby("kode_bps")["tahun"].nunique()
    if jumlah_tahun_per_kabupaten.nunique() > 1:
        raise ValueError("Panel tidak seimbang: ada kabupaten yang tahunnya tidak lengkap.")

    if tabel["tahun"].nunique() < 2:
        raise ValueError("Data minimal berisi 2 tahun.")
    if tabel["kode_bps"].nunique() < 100:
        raise ValueError("Data minimal berisi 100 kabupaten/kota.")

    tabel = tabel.sort_values(["kode_bps", "tahun"])
    tabel = tabel.reset_index(drop=True)
    return tabel


def pasang_data(tabel_panel, sumber):
    daftar_tahun = sorted(tabel_panel["tahun"].unique().tolist())

    tabel_wide = tabel_panel.pivot(index="kode_bps", columns="tahun", values=SEMUA_FITUR)
    nama_kolom_wide = []
    for pasangan in tabel_wide.columns:
        nama_fitur = pasangan[0]
        tahun = pasangan[1]
        nama_kolom_wide.append(nama_fitur + "_" + str(tahun))
    tabel_wide.columns = nama_kolom_wide
    tabel_wide = tabel_wide.reset_index()

    tabel_rata = tabel_panel.groupby(["kode_bps", "provinsi", "nama_kab"])[SEMUA_FITUR].mean()
    tabel_rata = tabel_rata.reset_index()

    tabel_crosswalk = pd.read_csv(FILE_CROSSWALK)[["kode_bps", "gid2"]]
    tabel_titik = pd.read_csv(FILE_TITIK)[["kode_bps", "lat", "lon"]]
    tabel_rata = tabel_rata.merge(tabel_crosswalk, on="kode_bps", how="left")
    tabel_rata = tabel_rata.merge(tabel_titik, on="kode_bps", how="left")

    tabel_wide = tabel_wide.set_index("kode_bps")
    tabel_wide = tabel_wide.loc[tabel_rata["kode_bps"]]
    tabel_wide = tabel_wide.reset_index()

    return {
        "panel": tabel_panel,
        "wide": tabel_wide,
        "rata": tabel_rata,
        "tahun": daftar_tahun,
        "sumber": sumber,
        "cache": {},
    }


def muat_data_default():
    tabel = pd.read_excel(FILE_PANEL, sheet_name="panel_regresi")
    tabel = cek_dan_rapikan(tabel)
    data_default.update(pasang_data(tabel, "default"))


def muat_data_upload(kode_sesi, isi_file, nama_file):
    try:
        if nama_file.lower().endswith(".csv"):
            tabel = pd.read_csv(io.BytesIO(isi_file))
        else:
            tabel = pd.read_excel(io.BytesIO(isi_file))
    except Exception:
        raise ValueError("File tidak dapat dibaca.")

    tabel = cek_dan_rapikan(tabel)
    data_upload[kode_sesi] = pasang_data(tabel, nama_file)
    catat_pakai(kode_sesi)

    daftar_sesi_dibuang = []
    while len(data_upload) > BATAS_JUMLAH_UPLOAD:
        sesi_paling_lama = None
        waktu_paling_lama = None
        for kode in data_upload:
            waktu = terakhir_dipakai.get(kode, 0)
            if waktu_paling_lama is None or waktu < waktu_paling_lama:
                waktu_paling_lama = waktu
                sesi_paling_lama = kode

        data_upload.pop(sesi_paling_lama)
        daftar_sesi_dibuang.append(sesi_paling_lama)

    return daftar_sesi_dibuang


def hapus_upload(kode_sesi):
    data_upload.pop(kode_sesi, None)


def ringkasan(data_dipakai):
    tabel_panel = data_dipakai["panel"]
    jumlah_kolom_wide = data_dipakai["wide"].shape[1] - 1
    return {
        "sumber": data_dipakai["sumber"],
        "n_kabupaten": int(tabel_panel["kode_bps"].nunique()),
        "n_provinsi": int(tabel_panel["provinsi"].nunique()),
        "n_observasi": int(len(tabel_panel)),
        "tahun": data_dipakai["tahun"],
        "n_kolom_wide": int(jumlah_kolom_wide),
    }


def bikin_template():
    from openpyxl.styles import Font, PatternFill

    tabel_contoh = data_default["panel"][KOLOM_WAJIB].head(1).round(2)

    aturan = [
        ["CARA MENGISI"],
        ["1. Isi data di sheet 'Data' mulai baris 2. Jangan ubah nama kolom."],
        ["2. Satu baris = satu kabupaten/kota pada satu tahun."],
        ["3. Tidak boleh ada sel kosong. Nilai 0 boleh."],
        ["4. Semua kabupaten harus punya tahun yang sama, minimal 2 tahun."],
        ["5. Minimal 100 kabupaten/kota."],
        ["6. Simpan sebagai .xlsx atau .csv (maks. 20 MB), lalu unggah di halaman Data."],
        [],
        ["CONTOH 1 BARIS"],
    ]

    kamus_kolom = [
        ["KOLOM", "Arti", "Satuan"],
        ["kode_bps", "Kode wilayah BPS kabupaten/kota", "-"],
        ["provinsi", "Nama provinsi", "-"],
        ["nama_kab", "Nama kabupaten/kota", "-"],
        ["tahun", "Tahun data", "-"],
    ]
    for nama_kolom in SEMUA_FITUR:
        nama_panjang = NAMA_FITUR[nama_kolom][0]
        satuan = NAMA_FITUR[nama_kolom][1]
        kamus_kolom.append([nama_kolom, nama_panjang, satuan])

    warna_hijau = PatternFill("solid", fgColor="1E3B2F")
    huruf_putih_tebal = Font(bold=True, color="FFFFFF")

    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as penulis_excel:
        tabel_kosong = pd.DataFrame(columns=KOLOM_WAJIB)
        tabel_kosong.to_excel(penulis_excel, sheet_name="Data", index=False)

        pd.DataFrame(aturan).to_excel(penulis_excel, sheet_name="Petunjuk", index=False, header=False)
        tabel_contoh.to_excel(penulis_excel, sheet_name="Petunjuk", index=False, startrow=9)
        pd.DataFrame(kamus_kolom).to_excel(penulis_excel, sheet_name="Petunjuk", index=False, header=False, startrow=12)

        sheet_data = penulis_excel.sheets["Data"]
        for sel in sheet_data[1]:
            sel.fill = warna_hijau
            sel.font = huruf_putih_tebal
            sheet_data.column_dimensions[sel.column_letter].width = 18
        sheet_data.freeze_panes = "A2"

        sheet_petunjuk = penulis_excel.sheets["Petunjuk"]

        sheet_petunjuk.cell(row=1, column=1).font = Font(bold=True, size=12)
        sheet_petunjuk.cell(row=9, column=1).font = Font(bold=True, size=12)

        for sel in sheet_petunjuk[10]:
            sel.fill = warna_hijau
            sel.font = huruf_putih_tebal
        for sel in sheet_petunjuk[13]:
            sel.fill = warna_hijau
            sel.font = huruf_putih_tebal

        for sel in sheet_petunjuk[10]:
            sheet_petunjuk.column_dimensions[sel.column_letter].width = 18
        sheet_petunjuk.column_dimensions["B"].width = 32

    return buffer.getvalue()
