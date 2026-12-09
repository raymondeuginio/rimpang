const FITUR_METEO = ["suhu_rata", "suhu_maks", "suhu_min", "rh_rata", "curah_hujan_total", "radiasi_total", "kelembapan_tanah"];
const FITUR_JAHE = ["produksi", "luas_panen"];
const SEMUA_FITUR = FITUR_METEO.concat(FITUR_JAHE);

const WARNA_TIDAK_ADA_DATA = "#d3d3d3";

let hasilClustering = null;
let lapisanPeta = null;
let legenda = null;
let grafikTren = null;
let jenisGrafik = "garis";
let dataGeojson = null;

let isiCheckbox = "";
for (const fitur of SEMUA_FITUR) {
  isiCheckbox += `<label class="cek"><input type="checkbox" value="${fitur}" checked> ${fitur}</label>`;
}
document.getElementById("daftar-fitur").innerHTML = isiCheckbox;

for (let k = 2; k <= 10; k++) {
  document.getElementById("pilih-k").add(new Option("K = " + k, k));
}

function ambilFiturDipilih() {
  const semuaCheckbox = document.querySelectorAll("#daftar-fitur input");
  const fiturDipilih = [];
  for (const checkbox of semuaCheckbox) {
    if (checkbox.checked) {
      fiturDipilih.push(checkbox.value);
    }
  }
  return fiturDipilih;
}

document.getElementById("btn-semua").onclick = function () {
  const semuaCheckbox = document.querySelectorAll("#daftar-fitur input");
  for (const checkbox of semuaCheckbox) {
    checkbox.checked = true;
  }
};

document.getElementById("btn-meteo").onclick = function () {
  const semuaCheckbox = document.querySelectorAll("#daftar-fitur input");
  for (const checkbox of semuaCheckbox) {
    if (FITUR_METEO.includes(checkbox.value)) {
      checkbox.checked = true;
    } else {
      checkbox.checked = false;
    }
  }
};

async function pakaiVariabelSignifikan() {
  const kotakStatus = document.getElementById("status");
  kotakStatus.className = "status";
  kotakStatus.textContent = "";
  loading(true, "Mengambil hasil regresi nasional…");

  try {
    const regresiNasional = await api("/api/regress", { mode: "nasional" });

    const meteoSignifikan = [];
    for (const fitur of FITUR_METEO) {
      for (const baris of regresiNasional.hasil) {
        if (baris.x === fitur && baris.signifikan) {
          meteoSignifikan.push(fitur);
          break;
        }
      }
    }

    if (meteoSignifikan.length === 0) {
      tampilError("Tidak ada variabel meteorologi yang signifikan.");
      return;
    }

    const fiturDipakai = meteoSignifikan.concat(FITUR_JAHE);
    const semuaCheckbox = document.querySelectorAll("#daftar-fitur input");
    for (const checkbox of semuaCheckbox) {
      checkbox.checked = fiturDipakai.includes(checkbox.value);
    }
    kotakStatus.textContent = "Fitur sudah dicentang sesuai hasil regresi nasional. Tekan \"Jalankan GMM\".";
  } catch (kesalahan) {
    tampilError("Gagal: " + kesalahan.message);
  } finally {
    loading(false);
  }
}
document.getElementById("btn-signifikan").onclick = pakaiVariabelSignifikan;

const peta = L.map("peta", { attributionControl: false, zoomControl: false, zoomSnap: 0.25 });
peta.setView([-2.5, 118], 4.6);

L.control.zoom({ position: "bottomright" }).addTo(peta);

function labelGrid(lat, lon, teks) {
  const ikon = L.divIcon({ className: "label-grid", html: teks, iconSize: [44, 14] });
  L.marker([lat, lon], { icon: ikon, interactive: false }).addTo(peta);
}

const GAYA_GARIS_GRID = { color: "#9aa3ad", weight: 0.6, dashArray: "3 4", interactive: false };

