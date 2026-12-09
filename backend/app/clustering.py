import numpy as np
from sklearn.metrics import davies_bouldin_score, silhouette_score
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import StandardScaler

from app.data import NAMA_FITUR, SEMUA_FITUR

K_TERKECIL = 2
K_TERBESAR = 10


def latih_gmm(data_zscore, jumlah_klaster):
    model = GaussianMixture(
        n_components=jumlah_klaster,
        covariance_type="full",
        init_params="kmeans",
        n_init=10,
        max_iter=500,
        tol=1e-3,
        reg_covar=1e-6,
        random_state=42,
    )
    model.fit(data_zscore)
    return model


def urutkan_fitur(fitur_dari_user):
    fitur_rapi = []
    for nama_fitur in SEMUA_FITUR:
        if nama_fitur in fitur_dari_user:
            fitur_rapi.append(nama_fitur)
    return fitur_rapi


def hitung_kotak(daftar_nilai):
    q1 = np.percentile(daftar_nilai, 25)
    median = np.percentile(daftar_nilai, 50)
    q3 = np.percentile(daftar_nilai, 75)

    iqr = q3 - q1
    batas_bawah = q1 - 1.5 * iqr
    batas_atas = q3 + 1.5 * iqr

    nilai_normal = []
    nilai_pencilan = []
    for nilai in daftar_nilai:
        if nilai < batas_bawah or nilai > batas_atas:
            nilai_pencilan.append(float(nilai))
        else:
            nilai_normal.append(float(nilai))

    kumis_bawah = min(min(nilai_normal), q1)
    kumis_atas = max(max(nilai_normal), q3)

    return {
        "kumis_bawah": float(kumis_bawah),
        "q1": float(q1),
        "median": float(median),
        "q3": float(q3),
        "kumis_atas": float(kumis_atas),
        "pencilan": nilai_pencilan,
    }


def jalankan_clustering(data_dipakai, fitur_dari_user, k_dari_user=None):
    fitur_dipilih = urutkan_fitur(fitur_dari_user)
    if len(fitur_dipilih) < 2:
        raise ValueError("Pilih minimal dua fitur untuk menjalankan klasterisasi.")

    return hitung(data_dipakai, fitur_dipilih, k_dari_user)


