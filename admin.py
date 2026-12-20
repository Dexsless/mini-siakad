"""Class Admin (BAAK): mengelola data master, kelas, jadwal, melihat KRS, dan laporan."""
from datetime import datetime

from akademik import HARI, KelasKuliah, MataKuliah, Nilai
from dosen import Dosen
from mahasiswa import Mahasiswa
from pengguna import Pengguna, hash_password
from utils import input_angka, input_jam, input_pilihan, input_teks, jalankan_menu, judul, konfirmasi, tabel

TAHUN_MIN = 2000


class Admin(Pengguna):
    peran = "Admin/BAAK"

    def daftar_menu(self, s):
        def crud(nama, tambah, tampilkan, ubah, hapus):
            return lambda: jalankan_menu(f"KELOLA {nama.upper()}", [
                (f"Tambah {nama}", lambda: tambah(s)),
                (f"Tampilkan {nama}", lambda: tampilkan(s)),
                (f"Ubah {nama}", lambda: ubah(s)),
                (f"Hapus {nama}", lambda: hapus(s)),
            ])

        return [
            ("Kelola Data Mahasiswa", crud("Mahasiswa", self.tambah_mahasiswa, self.tampilkan_mahasiswa,
                                           self.ubah_mahasiswa, self.hapus_mahasiswa)),
            ("Kelola Data Dosen", crud("Dosen", self.tambah_dosen, self.tampilkan_dosen,
                                       self.ubah_dosen, self.hapus_dosen)),
            ("Kelola Mata Kuliah", crud("Mata Kuliah", self.tambah_matakuliah, self.tampilkan_matakuliah,
                                        self.ubah_matakuliah, self.hapus_matakuliah)),
            ("Kelola Kelas Perkuliahan", crud("Kelas", self.tambah_kelas, self.tampilkan_kelas,
                                              self.ubah_kelas, self.hapus_kelas)),
            ("Kelola Jadwal Perkuliahan", lambda: jalankan_menu("KELOLA JADWAL PERKULIAHAN", [
                ("Tampilkan jadwal semua kelas", lambda: self.tampilkan_kelas(s)),
                ("Atur jadwal kelas", lambda: self.atur_jadwal(s)),
            ])),
            ("Lihat Data KRS Mahasiswa", lambda: self.lihat_krs(s)),
            ("Laporan Akademik", lambda: self.laporan(s)),
        ]

    # ------------------------------------------------------------------ mahasiswa
    def tambah_mahasiswa(self, s):
        nim = input_teks("NIM           : ")
        s.pastikan_username_baru(nim)
        nama = input_teks("Nama          : ")
        prodi = input_teks("Program studi : ")
        angkatan = input_angka("Angkatan      : ", TAHUN_MIN, datetime.now().year)
        password = input_teks("Password awal : ")
        s.mahasiswa[nim] = Mahasiswa(nim, nama, prodi, angkatan, hash_password(password))
        s.simpan()
        print(f"  Mahasiswa {nim} ditambahkan. Login dengan username {nim} dan password awal tadi.")

    def tampilkan_mahasiswa(self, s):
        tabel(["NIM", "Nama", "Prodi", "Angkatan"],
              [[m.nim, m.nama, m.prodi, m.angkatan] for m in sorted(s.mahasiswa.values(), key=lambda m: m.nim)])

    def ubah_mahasiswa(self, s):
        m = s.ambil(s.mahasiswa, input_teks("NIM yang diubah: "), "Mahasiswa")
        print("  (kosongkan untuk mempertahankan data lama)")
        m.nama = input_teks(f"Nama [{m.nama}]: ", boleh_kosong=True) or m.nama
        m.prodi = input_teks(f"Prodi [{m.prodi}]: ", boleh_kosong=True) or m.prodi
        angkatan = input_angka(f"Angkatan [{m.angkatan}]: ", TAHUN_MIN, datetime.now().year, boleh_kosong=True)
        if angkatan is not None:
            m.angkatan = angkatan
        password = input_teks("Password baru [tetap]: ", boleh_kosong=True)
        if password:
            m.ganti_password(password)
        s.simpan()
        print("  Data mahasiswa diperbarui.")

    def hapus_mahasiswa(self, s):
        m = s.ambil(s.mahasiswa, input_teks("NIM yang dihapus: "), "Mahasiswa")
        jumlah = len(s.krs_milik(m.nim).daftar_kelas)
        if not konfirmasi(f"Hapus {m.nim} - {m.nama} beserta {jumlah} kelas di KRS dan nilainya?"):
            print("  Dibatalkan.")
            return
        del s.mahasiswa[m.nim]
        s.krs.pop(m.nim, None)
        s.nilai = {kunci: n for kunci, n in s.nilai.items() if n.nim != m.nim}
        s.simpan()
        print("  Mahasiswa dihapus.")

    # ------------------------------------------------------------------ dosen
    def tambah_dosen(self, s):
        nidn = input_teks("NIDN          : ")
        s.pastikan_username_baru(nidn)
        nama = input_teks("Nama          : ")
        prodi = input_teks("Program studi : ")
        password = input_teks("Password awal : ")
        s.dosen[nidn] = Dosen(nidn, nama, prodi, hash_password(password))
        s.simpan()
        print(f"  Dosen {nidn} ditambahkan. Login dengan username {nidn} dan password awal tadi.")

    def tampilkan_dosen(self, s):
        tabel(["NIDN", "Nama", "Prodi", "Jumlah Kelas"],
              [[d.nidn, d.nama, d.prodi, len(s.kelas_dosen(d.nidn))]
               for d in sorted(s.dosen.values(), key=lambda d: d.nidn)])

    def ubah_dosen(self, s):
        d = s.ambil(s.dosen, input_teks("NIDN yang diubah: "), "Dosen")
        print("  (kosongkan untuk mempertahankan data lama)")
        d.nama = input_teks(f"Nama [{d.nama}]: ", boleh_kosong=True) or d.nama
        d.prodi = input_teks(f"Prodi [{d.prodi}]: ", boleh_kosong=True) or d.prodi
        password = input_teks("Password baru [tetap]: ", boleh_kosong=True)
        if password:
            d.ganti_password(password)
        s.simpan()
        print("  Data dosen diperbarui.")

    def hapus_dosen(self, s):
        d = s.ambil(s.dosen, input_teks("NIDN yang dihapus: "), "Dosen")
        if s.kelas_dosen(d.nidn):
            raise ValueError("Dosen masih mengampu kelas. Ganti dosen pengampu kelas tersebut terlebih dahulu.")
        if konfirmasi(f"Hapus {d.nidn} - {d.nama}?"):
            del s.dosen[d.nidn]
            s.simpan()
            print("  Dosen dihapus.")

    # ------------------------------------------------------------------ mata kuliah
    def tambah_matakuliah(self, s):
        kode = input_teks("Kode MK : ").upper()
        if kode in s.matakuliah:
            raise ValueError(f"Kode mata kuliah {kode} sudah ada.")
        nama = input_teks("Nama    : ")
        sks = input_angka("SKS     : ", 1, 6)
        s.matakuliah[kode] = MataKuliah(kode, nama, sks)
        s.simpan()
        print(f"  Mata kuliah {kode} ditambahkan. Buat kelasnya di menu Kelola Kelas Perkuliahan.")

    def tampilkan_matakuliah(self, s):
        tabel(["Kode", "Nama", "SKS", "Jumlah Kelas"],
              [[mk.kode, mk.nama, mk.sks, sum(k.kode_mk == mk.kode for k in s.kelas.values())]
               for mk in sorted(s.matakuliah.values(), key=lambda mk: mk.kode)])

    def ubah_matakuliah(self, s):
        mk = s.ambil(s.matakuliah, input_teks("Kode MK yang diubah: ").upper(), "Mata kuliah")
        print("  (kosongkan untuk mempertahankan data lama)")
        mk.nama = input_teks(f"Nama [{mk.nama}]: ", boleh_kosong=True) or mk.nama
        sks = input_angka(f"SKS [{mk.sks}]: ", 1, 6, boleh_kosong=True)
        if sks is not None:
            mk.sks = sks
        s.simpan()
        print("  Mata kuliah diperbarui.")

    def hapus_matakuliah(self, s):
        mk = s.ambil(s.matakuliah, input_teks("Kode MK yang dihapus: ").upper(), "Mata kuliah")
        if any(k.kode_mk == mk.kode for k in s.kelas.values()):
            raise ValueError("Mata kuliah masih punya kelas. Hapus kelasnya terlebih dahulu.")
        if konfirmasi(f"Hapus {mk.kode} - {mk.nama}?"):
            del s.matakuliah[mk.kode]
            s.simpan()
            print("  Mata kuliah dihapus.")

    # ------------------------------------------------------------------ kelas
    def tambah_kelas(self, s):
        self.tampilkan_matakuliah(s)
        kode_mk = s.ambil(s.matakuliah, input_teks("Kode MK                  : ").upper(), "Mata kuliah").kode
        kode = input_teks("Kode kelas (mis. IF101-A): ").upper()
        if kode in s.kelas:
            raise ValueError(f"Kode kelas {kode} sudah ada.")
        self.tampilkan_dosen(s)
        nidn = s.ambil(s.dosen, input_teks("NIDN dosen pengampu      : "), "Dosen").nidn
        kapasitas = input_angka("Kapasitas                : ", 1, 200)
        s.kelas[kode] = KelasKuliah(kode, kode_mk, nidn, kapasitas)
        s.simpan()
        print(f"  Kelas {kode} dibuat. Atur jadwalnya di menu Kelola Jadwal Perkuliahan.")

    def tampilkan_kelas(self, s):
        s.tampilkan_kelas(s.kelas.values())

    def ubah_kelas(self, s):
        kelas = s.ambil(s.kelas, input_teks("Kode kelas yang diubah: ").upper(), "Kelas")
        self.tampilkan_dosen(s)
        print("  (kosongkan untuk mempertahankan data lama)")
        nidn = s.ambil(s.dosen, input_teks(f"NIDN pengampu [{kelas.nidn}]: ", boleh_kosong=True) or kelas.nidn,
                       "Dosen").nidn
        jumlah_peserta = len(s.peserta_kelas(kelas.kode))
        kapasitas = input_angka(f"Kapasitas [{kelas.kapasitas}] (min {max(1, jumlah_peserta)}): ",
                                max(1, jumlah_peserta), 200, boleh_kosong=True)
        if nidn != kelas.nidn:
            for lain in s.kelas_dosen(nidn):
                if kelas.bentrok_dengan(lain):
                    raise ValueError(f"Dosen tersebut sudah mengajar {lain.kode} pada {lain.teks_jadwal()}.")
        kelas.nidn = nidn
        if kapasitas is not None:
            kelas.kapasitas = kapasitas
        s.simpan()
        print("  Kelas diperbarui.")

    def hapus_kelas(self, s):
        kelas = s.ambil(s.kelas, input_teks("Kode kelas yang dihapus: ").upper(), "Kelas")
        if s.peserta_kelas(kelas.kode):
            raise ValueError("Kelas sudah diambil mahasiswa di KRS, tidak bisa dihapus.")
        if konfirmasi(f"Hapus kelas {kelas.kode}?"):
            del s.kelas[kelas.kode]
            s.simpan()
            print("  Kelas dihapus.")

    # ------------------------------------------------------------------ jadwal
    def atur_jadwal(self, s):
        self.tampilkan_kelas(s)
        kelas = s.ambil(s.kelas, input_teks("Kode kelas: ").upper(), "Kelas")
        hari = input_pilihan(f"Hari ({'/'.join(HARI)}): ", HARI)
        mulai = input_jam("Jam mulai (HH:MM)  : ")
        selesai = input_jam("Jam selesai (HH:MM): ")
        if selesai <= mulai:
            raise ValueError("Jam selesai harus setelah jam mulai.")
        ruang = input_teks("Ruangan            : ").upper()

        baru = KelasKuliah(kelas.kode, kelas.kode_mk, kelas.nidn, kelas.kapasitas, hari, mulai, selesai, ruang)
        for lain in s.kelas.values():
            if lain.kode == kelas.kode or not baru.bentrok_dengan(lain):
                continue
            if lain.ruang == ruang:
                raise ValueError(f"Ruang {ruang} sudah dipakai {lain.kode} pada {lain.teks_jadwal()}.")
            if lain.nidn == kelas.nidn:
                raise ValueError(f"Dosen pengampu sudah mengajar {lain.kode} pada {lain.teks_jadwal()}.")
            if any(kelas.kode in krs.daftar_kelas and lain.kode in krs.daftar_kelas for krs in s.krs.values()):
                raise ValueError(f"Ada mahasiswa yang juga mengambil {lain.kode} ({lain.teks_jadwal()}).")

        kelas.hari, kelas.jam_mulai, kelas.jam_selesai, kelas.ruang = hari, mulai, selesai, ruang
        s.simpan()
        print(f"  Jadwal {kelas.kode}: {kelas.teks_jadwal()}")

    # ------------------------------------------------------------------ KRS & laporan
    def lihat_krs(self, s):
        self.tampilkan_matakuliah(s)
        mk = s.ambil(s.matakuliah, input_teks("Kode mata kuliah: ").upper(), "Mata kuliah")
        baris = []
        for kelas in sorted(s.kelas.values(), key=lambda k: k.kode):
            if kelas.kode_mk == mk.kode:
                for nim in s.peserta_kelas(kelas.kode):
                    m = s.mahasiswa[nim]
                    baris.append([nim, m.nama, m.prodi, kelas.kode, s.dosen[kelas.nidn].nama])
        judul(f"MAHASISWA YANG MENGAMBIL {mk.kode} - {mk.nama}")
        tabel(["NIM", "Nama", "Prodi", "Kelas", "Dosen"], baris)
        print(f"  Total: {len(baris)} mahasiswa")

    def laporan(self, s):
        judul("LAPORAN AKADEMIK")
        print(f"  Mahasiswa: {len(s.mahasiswa)} | Dosen: {len(s.dosen)} | "
              f"Mata kuliah: {len(s.matakuliah)} | Kelas: {len(s.kelas)}")
        print(f"  Pengambilan kelas di KRS: {sum(len(k.daftar_kelas) for k in s.krs.values())} | "
              f"Nilai masuk: {len(s.nilai)}")

        print("\n  REKAP MAHASISWA")
        baris = []
        for m in sorted(s.mahasiswa.values(), key=lambda m: m.nim):
            krs = s.krs_milik(m.nim)
            ipk, sks_dinilai = s.ipk(m.nim)
            baris.append([m.nim, m.nama, len(krs.daftar_kelas), krs.total_sks(s), sks_dinilai, f"{ipk:.2f}"])
        tabel(["NIM", "Nama", "Jml Kelas", "SKS KRS", "SKS Dinilai", "IPK"], baris)

        print("\n  REKAP KELAS")
        baris = []
        for kelas in sorted(s.kelas.values(), key=lambda k: k.kode):
            peserta = s.peserta_kelas(kelas.kode)
            semua_na = [s.nilai[(nim, kelas.kode)].nilai_akhir for nim in peserta if (nim, kelas.kode) in s.nilai]
            rata = f"{sum(semua_na) / len(semua_na):.2f}" if semua_na else "-"
            baris.append([kelas.kode, s.mk_kelas(kelas.kode).nama, s.dosen[kelas.nidn].nama,
                          f"{len(peserta)}/{kelas.kapasitas}", f"{len(semua_na)}/{len(peserta)}", rata])
        tabel(["Kelas", "Mata Kuliah", "Dosen", "Peserta", "Dinilai", "Rata NA"], baris)

        print("\n  SEBARAN NILAI HURUF")
        semua_huruf = [n.huruf for n in s.nilai.values()]
        print("  " + " | ".join(f"{huruf}: {semua_huruf.count(huruf)}" for _, huruf, _ in Nilai.KONVERSI))