for (let lon = 95; lon <= 140; lon += 5) {
  L.polyline([[-12, lon], [7, lon]], GAYA_GARIS_GRID).addTo(peta);
  labelGrid(-11.6, lon, lon + "°E");
}

for (let lat = -9; lat <= 6; lat += 3) {
  L.polyline([[lat, 93], [lat, 142]], GAYA_GARIS_GRID).addTo(peta);

  let teksLintang;
  if (lat < 0) {
    teksLintang = (-lat) + "°S";
  } else if (lat > 0) {
    teksLintang = lat + "°N";
  } else {
    teksLintang = "0°";
  }
  labelGrid(lat, 93.6, teksLintang);
}

const panahUtara = L.control({ position: "topright" });
panahUtara.onAdd = function () {
  const kotak = L.DomUtil.create("div", "panah-utara");
  kotak.innerHTML = "&#11014;<br>N";
  return kotak;
};
panahUtara.addTo(peta);

L.control.scale({ imperial: false, position: "bottomleft" }).addTo(peta);

async function muatGeojson() {
  const respon = await fetch("/api/geojson");
  dataGeojson = await respon.json();
}
const geojsonSiap = muatGeojson();

function barisTabelPopup(wilayah, daftarFitur) {
  let isiHtml = "";
  for (const fitur of daftarFitur) {
    const namaFitur = hasilClustering.nama_fitur[fitur][0];
    const satuan = hasilClustering.nama_fitur[fitur][1];
    isiHtml += `<tr><td>${namaFitur}</td><td>${angkaAuto(wilayah.nilai[fitur])} <small>${satuan}</small></td></tr>`;
  }
  return isiHtml;
}

function isiPopup(wilayah) {
  const warna = warnaKlaster(wilayah.klaster);

  let isiHtml = `<div class="pw-kepala" style="border-color:${warna}">
      <b>${wilayah.nama_kab}</b><span>${wilayah.provinsi}</span>
      <div class="pw-klaster" style="background:${warna}">Klaster ${wilayah.klaster}</div>
    </div>`;

  isiHtml += `<div class="pw-judul">Probabilitas keanggotaan</div>`;
  for (let idKlaster = 0; idKlaster < wilayah.prob.length; idKlaster++) {
    const persen = wilayah.prob[idKlaster] * 100;
    isiHtml += `<div class="pw-prob"><span>Klaster ${idKlaster}</span>
      <div class="pw-batang"><div style="width:${persen}%;background:${warnaKlaster(idKlaster)}"></div></div>
      <b>${angka(persen, 1)}%</b></div>`;
  }

  isiHtml += `<div class="pw-judul">Rata-rata 2018–2025</div>
    <table class="pw-tabel">
      <tr><th colspan="2">Meteorologi</th></tr>${barisTabelPopup(wilayah, FITUR_METEO)}
      <tr><th colspan="2">Hasil panen jahe</th></tr>${barisTabelPopup(wilayah, FITUR_JAHE)}
    </table>`;
  return isiHtml;
}

function isiPopupTanpaData(properti) {
  return `<div class="pw-kepala" style="border-color:${WARNA_TIDAK_ADA_DATA}"><b>${properti.NAME_2}</b>` +
    `<span>${properti.NAME_1}</span></div><i>Tidak ada data (tidak dianalisis)</i>`;
}

