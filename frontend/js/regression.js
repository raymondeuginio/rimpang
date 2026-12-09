let mode = "nasional";
let hasilRegresi = null;
let nomorBarisDipilih = 0;
let cakupanDipilih = null;

function gantiMode(modeBaru) {
  mode = modeBaru;

  const semuaTombolMode = document.querySelectorAll("#mode button");
  for (const tombol of semuaTombolMode) {
    if (tombol.dataset.mode === modeBaru) {
      tombol.classList.add("aktif");
    } else {
      tombol.classList.remove("aktif");
    }
  }

  if (modeBaru === "klaster") {
    document.getElementById("ket-mode").textContent =
      "Memakai label klaster dari hasil Clustering terakhir (kalau belum ada: semua fitur, K dari BIC).";
  } else {
    document.getElementById("ket-mode").textContent =
      "Seluruh kabupaten tanpa label klaster (hasil utama).";
  }
}

const semuaTombolMode = document.querySelectorAll("#mode button");
for (const tombol of semuaTombolMode) {
  tombol.onclick = function () {
    gantiMode(tombol.dataset.mode);
  };
}

function tulisKoefisien(nilai) {
  return angka(nilai, 4);
}

function tulisPValue(pValue) {
  if (pValue === null || pValue === undefined) {
    return "–";
  }
  if (pValue < 0.0001) {
    return pValue.toExponential(2).replace(".", ",");
  }
  return angka(pValue, 4);
}

function ambilDaftarCakupan() {
  const daftarCakupan = [];
  for (const baris of hasilRegresi.hasil) {
    if (!daftarCakupan.includes(baris.cakupan)) {
      daftarCakupan.push(baris.cakupan);
    }
  }
  return daftarCakupan;
}

function tampilTombolKlaster() {
  const kotakTombol = document.getElementById("tombol-klaster");
  const daftarCakupan = ambilDaftarCakupan();

  if (daftarCakupan.length < 2) {
    kotakTombol.innerHTML = "";
    return;
  }

  let isiHtml = "";
  for (const cakupan of daftarCakupan) {
    const idKlaster = Number(cakupan.replace("Klaster ", ""));
    let kelas = "";
    if (cakupan === cakupanDipilih) {
      kelas = "aktif";
    }
    isiHtml += `<button data-c="${cakupan}" class="${kelas}">
      <span class="titik" style="background:${warnaKlaster(idKlaster)}"></span>${cakupan}</button>`;
  }
  kotakTombol.innerHTML = isiHtml;

  const semuaTombolKlaster = document.querySelectorAll("#tombol-klaster button");
  for (const tombol of semuaTombolKlaster) {
    tombol.onclick = function () {
      cakupanDipilih = tombol.dataset.c;
      nomorBarisDipilih = cariBarisPertama(cakupanDipilih);
      tampilSemua();
    };
  }
}

function cariBarisPertama(cakupan) {
  for (let i = 0; i < hasilRegresi.hasil.length; i++) {
    if (hasilRegresi.hasil[i].cakupan === cakupan) {
      return i;
    }
  }
  return -1;
}

function tampilTabel() {
  const gayaTebal = "font-weight:700";

  let isiHtml = `<thead><tr>
      <th>X (INDEPENDEN)</th><th>Y (DEPENDEN)</th>
      <th class="angka">REM koef</th><th class="angka">REM p</th>
      <th class="angka">FEM koef</th><th class="angka">FEM p</th>
      <th class="angka">Hausman p</th><th>Model</th><th></th></tr></thead><tbody>`;

  for (let i = 0; i < hasilRegresi.hasil.length; i++) {
    const baris = hasilRegresi.hasil[i];

    if (baris.cakupan !== cakupanDipilih) {
      continue;
    }

    const namaX = hasilRegresi.nama_fitur[baris.x][0];
    const namaY = hasilRegresi.nama_fitur[baris.y][0];

    let kelasBaris = "klik";
    if (i === nomorBarisDipilih) {
      kelasBaris = "klik dipilih";
    }

    let gayaKoefRem = "";
    let gayaKoefFem = "";
    if (baris.model === "REM") {
      gayaKoefRem = gayaTebal;
    } else {
      gayaKoefFem = gayaTebal;
    }

    let lencanaSignifikan;
    if (baris.signifikan) {
      lencanaSignifikan = '<span class="lencana sig">signifikan</span>';
    } else {
      lencanaSignifikan = '<span class="lencana ns">tidak sig.</span>';
    }

    isiHtml += `
      <tr class="${kelasBaris}" data-i="${i}">
        <td>${namaX}</td><td>${namaY}</td>
        <td class="angka" style="${gayaKoefRem}">${tulisKoefisien(baris.rem_beta)}</td>
        <td class="angka">${tulisPValue(baris.rem_p)}</td>
        <td class="angka" style="${gayaKoefFem}">${tulisKoefisien(baris.fem_beta)}</td>
        <td class="angka">${tulisPValue(baris.fem_p)}</td>
        <td class="angka">${tulisPValue(baris.hausman_p)}</td>
        <td><span class="lencana model">${baris.model}</span></td>
        <td>${lencanaSignifikan}</td>
      </tr>`;
  }
  isiHtml += "</tbody>";

  document.getElementById("tabel").innerHTML = isiHtml;

  const semuaBarisTabel = document.querySelectorAll("#tabel tr.klik");
  for (const barisTabel of semuaBarisTabel) {
    barisTabel.onclick = function () {
      nomorBarisDipilih = Number(barisTabel.dataset.i);
      tampilSemua();
    };
  }
}

function tampilDetail() {
  const baris = hasilRegresi.hasil[nomorBarisDipilih];
  const namaY = hasilRegresi.nama_fitur[baris.y][0];
  const namaX = hasilRegresi.nama_fitur[baris.x][0];

  document.getElementById("judul-detail").textContent = `${baris.cakupan}: ${namaX} → ${namaY} (${baris.model})`;
  document.getElementById("d-model").textContent = baris.penjelasan.model;
  document.getElementById("d-koefisien").textContent = baris.penjelasan.koefisien;
  document.getElementById("d-signifikan").textContent = baris.penjelasan.signifikan;
  document.getElementById("d-cara-baca").textContent = baris.penjelasan.cara_baca;
}

function tampilSemua() {
  tampilTombolKlaster();
  tampilTabel();
  tampilDetail();
}

async function jalankan() {
  const kotakStatus = document.getElementById("status");
  kotakStatus.textContent = "";
  loading(true, "Mengestimasi FEM dan REM…");

  try {
    hasilRegresi = await api("/api/regress", { mode: mode });
    nomorBarisDipilih = 0;
    cakupanDipilih = hasilRegresi.hasil[0].cakupan;

    const kotakInfo = document.getElementById("info-klaster");
    const infoKlaster = hasilRegresi.info_klaster;
    if (infoKlaster) {
      kotakInfo.hidden = false;
      kotakInfo.textContent =
        `Label klaster dari hasil Clustering terakhir: K = ${infoKlaster.K}, fitur: ${infoKlaster.fitur.join(", ")}.`;
    } else {
      kotakInfo.hidden = true;
    }

    tampilSemua();
  } catch (kesalahan) {
    kotakStatus.className = "status error";
    kotakStatus.textContent = "Gagal: " + kesalahan.message;
  } finally {
    loading(false);
  }
}
document.getElementById("btn-jalankan").onclick = jalankan;

gantiMode("nasional");
jalankan();
