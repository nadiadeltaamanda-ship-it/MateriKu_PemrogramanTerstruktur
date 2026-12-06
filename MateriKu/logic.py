import os

import file_io
from structures import Materi

MAKS_PERTEMUAN = 16
KARAKTER_DILARANG = '\\/:*?"<>|' 

KUNCI = {
    "Terbaru": lambda m: m.id,
    "Judul": lambda m: m.judul.lower(),
    "Mata Kuliah": lambda m: m.mata_kuliah.lower(),
    "Pertemuan": lambda m: m.pertemuan,
}


def validasi_pertemuan(nilai):
    try:
        angka = int(nilai)
    except ValueError:
        raise ValueError("Pertemuan harus berupa angka.")
    if angka < 1 or angka > MAKS_PERTEMUAN:
        raise ValueError(f"Pertemuan harus antara 1 dan {MAKS_PERTEMUAN}.")
    return angka


def validasi_nama_mk(nama):
    nama = nama.strip()
    if nama == "":
        raise ValueError("Nama mata kuliah tidak boleh kosong.")
    for huruf in nama:
        if huruf in KARAKTER_DILARANG:
            raise ValueError("Nama tidak boleh memuat karakter \\ / : * ? \" < > |")
    return nama


def tambah_mata_kuliah(nama):
    nama = validasi_nama_mk(nama)
    for ada in file_io.daftar_mata_kuliah():
        if ada.lower() == nama.lower():
            raise ValueError("Mata kuliah sudah ada.")
    file_io.buat_folder_mk(nama)


def buat_id_baru(daftar):
    id_baru = 1
    for materi in daftar:
        if materi.id >= id_baru:
            id_baru = materi.id + 1
    return id_baru


def siapkan_lokasi(mata_kuliah, lokasi):
    lokasi = lokasi.strip()
    if lokasi == "":
        raise ValueError("File/tautan tidak boleh kosong.")
    if lokasi.lower().startswith(("http://", "https://")):
        return lokasi
    if os.path.isfile(lokasi):
        return file_io.salin_file(lokasi, mata_kuliah)
    raise ValueError("File tidak ditemukan. Isi tautan atau pilih file.")


def tambah_materi(daftar, mata_kuliah, pertemuan, judul, deskripsi, lokasi):
    assert isinstance(daftar, list), "daftar harus berupa list"
    if mata_kuliah == "":
        raise ValueError("Pilih mata kuliah dulu.")
    if judul.strip() == "":
        raise ValueError("Judul tidak boleh kosong.")
    pertemuan = validasi_pertemuan(pertemuan)
    lokasi = siapkan_lokasi(mata_kuliah, lokasi)
    materi = Materi(buat_id_baru(daftar), mata_kuliah, pertemuan, judul.strip(), deskripsi.strip(), lokasi)
    daftar.append(materi)
    file_io.tambah_baris(materi)
    return materi


def hapus_materi(daftar, id_materi):
    for materi in daftar:
        if materi.id == id_materi:
            daftar.remove(materi)
            file_io.simpan_materi(daftar)
            return
    raise ValueError("Materi tidak ditemukan.")


def cari_id(daftar, id_materi):
    for materi in daftar:
        if materi.id == id_materi:
            return materi
    return None


def cari_materi(daftar, kata_kunci):
    kata = kata_kunci.strip().lower()
    hasil = []
    for materi in daftar:
        teks = materi.judul + " " + materi.deskripsi + " " + materi.mata_kuliah
        if kata in teks.lower():
            hasil.append(materi)
    return hasil


def filter_mata_kuliah(daftar, mata_kuliah):
    return [m for m in daftar if m.mata_kuliah == mata_kuliah]


def urutkan_materi(daftar, berdasarkan="Terbaru", menurun=False):
    hasil = list(daftar)           
    ambil_nilai = KUNCI[berdasarkan]
    n = len(hasil)
    for i in range(n - 1):
        for j in range(n - 1 - i):
            a = ambil_nilai(hasil[j])
            b = ambil_nilai(hasil[j + 1])
            salah_urutan = (a < b) if menurun else (a > b)
            if salah_urutan:
                hasil[j], hasil[j + 1] = hasil[j + 1], hasil[j]
    return hasil


def hitung_total(*daftar):
    total = 0
    for isi in daftar:
        total += len(isi)
    return total