function gambarPeta() {
  const wilayahPerGid = {};
  for (const wilayah of hasilClustering.wilayah) {
    if (wilayah.gid2) {
      wilayahPerGid[wilayah.gid2] = wilayah;
    }
  }

  function gayaPoligon(poligon) {
    const wilayah = wilayahPerGid[poligon.properties.GID_2];
    let warnaIsi = WARNA_TIDAK_ADA_DATA;
    if (wilayah) {
      warnaIsi = warnaKlaster(wilayah.klaster);
    }
    return { fillColor: warnaIsi, fillOpacity: 1, color: "#000000", weight: 1.3 };
  }

  function pasangPopup(poligon, lapisan) {
    const wilayah = wilayahPerGid[poligon.properties.GID_2];
    let isi;
    if (wilayah) {
      isi = isiPopup(wilayah);
    } else {
      isi = isiPopupTanpaData(poligon.properties);
    }
    lapisan.bindPopup(isi, { className: "popup-rimpang", maxWidth: 320, minWidth: 280 });
  }

  if (lapisanPeta) {
    lapisanPeta.remove();
  }
  lapisanPeta = L.geoJSON(dataGeojson, { style: gayaPoligon, onEachFeature: pasangPopup });
  lapisanPeta.addTo(peta);

  peta.fitBounds([[-12, 93], [7, 142]]);
}

function gambarLegenda() {
  if (legenda) {
    legenda.remove();
  }

  legenda = L.control({ position: "topright" });
  legenda.onAdd = function () {
    const kotak = L.DomUtil.create("div", "legenda");
    let isiHtml = "";
    for (const klaster of hasilClustering.klaster) {
      isiHtml += `<div><span class="kotak" style="background:${warnaKlaster(klaster.id)}"></span>` +
        `Klaster ${klaster.id} (${klaster.n})</div>`;
    }
    isiHtml += `<div><span class="kotak" style="background:${WARNA_TIDAK_ADA_DATA}"></span>Tidak ada data</div>`;
    kotak.innerHTML = isiHtml;
    return kotak;
  };
  legenda.addTo(peta);
}

function tampilKartuMetrik() {
  const jumlahFitur = hasilClustering.fitur.length;
  const jumlahTahun = hasilClustering.n_kolom / jumlahFitur;
  document.getElementById("sub-peta").textContent =
    `${jumlahFitur} fitur × ${jumlahTahun} tahun = ${hasilClustering.n_kolom} kolom · ${hasilClustering.N} kabupaten/kota`;

  document.getElementById("m-k").textContent = hasilClustering.K;
  if (hasilClustering.k_otomatis) {
    document.getElementById("m-k-ket").textContent = "dipilih otomatis (BIC terkecil)";
  } else {
    document.getElementById("m-k-ket").textContent = "dipilih manual";
  }
  document.getElementById("m-bic").textContent = angka(hasilClustering.bic, 1);
  document.getElementById("m-sil").textContent = angka(hasilClustering.silhouette, 3);
  document.getElementById("m-dbi").textContent = angka(hasilClustering.dbi, 3);
}

function tampilObservasi() {
  let isiHtml = "";
  for (const klaster of hasilClustering.klaster) {
    isiHtml += `
    <li><b><span class="titik" style="background:${warnaKlaster(klaster.id)}"></span>Klaster ${klaster.id}</b>
      <span class="catatan">(${klaster.n} kabupaten/kota)</span><br>
      ${klaster.observasi}<br>
      <span class="catatan">Produsen terbesar: ${klaster.produsen_teratas.join(", ")}</span></li>`;
  }
  document.getElementById("observasi").innerHTML = isiHtml;
}

function tampilTabelProfil() {
  let isiHtml = `<thead><tr><th>Fitur</th>`;
  for (const klaster of hasilClustering.klaster) {
    isiHtml += `<th class="angka">Klaster ${klaster.id}</th>`;
  }
  isiHtml += `</tr></thead><tbody>`;

  for (const fitur of SEMUA_FITUR) {
    const namaFitur = hasilClustering.nama_fitur[fitur][0];
    const satuan = hasilClustering.nama_fitur[fitur][1];
    isiHtml += `<tr><td>${namaFitur} (${satuan})</td>`;
    for (const klaster of hasilClustering.klaster) {
      isiHtml += `<td class="angka">${angkaAuto(klaster.rata[fitur])}</td>`;
    }
    isiHtml += `</tr>`;
  }
  isiHtml += `</tbody>`;

  document.getElementById("tabel-profil").innerHTML = isiHtml;
}

