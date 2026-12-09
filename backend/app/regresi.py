import warnings

from linearmodels.panel import PanelOLS, RandomEffects
from scipy import stats

from app.data import FITUR_JAHE, FITUR_METEO, NAMA_FITUR

ALPHA = 0.05


def uji_hausman(hasil_fem, hasil_rem, nama_x):
    selisih_koefisien = hasil_fem.params[nama_x] - hasil_rem.params[nama_x]
    selisih_varians = hasil_fem.cov.loc[nama_x, nama_x] - hasil_rem.cov.loc[nama_x, nama_x]

    if not selisih_varians > 0:
        return None

    statistik_h = selisih_koefisien**2 / selisih_varians
    p_value = stats.chi2.sf(statistik_h, 1)
    return float(p_value)


def regresi_satu_pasangan(tabel_panel, nama_y, nama_x):
    tabel = tabel_panel[["kode_bps", "tahun", nama_y, nama_x]].set_index(["kode_bps", "tahun"])
    tabel["const"] = 1.0

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        hasil_fem = PanelOLS(tabel[nama_y], tabel[["const", nama_x]], entity_effects=True).fit()
        hasil_rem = RandomEffects(tabel[nama_y], tabel[["const", nama_x]]).fit()

    p_hausman = uji_hausman(hasil_fem, hasil_rem, nama_x)

    if p_hausman is not None and p_hausman >= ALPHA:
        model_terpilih = "REM"
        hasil_terpilih = hasil_rem
    else:
        model_terpilih = "FEM"
        hasil_terpilih = hasil_fem

    koefisien = float(hasil_terpilih.params[nama_x])
    p_value = float(hasil_terpilih.pvalues[nama_x])

    hasil = {
        "y": nama_y,
        "x": nama_x,
        "model": model_terpilih,
        "fem_beta": float(hasil_fem.params[nama_x]),
        "fem_p": float(hasil_fem.pvalues[nama_x]),
        "rem_beta": float(hasil_rem.params[nama_x]),
        "rem_p": float(hasil_rem.pvalues[nama_x]),
        "hausman_p": p_hausman,
        "beta": koefisien,
        "p": p_value,
        "t": float(hasil_terpilih.tstats[nama_x]),
        "signifikan": p_value < ALPHA,
    }
    hasil["penjelasan"] = jelaskan(hasil)
    return hasil


def angka(nilai, desimal=2):
    teks = f"{nilai:,.{desimal}f}"
    teks = teks.replace(",", "#")
    teks = teks.replace(".", ",")
    teks = teks.replace("#", ".")
    return teks


def tulis_p(p_value):
    if p_value < 0.001:
        return "p < 0,001"
    return "p = " + angka(p_value, 3)


