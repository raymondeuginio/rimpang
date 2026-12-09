const DAFTAR_WARNA_KLASTER = ["#1e3eff", "#ff3b3b", "#2ca02c", "#ff9f1c", "#9467bd",
                              "#17becf", "#e377c2", "#8c564b", "#bcbd22", "#7f7f7f"];

function warnaKlaster(idKlaster) {
  return DAFTAR_WARNA_KLASTER[idKlaster % DAFTAR_WARNA_KLASTER.length];
}

function angka(nilai, desimal = 2) {
  if (nilai === null || nilai === undefined) {
    return "–";
  }
  return Number(nilai).toLocaleString("id-ID", {
    minimumFractionDigits: desimal,
    maximumFractionDigits: desimal,
  });
}

function angkaAuto(nilai) {
  if (nilai === null || nilai === undefined) {
    return "–";
  }
  const nilaiMutlak = Math.abs(nilai);
  if (nilaiMutlak >= 100) {
    return angka(nilai, 0);
  } else if (nilaiMutlak >= 1) {
    return angka(nilai, 2);
  } else {
    return angka(nilai, 3);
  }
}

async function api(alamat, isiKiriman) {
  let opsi = {};
  if (isiKiriman !== undefined) {
    opsi = {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(isiKiriman),
    };
  }

  const respon = await fetch(alamat, opsi);
  const hasil = await respon.json();

  if (!respon.ok) {
    let pesan = "Terjadi kesalahan";
    if (hasil.detail) {
      pesan = hasil.detail;
    }
    throw new Error(pesan);
  }
  return hasil;
}

function loading(nyala, teks = "Menghitung…") {
  let layarMuat = document.getElementById("muat");

  if (!layarMuat) {
    layarMuat = document.createElement("div");
    layarMuat.id = "muat";
    layarMuat.className = "muat";
    layarMuat.innerHTML = `<div class="isi"><div class="spinner"></div><span id="muat-teks"></span></div>`;
    document.body.appendChild(layarMuat);
  }

  document.getElementById("muat-teks").textContent = teks;
  if (nyala) {
    layarMuat.classList.add("aktif");
  } else {
    layarMuat.classList.remove("aktif");
  }
}

const DAFTAR_MENU = [
  { file: "index.html", nama: "Home" },
  { file: "data.html", nama: "Data" },
  { file: "clustering.html", nama: "Clustering" },
  { file: "regression.html", nama: "Regresi" },
  { file: "about.html", nama: "About" },
];

function pasangMenu() {
  const header = document.getElementById("topbar");

  let halamanIni = location.pathname.split("/").pop();
  if (halamanIni === "") {
    halamanIni = "index.html";
  }

  let isiHtml = `<a class="brand" href="index.html"><img src="img/rimpang-logo-gelap.svg" alt="rimpang."></a><nav>`;
  for (const menu of DAFTAR_MENU) {
    let kelas = "";
    if (menu.file === halamanIni) {
      kelas = "aktif";
    }
    isiHtml += `<a href="${menu.file}" class="${kelas}">${menu.nama}</a>`;
  }
  isiHtml += `</nav>`;

  header.className = "topbar";
  header.innerHTML = isiHtml;

  tampilPitaData(header);
}

async function tampilPitaData(header) {
  const status = await api("/api/health");
  const rentangTahun = status.tahun[0] + "–" + status.tahun[status.tahun.length - 1];

  const pita = document.createElement("div");
  if (status.sumber_data === "default") {
    pita.className = "pita-data default";
    pita.innerHTML = `Sedang memakai <b>data default</b> (data skripsi tahun ${rentangTahun}).`;
  } else {
    pita.className = "pita-data unggahan";
    pita.innerHTML = `✓ Sedang memakai data unggahan: <b>${status.sumber_data}</b> (tahun ${rentangTahun}). ` +
      `Data ini hanya tersimpan sementara di server. <a href="data.html">Kembali ke data default</a>`;
  }
  header.after(pita);
}

document.addEventListener("DOMContentLoaded", pasangMenu);