function isiPilihanTren() {
  const kotakPilihan = document.getElementById("pilih-tren");

  let pilihanLama = kotakPilihan.value;
  if (!pilihanLama) {
    pilihanLama = "suhu_rata";
  }

  let isiHtml = "";
  for (const fitur of SEMUA_FITUR) {
    isiHtml += `<option value="${fitur}">${hasilClustering.nama_fitur[fitur][0]}</option>`;
  }
  kotakPilihan.innerHTML = isiHtml;
  kotakPilihan.value = pilihanLama;
}

function tampilHasil() {
  tampilKartuMetrik();
  tampilObservasi();
  tampilTabelProfil();
  isiPilihanTren();
  gambarGrafik();
  gambarPeta();
  gambarLegenda();
}

const BENTUK_TITIK = ["circle", "rect", "triangle", "rectRot", "star"];

function gambarTren() {
  const fiturDipilih = document.getElementById("pilih-tren").value;
  const namaFitur = hasilClustering.nama_fitur[fiturDipilih][0];
  const satuan = hasilClustering.nama_fitur[fiturDipilih][1];

  const daftarGaris = [];
  for (const klaster of hasilClustering.klaster) {
    daftarGaris.push({
      label: "Klaster " + klaster.id,
      data: hasilClustering.tren.fitur[fiturDipilih][klaster.id],
      borderColor: warnaKlaster(klaster.id),
      backgroundColor: warnaKlaster(klaster.id),
      pointStyle: BENTUK_TITIK[klaster.id % BENTUK_TITIK.length],
      pointRadius: 4,
    });
  }

  grafikTren = new Chart(document.getElementById("grafik-tren"), {
    type: "line",
    data: {
      labels: hasilClustering.tren.tahun,
      datasets: daftarGaris,
    },
    options: {
      maintainAspectRatio: false,
      plugins: { legend: { position: "bottom", labels: { usePointStyle: true } } },
      scales: { y: { title: { display: true, text: `${namaFitur} (${satuan})` } } },
    },
  });
}

