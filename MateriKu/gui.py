import os
import webbrowser
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

import file_io
import logic


class AplikasiMateriKu:
    def __init__(self, root):
        self.root = root
        root.title("MateriKu - Arsip Materi Kuliah")
        root.geometry("920x600")

        file_io.siapkan_folder()                    
        self.daftar_materi = file_io.muat_materi()  

        self.buat_tampilan()
        self.perbarui_mata_kuliah()
        self.tampilkan_tabel()

    def buat_tampilan(self):
        self.label_info = ttk.Label(self.root, font=("", 11, "bold"))
        self.label_info.pack(pady=6)

        frame_mk = ttk.LabelFrame(self.root, text="Mata Kuliah Baru")
        frame_mk.pack(fill="x", padx=10, pady=4)
        self.entry_mk = ttk.Entry(frame_mk, width=30)
        self.entry_mk.pack(side="left", padx=6, pady=6)
        ttk.Button(frame_mk, text="Tambah Mata Kuliah", command=self.tambah_mata_kuliah).pack(side="left")

        form = ttk.LabelFrame(self.root, text="Tambah Materi")
        form.pack(fill="x", padx=10, pady=4)

        ttk.Label(form, text="Mata Kuliah:").grid(row=0, column=0, sticky="w", padx=6, pady=2)
        self.combo_mk = ttk.Combobox(form, state="readonly", width=25)
        self.combo_mk.grid(row=0, column=1, sticky="w")
        ttk.Label(form, text="Pertemuan:").grid(row=0, column=2, sticky="w", padx=6)
        self.entry_pertemuan = ttk.Entry(form, width=6)
        self.entry_pertemuan.grid(row=0, column=3, sticky="w")

        ttk.Label(form, text="Judul:").grid(row=1, column=0, sticky="w", padx=6, pady=2)
        self.entry_judul = ttk.Entry(form, width=60)
        self.entry_judul.grid(row=1, column=1, columnspan=3, sticky="w")

        ttk.Label(form, text="Deskripsi:").grid(row=2, column=0, sticky="w", padx=6, pady=2)
        self.entry_deskripsi = ttk.Entry(form, width=60)
        self.entry_deskripsi.grid(row=2, column=1, columnspan=3, sticky="w")

        ttk.Label(form, text="File/Tautan:").grid(row=3, column=0, sticky="w", padx=6, pady=2)
        self.entry_lokasi = ttk.Entry(form, width=60)
        self.entry_lokasi.grid(row=3, column=1, columnspan=3, sticky="w")
        ttk.Button(form, text="Pilih File", command=self.pilih_file).grid(row=3, column=4, padx=6)

        ttk.Button(form, text="Simpan Materi", command=self.tambah_materi).grid(row=4, column=1, sticky="w", pady=6)

        bar = ttk.Frame(self.root)
        bar.pack(fill="x", padx=10, pady=4)
        ttk.Label(bar, text="Cari:").pack(side="left")
        self.var_cari = tk.StringVar()
        ttk.Entry(bar, textvariable=self.var_cari, width=22).pack(side="left", padx=4)
        ttk.Label(bar, text="Mata Kuliah:").pack(side="left")
        self.combo_filter = ttk.Combobox(bar, state="readonly", width=20)
        self.combo_filter.pack(side="left", padx=4)
        ttk.Label(bar, text="Urutkan:").pack(side="left")
        self.combo_urut = ttk.Combobox(bar, state="readonly", width=12, values=list(logic.KUNCI))
        self.combo_urut.set("Terbaru")
        self.combo_urut.pack(side="left", padx=4)
        self.var_menurun = tk.BooleanVar(value=True)
        ttk.Checkbutton(bar, text="Menurun", variable=self.var_menurun, command=self.tampilkan_tabel).pack(side="left")

        self.var_cari.trace_add("write", lambda *a: self.tampilkan_tabel())
        self.combo_filter.bind("<<ComboboxSelected>>", lambda e: self.tampilkan_tabel())
        self.combo_urut.bind("<<ComboboxSelected>>", lambda e: self.tampilkan_tabel())

        self.tabel = ttk.Treeview(self.root, columns=("id", "mk", "pt", "judul", "lokasi"), show="headings", height=10)
        for kolom, judul, lebar in [("id", "ID", 40), ("mk", "Mata Kuliah", 150), ("pt", "Pert.", 50), ("judul", "Judul", 250), ("lokasi", "File/Tautan", 380)]:
            self.tabel.heading(kolom, text=judul)
            self.tabel.column(kolom, width=lebar)
        self.tabel.pack(fill="both", expand=True, padx=10, pady=4)

        tombol = ttk.Frame(self.root)
        tombol.pack(pady=6)
        ttk.Button(tombol, text="Buka File/Tautan", command=self.buka_lokasi).pack(side="left", padx=4)
        ttk.Button(tombol, text="Hapus Materi", command=self.hapus_materi).pack(side="left", padx=4)

    def tambah_mata_kuliah(self):
        try:
            logic.tambah_mata_kuliah(self.entry_mk.get())
        except ValueError as pesan:
            messagebox.showwarning("Peringatan", str(pesan))
            return
        self.entry_mk.delete(0, "end")
        self.perbarui_mata_kuliah()
        self.tampilkan_tabel()

    def pilih_file(self):
        path = filedialog.askopenfilename()
        if path:
            self.entry_lokasi.delete(0, "end")
            self.entry_lokasi.insert(0, path)

    def tambah_materi(self):
        try:
            logic.tambah_materi(
                self.daftar_materi,
                self.combo_mk.get(),
                self.entry_pertemuan.get(),
                self.entry_judul.get(),
                self.entry_deskripsi.get(),
                self.entry_lokasi.get())
        except ValueError as pesan:
            messagebox.showwarning("Peringatan", str(pesan))
            return
        for kotak in (self.entry_pertemuan, self.entry_judul, self.entry_deskripsi, self.entry_lokasi):
            kotak.delete(0, "end")
        self.tampilkan_tabel()

    def materi_terpilih(self):
        pilihan = self.tabel.selection()
        if not pilihan:
            messagebox.showinfo("Info", "Pilih materi di tabel dulu.")
            return None
        id_materi = int(self.tabel.item(pilihan[0], "values")[0])
        return logic.cari_id(self.daftar_materi, id_materi)

    def hapus_materi(self):
        materi = self.materi_terpilih()
        if materi is None:
            return
        if messagebox.askyesno("Konfirmasi", f"Hapus materi '{materi.judul}'?"):
            logic.hapus_materi(self.daftar_materi, materi.id)
            self.tampilkan_tabel()

    def buka_lokasi(self):
        materi = self.materi_terpilih()
        if materi is None:
            return
        lokasi = materi.lokasi
        if lokasi.lower().startswith(("http://", "https://")):
            webbrowser.open(lokasi)
            return
        path = os.path.join(file_io.FOLDER_PROYEK, lokasi)
        if not os.path.isfile(path):
            messagebox.showwarning("Peringatan", "File tidak ditemukan.")
        elif hasattr(os, "startfile"): 
            os.startfile(path)
        else:
            webbrowser.open("file://" + path)

    def perbarui_mata_kuliah(self):
        daftar = file_io.daftar_mata_kuliah()
        self.combo_mk["values"] = daftar
        self.combo_filter["values"] = ["Semua"] + daftar
        if self.combo_filter.get() == "":
            self.combo_filter.set("Semua")

    def tampilkan_tabel(self):
        hasil = logic.cari_materi(self.daftar_materi, self.var_cari.get())
        if self.combo_filter.get() not in ("", "Semua"):
            hasil = logic.filter_mata_kuliah(hasil, self.combo_filter.get())
        hasil = logic.urutkan_materi(hasil, self.combo_urut.get(), self.var_menurun.get())

        self.tabel.delete(*self.tabel.get_children()) 
        for m in hasil:
            self.tabel.insert("", "end", values=(m.id, m.mata_kuliah, m.pertemuan, m.judul, m.lokasi))

        total = logic.hitung_total(self.daftar_materi)
        jumlah_mk = len(file_io.daftar_mata_kuliah())
        self.label_info.config(text=f"Mata kuliah: {jumlah_mk}   |   Total materi: {total}   |   Tampil: {len(hasil)}")
