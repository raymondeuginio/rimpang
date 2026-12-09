let jenisTabel = "panel";
let dataPanel = null;
let dataWide = null;

const BATAS_BARIS_TAMPIL = 500;

async function muatRingkasan() {
  const ringkasan = await api("/api/data/ringkasan");
  const tahunAwal = ringkasan.tahun[0];
  const tahunAkhir = ringkasan.tahun[ringkasan.tahun.length - 1];

  document.getElementById("m-kab").textContent = ringkasan.n_kabupaten;
  document.getElementById("m-prov").textContent = ringkasan.n_provinsi;
  document.getElementById("m-obs").textContent = ringkasan.n_observasi.toLocaleString("id-ID");
  document.getElementById("m-tahun").textContent = tahunAwal + "–" + tahunAkhir;
  document.getElementById("m-wide").textContent = ringkasan.n_kolom_wide;

  if (ringkasan.sumber === "default") {
    document.getElementById("sumber").textContent = "data default skripsi";
  } else {
    document.getElementById("sumber").textContent = ringkasan.sumber;
  }
}

function tandaiTabAktif() {
  const semuaTombolTab = document.querySelectorAll("#tab button");
  for (const tombol of semuaTombolTab) {
    if (tombol.dataset.jenis === jenisTabel) {
      tombol.classList.add("aktif");
    } else {
      tombol.classList.remove("aktif");
    }
  }
}

async function tampilTabel() {
  tandaiTabAktif();

  let daftarBaris;
  let daftarKolom;

  if (jenisTabel === "panel") {
    if (dataPanel === null) {
      dataPanel = await api("/api/data/panel");
    }
    daftarBaris = dataPanel;
    daftarKolom = Object.keys(dataPanel[0]);
    document.getElementById("ket-tabel").textContent =
      "1 baris = 1 kabupaten-tahun · satuan asli (produksi ton, luas panen m²)";
  } else {
    if (dataWide === null) {
      dataWide = await api("/api/data/wide");
    }
    daftarBaris = dataWide.baris;
    daftarKolom = dataWide.kolom;
    document.getElementById("ket-tabel").textContent =
      "1 baris = 1 kabupaten · kolom variabel_tahun (sebelum Z-score)";
  }

  const kataCari = document.getElementById("cari").value.toLowerCase();
  if (kataCari !== "") {
    const barisCocok = [];
    for (const baris of daftarBaris) {
      const teksBaris = (baris.nama_kab + " " + baris.provinsi).toLowerCase();
      if (teksBaris.includes(kataCari)) {
        barisCocok.push(baris);
      }
    }
    daftarBaris = barisCocok;
  }

  let isiHtml = "<thead><tr>";
  for (const kolom of daftarKolom) {
    isiHtml += `<th>${kolom}</th>`;
  }
  isiHtml += "</tr></thead><tbody>";

  let jumlahBaris = daftarBaris.length;
  if (jumlahBaris > BATAS_BARIS_TAMPIL) {
    jumlahBaris = BATAS_BARIS_TAMPIL;
  }

  for (let i = 0; i < jumlahBaris; i++) {
    const baris = daftarBaris[i];
    isiHtml += "<tr>";
    for (const kolom of daftarKolom) {
      const nilai = baris[kolom];
      if (kolom === "kode_bps" || kolom === "tahun" || typeof nilai !== "number") {
        isiHtml += `<td>${nilai}</td>`;
      } else {
        isiHtml += `<td class="angka">${angkaAuto(nilai)}</td>`;
      }
    }
    isiHtml += "</tr>";
  }
  isiHtml += "</tbody>";

  document.getElementById("tabel").innerHTML = isiHtml;
}

const semuaTombolTab = document.querySelectorAll("#tab button");
for (const tombol of semuaTombolTab) {
  tombol.onclick = function () {
    jenisTabel = tombol.dataset.jenis;
    tampilTabel();
  };
}

document.getElementById("cari").oninput = tampilTabel;

function tampilError(pesan) {
  const kotakStatus = document.getElementById("status");
  kotakStatus.className = "status error";
  kotakStatus.textContent = pesan;
}

document.getElementById("btn-upload").onclick = async function () {
  const file = document.getElementById("file").files[0];
  if (!file) {
    tampilError("Pilih file dulu.");
    return;
  }

  const formulir = new FormData();
  formulir.append("file", file);

  loading(true, "Mengecek dan memuat data…");
  try {
    const respon = await fetch("/api/data/upload", { method: "POST", body: formulir });
    const hasil = await respon.json();
    if (!respon.ok) {
      throw new Error(hasil.detail);
    }
    location.reload();
  } catch (kesalahan) {
    tampilError("Gagal: " + kesalahan.message);
  } finally {
    loading(false);
  }
};

document.getElementById("btn-reset").onclick = async function () {
  await api("/api/data/reset", {});
  location.reload();
};

async function mulai() {
  try {
    await muatRingkasan();
    await tampilTabel();
  } catch (kesalahan) {
    document.getElementById("ket-tabel").textContent = "Server belum jalan: " + kesalahan.message;
  }
}
mulai();