function gambarBoxplot() {
  const fiturDipilih = document.getElementById("pilih-tren").value;
  const namaFitur = hasilClustering.nama_fitur[fiturDipilih][0];
  const satuan = hasilClustering.nama_fitur[fiturDipilih][1];
  const daftarTahun = hasilClustering.tren.tahun;

  const sembunyikanPencilan = FITUR_JAHE.includes(fiturDipilih);

  const daftarKlaster = [];
  for (const klaster of hasilClustering.klaster) {
    const daftarKotak = [];
    for (const kotak of hasilClustering.boxplot[fiturDipilih][klaster.id]) {
      let pencilan = kotak.pencilan;
      if (sembunyikanPencilan) {
        pencilan = [];
      }

      let nilaiTerkecil = kotak.kumis_bawah;
      let nilaiTerbesar = kotak.kumis_atas;
      for (const nilai of pencilan) {
        if (nilai < nilaiTerkecil) {
          nilaiTerkecil = nilai;
        }
        if (nilai > nilaiTerbesar) {
          nilaiTerbesar = nilai;
        }
      }

      daftarKotak.push({
        min: nilaiTerkecil,
        whiskerMin: kotak.kumis_bawah,
        q1: kotak.q1,
        median: kotak.median,
        q3: kotak.q3,
        whiskerMax: kotak.kumis_atas,
        max: nilaiTerbesar,
        outliers: pencilan,
      });
    }

    daftarKlaster.push({
      label: "Klaster " + klaster.id,
      data: daftarKotak,
      backgroundColor: warnaKlaster(klaster.id),
      borderColor: "#000000",
      borderWidth: 1,
      medianColor: "#000000",
      meanRadius: 0,
      outlierRadius: 2,
      outlierBorderColor: "#000000",
    });
  }

  const sumbu = { y: { beginAtZero: false, title: { display: true, text: `${namaFitur} (${satuan})` } } };
  let catatan = "Garis di dalam kotak = median. Titik = pencilan (di luar 1,5 × IQR).";

  if (sembunyikanPencilan) {
    const tulisanPencilan = [];
    for (let i = 0; i < daftarTahun.length; i++) {
      const jumlah = [];
      for (const klaster of hasilClustering.klaster) {
        jumlah.push(hasilClustering.boxplot[fiturDipilih][klaster.id][i].pencilan.length);
      }
      tulisanPencilan.push(jumlah.join("/"));
    }
    sumbu.xAtas = {
      type: "category", position: "top", labels: tulisanPencilan, offset: true,
      grid: { display: false }, ticks: { autoSkip: false, font: { size: 10 } },
    };
    catatan = "Garis di dalam kotak = median. Angka di atas tiap tahun = jumlah pencilan per klaster " +
      "(urut dari Klaster 0) yang tidak ditampilkan.";
  }
  document.getElementById("catatan-grafik").textContent = catatan;

  grafikTren = new Chart(document.getElementById("grafik-tren"), {
    type: "boxplot",
    data: {
      labels: daftarTahun,
      datasets: daftarKlaster,
    },
    options: {
      maintainAspectRatio: false,
      plugins: {
        legend: { position: "bottom" },
        tooltip: {
          callbacks: {
            title: function (daftarInfo) {
              return "Tahun " + daftarTahun[daftarInfo[0].dataIndex];
            },
            label: function (info) {
              const kotak = info.raw;
              return [
                info.dataset.label,
                "Batas atas kumis: " + angkaAuto(kotak.whiskerMax),
                "Q3: " + angkaAuto(kotak.q3),
                "Median: " + angkaAuto(kotak.median),
                "Q1: " + angkaAuto(kotak.q1),
                "Batas bawah kumis: " + angkaAuto(kotak.whiskerMin),
              ];
            },
          },
        },
      },
      scales: sumbu,
    },
  });
}

function gambarGrafik() {
  if (grafikTren) {
    grafikTren.destroy();
  }

  if (jenisGrafik === "garis") {
    document.getElementById("judul-grafik").textContent = "Tren Tahunan per Klaster";
    document.getElementById("catatan-grafik").textContent = "Tiap titik = rata-rata semua kabupaten di klaster itu.";
    gambarTren();
  } else {
    document.getElementById("judul-grafik").textContent = "Boxplot per Tahun per Klaster";
    gambarBoxplot();
  }
}
document.getElementById("pilih-tren").onchange = gambarGrafik;

const tombolJenis = document.querySelectorAll("#jenis-grafik button");
for (const tombol of tombolJenis) {
  tombol.onclick = function () {
    jenisGrafik = tombol.dataset.jenis;
    for (const tombolLain of tombolJenis) {
      tombolLain.classList.remove("aktif");
    }
    tombol.classList.add("aktif");

    if (hasilClustering) {
      gambarGrafik();
    }
  };
}

function tampilError(pesan) {
  const kotakStatus = document.getElementById("status");
  kotakStatus.className = "status error";
  kotakStatus.textContent = pesan;
}

async function jalankan() {
  const fiturDipilih = ambilFiturDipilih();
  if (fiturDipilih.length < 2) {
    tampilError("Pilih minimal dua fitur untuk menjalankan klasterisasi.");
    return;
  }

  const pilihanK = document.getElementById("pilih-k").value;
  let k = null;
  if (pilihanK !== "") {
    k = Number(pilihanK);
  }

  document.getElementById("status").textContent = "";
  loading(true, "Menjalankan GMM…");
  try {
    hasilClustering = await api("/api/cluster", { fitur: fiturDipilih, k: k });
    await geojsonSiap;
    tampilHasil();
  } catch (kesalahan) {
    tampilError("Gagal: " + kesalahan.message);
  } finally {
    loading(false);
  }
}
document.getElementById("btn-jalankan").onclick = jalankan;

jalankan();