def hitung(data_dipakai, fitur_dipilih, k_dari_user):
    tabel_wide = data_dipakai["wide"]
    tabel_rata = data_dipakai["rata"]
    tabel_panel = data_dipakai["panel"]
    daftar_tahun = data_dipakai["tahun"]

    kolom_dipakai = []
    for nama_fitur in fitur_dipilih:
        for tahun in daftar_tahun:
            kolom_dipakai.append(nama_fitur + "_" + str(tahun))

    data_zscore = StandardScaler().fit_transform(tabel_wide[kolom_dipakai])

    if k_dari_user is None or k_dari_user == 0:
        k_otomatis = True
        bic_terkecil = None
        jumlah_klaster = None
        for k_coba in range(K_TERKECIL, K_TERBESAR + 1):
            model_coba = latih_gmm(data_zscore, k_coba)
            bic_coba = model_coba.bic(data_zscore)
            if bic_terkecil is None or bic_coba < bic_terkecil:
                bic_terkecil = bic_coba
                jumlah_klaster = k_coba
    else:
        k_otomatis = False
        jumlah_klaster = k_dari_user

    model_gmm = latih_gmm(data_zscore, jumlah_klaster)
    label_klaster = model_gmm.predict(data_zscore)
    probabilitas = model_gmm.predict_proba(data_zscore)

    nilai_bic = float(model_gmm.bic(data_zscore))
    nilai_silhouette = float(silhouette_score(data_zscore, label_klaster))
    nilai_dbi = float(davies_bouldin_score(data_zscore, label_klaster))

    daftar_id_klaster = sorted(set(label_klaster))

    klaster_per_kode = {}
    for i in range(len(tabel_rata)):
        kode_bps = tabel_rata["kode_bps"].iloc[i]
        klaster_per_kode[kode_bps] = label_klaster[i]
    tabel_panel = tabel_panel.copy()
    tabel_panel["klaster"] = tabel_panel["kode_bps"].map(klaster_per_kode)

    rata_per_klaster = tabel_panel.groupby("klaster")[SEMUA_FITUR].mean()
    rata_semua_kabupaten = tabel_panel[SEMUA_FITUR].mean()

    daftar_klaster = []
    for id_klaster in daftar_id_klaster:
        anggota = tabel_rata[label_klaster == id_klaster]
        anggota = anggota.sort_values("produksi", ascending=False)

        rata_fitur = {}
        for nama_fitur in SEMUA_FITUR:
            rata_fitur[nama_fitur] = float(rata_per_klaster.loc[id_klaster, nama_fitur])

        daftar_klaster.append(
            {
                "id": int(id_klaster),
                "n": int(len(anggota)),
                "rata": rata_fitur,
                "observasi": bikin_observasi(id_klaster, rata_per_klaster, rata_semua_kabupaten),
                "produsen_teratas": anggota["nama_kab"].head(5).tolist(),
            }
        )

    rata_per_klaster_per_tahun = tabel_panel.groupby(["klaster", "tahun"])[SEMUA_FITUR].mean()
    tren = {"tahun": daftar_tahun, "fitur": {}}
    for nama_fitur in SEMUA_FITUR:
        tren["fitur"][nama_fitur] = {}
        for id_klaster in daftar_id_klaster:
            nilai_per_tahun = []
            for tahun in daftar_tahun:
                nilai = rata_per_klaster_per_tahun.loc[(id_klaster, tahun), nama_fitur]
                nilai_per_tahun.append(float(nilai))
            tren["fitur"][nama_fitur][int(id_klaster)] = nilai_per_tahun

    boxplot = {}
    for nama_fitur in SEMUA_FITUR:
        boxplot[nama_fitur] = {}
        for id_klaster in daftar_id_klaster:
            kotak_per_tahun = []
            for tahun in daftar_tahun:
                pilih_klaster = tabel_panel["klaster"] == id_klaster
                pilih_tahun = tabel_panel["tahun"] == tahun
                nilai_kabupaten = tabel_panel[pilih_klaster & pilih_tahun][nama_fitur].tolist()
                kotak_per_tahun.append(hitung_kotak(nilai_kabupaten))
            boxplot[nama_fitur][int(id_klaster)] = kotak_per_tahun

    daftar_wilayah = []
    for i in range(len(tabel_rata)):
        baris = tabel_rata.iloc[i]

        gid2 = None
        if isinstance(baris["gid2"], str):
            gid2 = baris["gid2"]

        lat = None
        if not np.isnan(baris["lat"]):
            lat = float(baris["lat"])
        lon = None
        if not np.isnan(baris["lon"]):
            lon = float(baris["lon"])

        daftar_prob = []
        for peluang in probabilitas[i]:
            daftar_prob.append(round(float(peluang), 4))

        nilai_fitur = {}
        for nama_fitur in SEMUA_FITUR:
            nilai_fitur[nama_fitur] = float(baris[nama_fitur])

        daftar_wilayah.append(
            {
                "kode_bps": int(baris["kode_bps"]),
                "nama_kab": baris["nama_kab"],
                "provinsi": baris["provinsi"],
                "gid2": gid2,
                "lat": lat,
                "lon": lon,
                "klaster": int(label_klaster[i]),
                "prob": daftar_prob,
                "nilai": nilai_fitur,
            }
        )

    return {
        "fitur": fitur_dipilih,
        "n_kolom": len(kolom_dipakai),
        "N": int(len(data_zscore)),
        "K": int(jumlah_klaster),
        "k_otomatis": k_otomatis,
        "bic": nilai_bic,
        "silhouette": nilai_silhouette,
        "dbi": nilai_dbi,
        "tren": tren,
        "boxplot": boxplot,
        "klaster": daftar_klaster,
        "wilayah": daftar_wilayah,
        "nama_fitur": NAMA_FITUR,
    }


def banding(id_klaster, nama_fitur, rata_per_klaster, rata_semua_kabupaten, kata_kalau_tinggi, kata_kalau_rendah):
    if rata_per_klaster.loc[id_klaster, nama_fitur] > rata_semua_kabupaten[nama_fitur]:
        return kata_kalau_tinggi
    else:
        return kata_kalau_rendah


def bikin_observasi(id_klaster, rata_per_klaster, rata_semua_kabupaten):
    kata_suhu = banding(id_klaster, "suhu_rata", rata_per_klaster, rata_semua_kabupaten, "lebih hangat", "lebih sejuk")
    kata_hujan = banding(
        id_klaster, "curah_hujan_total", rata_per_klaster, rata_semua_kabupaten, "lebih basah", "lebih kering"
    )
    kata_produksi = banding(
        id_klaster,
        "produksi",
        rata_per_klaster,
        rata_semua_kabupaten,
        "produksi jahe lebih tinggi",
        "produksi jahe lebih rendah",
    )
    kata_luas = banding(
        id_klaster,
        "luas_panen",
        rata_per_klaster,
        rata_semua_kabupaten,
        "luas panen lebih besar",
        "luas panen lebih kecil",
    )

    kalimat_meteo = kata_suhu + " dan " + kata_hujan
    kalimat_panen = kata_produksi + " serta " + kata_luas
    return (
        "Dibanding rata-rata semua kabupaten, klaster ini cenderung "
        + kalimat_meteo
        + ", dengan "
        + kalimat_panen
        + "."
    )
