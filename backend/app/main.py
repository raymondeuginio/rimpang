import threading
import uuid
from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app import clustering, data, regresi

app = FastAPI(title="RIMPANG - Dashboard Analitik Meteorologi dan Panen Jahe")

data.muat_data_default()

clustering_terakhir = {}

BATAS_UKURAN_FILE = 20 * 1024 * 1024


@app.middleware("http")
async def kasih_session(request: Request, call_next):
    kode_sesi = request.cookies.get("sesi")

    pengunjung_baru = False
    if kode_sesi is None:
        pengunjung_baru = True
        kode_sesi = uuid.uuid4().hex

    request.state.sesi = kode_sesi

    data.catat_pakai(kode_sesi)

    daftar_sesi_dihapus = data.bersihkan_kedaluwarsa()
    for sesi_dihapus in daftar_sesi_dihapus:
        clustering_terakhir.pop(sesi_dihapus, None)

    respon = await call_next(request)

    if pengunjung_baru:
        respon.set_cookie("sesi", kode_sesi, httponly=True, samesite="lax")
    return respon


def data_pengunjung(request):
    return data.ambil_data(request.state.sesi)


@app.get("/api/health")
def api_health(request: Request):
    data_dipakai = data_pengunjung(request)
    return {"status": "ok", "sumber_data": data_dipakai["sumber"], "tahun": data_dipakai["tahun"]}


@app.get("/api/data/ringkasan")
def api_ringkasan(request: Request):
    return data.ringkasan(data_pengunjung(request))


@app.get("/api/data/panel")
def api_panel(request: Request):
    tabel_panel = data_pengunjung(request)["panel"]
    return tabel_panel.to_dict(orient="records")


@app.get("/api/data/wide")
def api_wide(request: Request):
    data_dipakai = data_pengunjung(request)
    tabel_nama = data_dipakai["rata"][["kode_bps", "provinsi", "nama_kab"]]
    tabel_gabung = tabel_nama.merge(data_dipakai["wide"], on="kode_bps")
    return {
        "kolom": list(tabel_gabung.columns),
        "baris": tabel_gabung.to_dict(orient="records"),
    }


@app.get("/api/data/template")
def api_template():
    isi_file = data.bikin_template()
    return Response(
        isi_file,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="template_data_panel.xlsx"'},
    )


@app.post("/api/data/upload")
async def api_upload(request: Request, file: UploadFile = File(...)):
    kode_sesi = request.state.sesi
    nama_file = file.filename.lower()

    format_benar = nama_file.endswith(".xlsx") or nama_file.endswith(".xls") or nama_file.endswith(".csv")
    if not format_benar:
        raise HTTPException(400, "Format file harus .xlsx atau .csv.")

    isi_file = await file.read()
    if len(isi_file) > BATAS_UKURAN_FILE:
        raise HTTPException(400, "Ukuran file melebihi 20 MB.")

    try:
        daftar_sesi_dibuang = data.muat_data_upload(kode_sesi, isi_file, file.filename)
    except ValueError as kesalahan:
        raise HTTPException(400, str(kesalahan))
    except Exception:
        raise HTTPException(400, "File tidak dapat dibaca.")

    clustering_terakhir.pop(kode_sesi, None)

    for sesi_dibuang in daftar_sesi_dibuang:
        clustering_terakhir.pop(sesi_dibuang, None)

    return data.ringkasan(data.ambil_data(kode_sesi))


@app.post("/api/data/reset")
def api_reset(request: Request):
    kode_sesi = request.state.sesi
    data.hapus_upload(kode_sesi)
    clustering_terakhir.pop(kode_sesi, None)
    return data.ringkasan(data.ambil_data(kode_sesi))


@app.get("/api/geojson")
def api_geojson():
    return FileResponse(data.FILE_GEOJSON, media_type="application/geo+json")


def clustering_pakai_cache(data_dipakai, fitur_dari_user, k_dari_user):
    fitur_rapi = clustering.urutkan_fitur(fitur_dari_user)
    kunci_cache = ("clustering", tuple(fitur_rapi), k_dari_user)

    if kunci_cache not in data_dipakai["cache"]:
        data_dipakai["cache"][kunci_cache] = clustering.jalankan_clustering(data_dipakai, fitur_rapi, k_dari_user)
    return data_dipakai["cache"][kunci_cache]


def regresi_pakai_cache(data_dipakai, mode, info_clustering=None):
    if mode == "nasional":
        kunci_cache = ("regresi", "nasional")
        if kunci_cache not in data_dipakai["cache"]:
            data_dipakai["cache"][kunci_cache] = regresi.jalankan_regresi(data_dipakai, "nasional")
    else:
        kunci_cache = ("regresi", "klaster", tuple(info_clustering["fitur"]), info_clustering["k"])
        if kunci_cache not in data_dipakai["cache"]:
            data_dipakai["cache"][kunci_cache] = regresi.jalankan_regresi(
                data_dipakai, "klaster", info_clustering["label"]
            )
    return data_dipakai["cache"][kunci_cache]


def ambil_label_klaster(hasil_clustering):
    label_per_kode = {}
    for wilayah in hasil_clustering["wilayah"]:
        label_per_kode[wilayah["kode_bps"]] = wilayah["klaster"]
    return label_per_kode


class InputClustering(BaseModel):
    fitur: list[str] = data.SEMUA_FITUR
    k: int | None = None


def jalankan_dan_simpan_clustering(request, fitur_dari_user, k_dari_user):
    hasil = clustering_pakai_cache(data_pengunjung(request), fitur_dari_user, k_dari_user)
    clustering_terakhir[request.state.sesi] = {
        "label": ambil_label_klaster(hasil),
        "K": hasil["K"],
        "k": k_dari_user,
        "fitur": hasil["fitur"],
    }
    return hasil


@app.post("/api/cluster")
def api_cluster(masukan: InputClustering, request: Request):
    try:
        return jalankan_dan_simpan_clustering(request, masukan.fitur, masukan.k)
    except ValueError as kesalahan:
        raise HTTPException(400, str(kesalahan))


class InputRegresi(BaseModel):
    mode: str = "nasional"


@app.post("/api/regress")
def api_regress(masukan: InputRegresi, request: Request):
    data_dipakai = data_pengunjung(request)
    kode_sesi = request.state.sesi

    if masukan.mode != "klaster":
        return regresi_pakai_cache(data_dipakai, "nasional")

    if kode_sesi not in clustering_terakhir:
        jalankan_dan_simpan_clustering(request, data.SEMUA_FITUR, None)
    info_clustering = clustering_terakhir[kode_sesi]

    hasil = regresi_pakai_cache(data_dipakai, "klaster", info_clustering)
    hasil["info_klaster"] = {"K": info_clustering["K"], "fitur": info_clustering["fitur"]}
    return hasil


def pemanasan():
    data_dipakai = data.data_default
    hasil_clustering = clustering_pakai_cache(data_dipakai, data.SEMUA_FITUR, None)
    regresi_pakai_cache(data_dipakai, "nasional")

    info_clustering = {
        "label": ambil_label_klaster(hasil_clustering),
        "fitur": hasil_clustering["fitur"],
        "k": None,
    }
    regresi_pakai_cache(data_dipakai, "klaster", info_clustering)
    print("Pemanasan selesai: hasil default sudah siap.")


threading.Thread(target=pemanasan, daemon=True).start()


app.mount("/", StaticFiles(directory=data.FOLDER_FRONTEND, html=True), name="frontend")