def jelaskan(hasil):
    nama_y = NAMA_FITUR[hasil["y"]][0].lower()
    satuan_y = NAMA_FITUR[hasil["y"]][1]
    nama_x = NAMA_FITUR[hasil["x"]][0].lower()
    satuan_x = NAMA_FITUR[hasil["x"]][1]
    koefisien = hasil["beta"]
    koefisien_positif = koefisien > 0

    if hasil["hausman_p"] is None:
        teks_model = "Uji Hausman tidak bisa dihitung, jadi dipakai FEM."
    elif hasil["model"] == "FEM":
        teks_model = f"Uji Hausman: {tulis_p(hasil['hausman_p'])}, di bawah 0,05 → " "H0 ditolak → FEM yang dipakai."
    else:
        teks_model = (
            f"Uji Hausman: {tulis_p(hasil['hausman_p'])}, tidak di bawah 0,05 → " "H0 tidak ditolak → REM yang dipakai."
        )

    if koefisien_positif:
        tanda = "positif"
    else:
        tanda = "negatif"

    if not hasil["signifikan"]:
        teks_arah = f"Tandanya {tanda}, tapi karena tidak signifikan arah ini belum bisa disimpulkan."
    elif koefisien_positif:
        teks_arah = f"Tandanya positif, artinya searah: makin tinggi {nama_x}, " f"{nama_y} cenderung makin tinggi."
    else:
        teks_arah = (
            f"Tandanya negatif, artinya berlawanan arah: makin tinggi {nama_x}, " f"{nama_y} cenderung makin rendah."
        )
    teks_koefisien = f"Koefisien β = {angka(koefisien)} {satuan_y} per {satuan_x}. {teks_arah}"

    if hasil["signifikan"]:
        teks_signifikan = (
            f"Uji t: t = {angka(hasil['t'])}, {tulis_p(hasil['p'])}, di bawah 0,05 → signifikan. "
            "Artinya ada cukup bukti statistik bahwa kedua variabel berelasi "
            "(relasi statistik, bukan bukti sebab-akibat)."
        )
    else:
        teks_signifikan = (
            f"Uji t: t = {angka(hasil['t'])}, {tulis_p(hasil['p'])}, tidak di bawah 0,05 → tidak signifikan. "
            "Artinya belum cukup bukti bahwa kedua variabel berelasi."
        )

    besar_koefisien = angka(abs(koefisien))
    if not hasil["signifikan"]:
        teks_cara_baca = (
            "Karena tidak signifikan, koefisien ini tidak ditafsirkan: " "arah dan besarnya bisa saja cuma kebetulan."
        )
    elif hasil["model"] == "FEM":
        if koefisien_positif:
            kata_arah = "naik"
        else:
            kata_arah = "turun"
        teks_cara_baca = (
            f"FEM dibaca di dalam kabupaten yang sama dari tahun ke tahun: tahun dengan {nama_x} 1 {satuan_x} "
            f"lebih tinggi dari biasanya sejalan dengan {nama_y} {kata_arah} sekitar {besar_koefisien} {satuan_y}."
        )
    else:
        if koefisien_positif:
            kata_arah = "lebih tinggi"
        else:
            kata_arah = "lebih rendah"
        teks_cara_baca = (
            f"REM terutama dibaca sebagai perbandingan antarkabupaten: kabupaten dengan {nama_x} 1 {satuan_x} "
            f"lebih tinggi cenderung punya {nama_y} sekitar {besar_koefisien} {satuan_y} {kata_arah}."
        )

    return {
        "model": teks_model,
        "koefisien": teks_koefisien,
        "signifikan": teks_signifikan,
        "cara_baca": teks_cara_baca,
    }


def regresi_14_pasangan(tabel_panel, nama_cakupan):
    daftar_hasil = []
    for nama_y in FITUR_JAHE:
        for nama_x in FITUR_METEO:
            hasil = regresi_satu_pasangan(tabel_panel, nama_y, nama_x)
            hasil["cakupan"] = nama_cakupan
            daftar_hasil.append(hasil)
    return daftar_hasil


def jalankan_regresi(data_dipakai, mode="nasional", label_klaster=None):
    tabel_panel = data_dipakai["panel"]
    semua_hasil = []

    if mode == "nasional":
        semua_hasil = regresi_14_pasangan(tabel_panel, "Nasional")

    else:
        tabel_panel = tabel_panel.copy()
        tabel_panel["klaster"] = tabel_panel["kode_bps"].map(label_klaster)
        daftar_id_klaster = sorted(tabel_panel["klaster"].dropna().unique())

        for id_klaster in daftar_id_klaster:
            tabel_klaster_ini = tabel_panel[tabel_panel["klaster"] == id_klaster]

            if tabel_klaster_ini["kode_bps"].nunique() < 3:
                continue

            hasil_klaster_ini = regresi_14_pasangan(tabel_klaster_ini, f"Klaster {int(id_klaster)}")
            for hasil in hasil_klaster_ini:
                semua_hasil.append(hasil)

    return {"mode": mode, "hasil": semua_hasil, "nama_fitur": NAMA_FITUR}
