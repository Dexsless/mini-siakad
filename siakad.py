"""Class SIAKAD: menyimpan seluruh objek di memori dan mengatur alur utama program."""
import getpass

from admin import Admin
from akademik import KRS, KelasKuliah, MataKuliah, Nilai
from dosen import Dosen
from mahasiswa import Mahasiswa
from penyimpanan import PenyimpananJSON
from pengguna import hash_password
from utils import input_teks, jalankan_menu, judul, tabel


class SIAKAD:
    def __init__(self, path_data):
        self.penyimpanan = PenyimpananJSON(path_data)
        data = self.penyimpanan.muat()
        if data is None:
            data = self.data_awal()
        self._isi_dari_dict(data)
        self.simpan()

    # ------------------------------------------------------------------ alur utama
    def jalankan(self):
        jalankan_menu("MINI SIAKAD - UNIVERSITAS TEKNOLOGI BANDUNG", [("Login", self.sesi_login)], "Keluar")

    def sesi_login(self):
        pengguna = self.login()
        if pengguna:
            pengguna.tampilkan_menu(self)  # polymorphism: menu yang muncul sesuai class pengguna

    def login(self):
        judul("LOGIN")
        username = input_teks("Username: ")
        password = getpass.getpass("Password: ")
        pengguna = self.cari_pengguna(username)
        if pengguna and pengguna.login(password):
            print(f"\n  Login berhasil. Selamat datang, {pengguna.nama} ({pengguna.peran}).")
            return pengguna
        print("  ! Login gagal: username atau password salah.")
        return None

    # ------------------------------------------------------------------ penyimpanan
    def _isi_dari_dict(self, data):
        self.admin = {d["username"]: Admin(**d) for d in data["admin"]}
        self.dosen = {d["nidn"]: Dosen(**d) for d in data["dosen"]}
        self.mahasiswa = {d["nim"]: Mahasiswa(**d) for d in data["mahasiswa"]}
        self.matakuliah = {d["kode"]: MataKuliah(**d) for d in data["matakuliah"]}
        self.kelas = {d["kode"]: KelasKuliah(**d) for d in data["kelas"]}
        self.krs = {d["nim"]: KRS(**d) for d in data["krs"]}
        self.nilai = {(d["nim"], d["kode_kelas"]): Nilai(**d) for d in data["nilai"]}

    def to_dict(self):
        return {
            "admin": [a.to_dict() for a in self.admin.values()],
            "dosen": [d.to_dict() for d in self.dosen.values()],
            "mahasiswa": [m.to_dict() for m in self.mahasiswa.values()],
            "matakuliah": [mk.to_dict() for mk in self.matakuliah.values()],
            "kelas": [k.to_dict() for k in self.kelas.values()],
            "krs": [k.to_dict() for k in self.krs.values() if k.daftar_kelas],
            "nilai": [n.to_dict() for n in self.nilai.values()],
        }

    def simpan(self):
        self.penyimpanan.simpan(self.to_dict())

    # ------------------------------------------------------------------ pencarian bersama
    def ambil(self, koleksi, kunci, nama_data):
        if kunci not in koleksi:
            raise ValueError(f"{nama_data} '{kunci}' tidak ditemukan.")
        return koleksi[kunci]

    def cari_pengguna(self, username):
        for koleksi in (self.admin, self.dosen, self.mahasiswa):
            if username in koleksi:
                return koleksi[username]
        return None

    def pastikan_username_baru(self, username):
        if self.cari_pengguna(username):
            raise ValueError(f"'{username}' sudah dipakai pengguna lain.")

    def mk_kelas(self, kode_kelas):
        return self.matakuliah[self.kelas[kode_kelas].kode_mk]

    def krs_milik(self, nim):
        return self.krs.setdefault(nim, KRS(nim))

    def peserta_kelas(self, kode_kelas):
        return sorted(nim for nim, krs in self.krs.items() if kode_kelas in krs.daftar_kelas)

    def kelas_dosen(self, nidn):
        return sorted((k for k in self.kelas.values() if k.nidn == nidn), key=KelasKuliah.urutan_jadwal)

    def baris_nilai(self, nim, kode_kelas):
        nilai = self.nilai.get((nim, kode_kelas))
        return nilai.ringkasan() if nilai else ["-"] * 5 + ["Belum dinilai"]

    def nilai_mahasiswa(self, nim):
        """List (MataKuliah, Nilai) dari kelas di KRS yang sudah dinilai."""
        return [(self.mk_kelas(kode), self.nilai[(nim, kode)])
                for kode in self.krs_milik(nim).daftar_kelas if (nim, kode) in self.nilai]

    def ipk(self, nim):
        """Kembalikan (IPK, total SKS yang sudah dinilai)."""
        data = self.nilai_mahasiswa(nim)
        total_sks = sum(mk.sks for mk, _ in data)
        if total_sks == 0:
            return 0.0, 0
        return round(sum(mk.sks * n.bobot for mk, n in data) / total_sks, 2), total_sks

    def tampilkan_kelas(self, daftar):
        tabel(["Kelas", "Kode MK", "Mata Kuliah", "SKS", "Dosen", "Jadwal", "Terisi"],
              [[k.kode, k.kode_mk, self.mk_kelas(k.kode).nama, self.mk_kelas(k.kode).sks, self.dosen[k.nidn].nama,
                k.teks_jadwal(), f"{len(self.peserta_kelas(k.kode))}/{k.kapasitas}"]
               for k in sorted(daftar, key=KelasKuliah.urutan_jadwal)])

    # ------------------------------------------------------------------ data awal
    @staticmethod
    def data_awal():
        """Data contoh saat program pertama kali dijalankan (file JSON belum ada).

        Setelah itu semua data dibaca dari file JSON dan dikelola lewat menu Admin.
        """
        ti = "Teknik Informatika"
        return {
            "admin": [{"username": "admin", "nama": "Admin BAAK", "password_hash": hash_password("admin123")}],
            "dosen": [
                {"nidn": "0412088801", "nama": "Arif Hidayat, M.Kom.", "prodi": ti,
                 "password_hash": hash_password("dosen123")},
                {"nidn": "0415079002", "nama": "Rina Kusuma, M.T.", "prodi": ti,
                 "password_hash": hash_password("dosen123")},
            ],
            "mahasiswa": [
                {"nim": "2510001", "nama": "Andi Saputra", "prodi": ti, "angkatan": 2025,
                 "password_hash": hash_password("mhs123")},
                {"nim": "2510002", "nama": "Bunga Lestari", "prodi": ti, "angkatan": 2025,
                 "password_hash": hash_password("mhs123")},
                {"nim": "2510003", "nama": "Candra Wijaya", "prodi": ti, "angkatan": 2025,
                 "password_hash": hash_password("mhs123")},
            ],
            "matakuliah": [
                {"kode": "IF101", "nama": "Pemrograman Berorientasi Objek 1", "sks": 3},
                {"kode": "IF102", "nama": "Basis Data", "sks": 3},
                {"kode": "IF103", "nama": "Matematika Diskrit", "sks": 2},
                {"kode": "IF104", "nama": "Jaringan Komputer", "sks": 3},
            ],
            "kelas": [
                {"kode": "IF101-A", "kode_mk": "IF101", "nidn": "0412088801", "kapasitas": 30,
                 "hari": "Senin", "jam_mulai": "08:00", "jam_selesai": "10:30", "ruang": "R.301"},
                {"kode": "IF102-A", "kode_mk": "IF102", "nidn": "0415079002", "kapasitas": 30,
                 "hari": "Selasa", "jam_mulai": "08:00", "jam_selesai": "10:30", "ruang": "R.302"},
                {"kode": "IF103-A", "kode_mk": "IF103", "nidn": "0412088801", "kapasitas": 30,
                 "hari": "Rabu", "jam_mulai": "13:00", "jam_selesai": "14:40", "ruang": "R.301"},
                # kapasitas kecil dan jadwal beririsan dengan IF101-A, untuk demo validasi KRS
                {"kode": "IF104-A", "kode_mk": "IF104", "nidn": "0415079002", "kapasitas": 2,
                 "hari": "Senin", "jam_mulai": "09:00", "jam_selesai": "11:30", "ruang": "R.303"},
            ],
            "krs": [{"nim": "2510002", "daftar_kelas": ["IF101-A", "IF102-A"]}],
            "nilai": [{"nim": "2510002", "kode_kelas": "IF101-A", "kehadiran": 90, "tugas": 85, "uts": 78, "uas": 82}],
        }
