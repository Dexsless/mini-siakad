"""Class Mahasiswa: mengisi KRS, melihat jadwal, nilai, dan transkrip."""
from akademik import KOLOM_NILAI, MAKS_SKS, KelasKuliah
from pengguna import Pengguna
from utils import input_teks, jalankan_menu, judul, tabel


class Mahasiswa(Pengguna):
    peran = "Mahasiswa"

    def __init__(self, nim, nama, prodi, angkatan, password_hash):
        super().__init__(nim, nama, password_hash)  # username mahasiswa = NIM
        self.nim = nim
        self.prodi = prodi
        self.angkatan = angkatan

    def to_dict(self):
        return {"nim": self.nim, "nama": self.nama, "prodi": self.prodi, "angkatan": self.angkatan,
                "password_hash": self._password_hash}

    def daftar_menu(self, s):
        return [
            ("Profil Mahasiswa", lambda: self.profil(s)),
            ("Lihat Mata Kuliah", lambda: self.lihat_matakuliah(s)),
            ("Pengisian KRS", lambda: jalankan_menu("PENGISIAN KRS", [
                ("Ambil kelas", lambda: self.ambil_kelas(s)),
                ("Batalkan kelas", lambda: self.batalkan_kelas(s)),
            ])),
            ("Lihat KRS Saya", lambda: self.lihat_krs(s)),
            ("Jadwal Perkuliahan", lambda: self.jadwal(s)),
            ("Lihat Nilai", lambda: self.lihat_nilai(s)),
            ("Transkrip Nilai", lambda: self.transkrip(s)),
        ]

    def profil(self, s):
        ipk, _ = s.ipk(self.nim)
        judul("PROFIL MAHASISWA")
        print(f"  NIM           : {self.nim}")
        print(f"  Nama          : {self.nama}")
        print(f"  Program Studi : {self.prodi}")
        print(f"  Angkatan      : {self.angkatan}")
        print(f"  SKS di KRS    : {s.krs_milik(self.nim).total_sks(s)}")
        print(f"  IPK           : {ipk:.2f}")

    def lihat_matakuliah(self, s):
        judul("MATA KULIAH & KELAS TERSEDIA")
        s.tampilkan_kelas([k for k in s.kelas.values() if k.sudah_dijadwalkan()])

    def ambil_kelas(self, s):
        self.lihat_matakuliah(s)
        kelas = s.ambil(s.kelas, input_teks("Kode kelas yang diambil: ").upper(), "Kelas")
        krs = s.krs_milik(self.nim)
        krs.tambah(kelas, s)  # validasi ada di class KRS
        s.simpan()
        print(f"  {kelas.kode} - {s.mk_kelas(kelas.kode).nama} masuk KRS. Total SKS: {krs.total_sks(s)}/{MAKS_SKS}")

    def batalkan_kelas(self, s):
        self.lihat_krs(s)
        krs = s.krs_milik(self.nim)
        if not krs.daftar_kelas:
            return
        krs.batal(input_teks("Kode kelas yang dibatalkan: ").upper(), s)
        s.simpan()
        print("  Kelas dibatalkan dari KRS.")

    def lihat_krs(self, s):
        judul("KRS SAYA")
        krs = s.krs_milik(self.nim)
        s.tampilkan_kelas([s.kelas[kode] for kode in krs.daftar_kelas])
        print(f"  Total SKS: {krs.total_sks(s)} (maks {MAKS_SKS})")

    def jadwal(self, s):
        judul("JADWAL PERKULIAHAN")
        daftar = sorted((s.kelas[kode] for kode in s.krs_milik(self.nim).daftar_kelas), key=KelasKuliah.urutan_jadwal)
        tabel(["Hari", "Jam", "Ruang", "Mata Kuliah", "Kelas", "Dosen"],
              [[k.hari, f"{k.jam_mulai}-{k.jam_selesai}", k.ruang, s.mk_kelas(k.kode).nama, k.kode,
                s.dosen[k.nidn].nama] for k in daftar])

    def lihat_nilai(self, s):
        judul("NILAI PER MATA KULIAH")
        tabel(["Kode", "Mata Kuliah"] + KOLOM_NILAI,
              [[s.mk_kelas(kode).kode, s.mk_kelas(kode).nama] + s.baris_nilai(self.nim, kode)
               for kode in s.krs_milik(self.nim).daftar_kelas])

    def transkrip(self, s):
        judul("TRANSKRIP NILAI")
        print(f"  {self.nim} - {self.nama} | {self.prodi} | Angkatan {self.angkatan}\n")
        data = s.nilai_mahasiswa(self.nim)
        tabel(["Kode", "Mata Kuliah", "SKS", "Huruf", "Bobot", "Mutu"],
              [[mk.kode, mk.nama, mk.sks, n.huruf, n.bobot, mk.sks * n.bobot] for mk, n in data])
        ipk, total_sks = s.ipk(self.nim)
        total_mutu = sum(mk.sks * n.bobot for mk, n in data)
        print(f"\n  Total SKS: {total_sks} | Total mutu: {total_mutu} | IPK: {ipk:.2f}")
