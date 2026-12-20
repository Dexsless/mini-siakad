"""Class Dosen: melihat kelas yang diampu dan mengelola nilai mahasiswanya."""
from akademik import KOLOM_NILAI, Nilai
from pengguna import Pengguna
from utils import input_angka, input_teks, judul, tabel


class Dosen(Pengguna):
    peran = "Dosen"

    def __init__(self, nidn, nama, prodi, password_hash):
        super().__init__(nidn, nama, password_hash)  # username dosen = NIDN
        self.nidn = nidn
        self.prodi = prodi

    def to_dict(self):
        return {"nidn": self.nidn, "nama": self.nama, "prodi": self.prodi, "password_hash": self._password_hash}

    def daftar_menu(self, s):
        return [
            ("Profil Dosen", self.profil),
            ("Lihat Jadwal Mengajar", lambda: self.jadwal_mengajar(s)),
            ("Lihat Daftar Mahasiswa", lambda: self.daftar_mahasiswa(s)),
            ("Input Nilai Mahasiswa", lambda: self.input_nilai(s)),
            ("Ubah Nilai Mahasiswa", lambda: self.ubah_nilai(s)),
            ("Rekap Nilai Perkuliahan", lambda: self.rekap_nilai(s)),
        ]

    def profil(self):
        judul("PROFIL DOSEN")
        print(f"  NIDN          : {self.nidn}")
        print(f"  Nama          : {self.nama}")
        print(f"  Program Studi : {self.prodi}")

    def jadwal_mengajar(self, s):
        judul("JADWAL MENGAJAR")
        s.tampilkan_kelas(s.kelas_dosen(self.nidn))

    def _pilih_kelas(self, s):
        """Dosen hanya boleh memilih kelas yang ia ampu sendiri."""
        kelas_saya = s.kelas_dosen(self.nidn)
        if not kelas_saya:
            raise ValueError("Anda belum mengampu kelas apa pun.")
        judul("KELAS YANG ANDA AMPU")
        s.tampilkan_kelas(kelas_saya)
        kode = input_teks("Kode kelas: ").upper()
        for kelas in kelas_saya:
            if kelas.kode == kode:
                return kelas
        raise ValueError(f"Kelas {kode} tidak ada di daftar kelas yang Anda ampu.")

    def daftar_mahasiswa(self, s):
        kelas = self._pilih_kelas(s)
        judul(f"MAHASISWA KELAS {kelas.kode}")
        peserta = [s.mahasiswa[nim] for nim in s.peserta_kelas(kelas.kode)]
        tabel(["NIM", "Nama", "Prodi", "Angkatan"], [[m.nim, m.nama, m.prodi, m.angkatan] for m in peserta])
        print(f"  Total: {len(peserta)} mahasiswa")

    def _input_komponen(self, lama=None):
        """Minta 4 komponen nilai. Saat mengubah (`lama` ada), input kosong = pakai nilai lama."""
        hasil = []
        for label, atribut in [("Kehadiran", "kehadiran"), ("Tugas", "tugas"), ("UTS", "uts"), ("UAS", "uas")]:
            nilai_lama = getattr(lama, atribut) if lama else None
            keterangan = f"[{nilai_lama:g}]" if lama else "(0-100)"
            baru = input_angka(f"  {label:<10}{keterangan}: ", 0, 100, desimal=True, boleh_kosong=lama is not None)
            hasil.append(nilai_lama if baru is None else baru)
        return hasil

    def _tabel_nilai(self, s, kelas, daftar_nim):
        tabel(["NIM", "Nama"] + KOLOM_NILAI, [[nim, s.mahasiswa[nim].nama] + s.baris_nilai(nim, kelas.kode)
                                              for nim in daftar_nim])

    def input_nilai(self, s):
        kelas = self._pilih_kelas(s)
        belum = [nim for nim in s.peserta_kelas(kelas.kode) if (nim, kelas.kode) not in s.nilai]
        if not belum:
            raise ValueError("Tidak ada mahasiswa yang belum dinilai di kelas ini.")
        judul(f"BELUM DINILAI - {kelas.kode}")
        tabel(["NIM", "Nama"], [[nim, s.mahasiswa[nim].nama] for nim in belum])
        nim = input_teks("NIM: ")
        if nim not in belum:
            raise ValueError(f"NIM {nim} tidak ada di daftar mahasiswa yang belum dinilai.")
        nilai = Nilai(nim, kelas.kode, *self._input_komponen())
        s.nilai[(nim, kelas.kode)] = nilai
        s.simpan()
        print(f"  Nilai tersimpan. NA = {nilai.nilai_akhir:.2f} ({nilai.huruf})")

    def ubah_nilai(self, s):
        kelas = self._pilih_kelas(s)
        sudah = [nim for nim in s.peserta_kelas(kelas.kode) if (nim, kelas.kode) in s.nilai]
        if not sudah:
            raise ValueError("Belum ada nilai di kelas ini. Gunakan menu Input Nilai.")
        judul(f"NILAI {kelas.kode}")
        self._tabel_nilai(s, kelas, sudah)
        nim = input_teks("NIM yang diubah: ")
        if nim not in sudah:
            raise ValueError(f"NIM {nim} belum punya nilai di kelas ini.")
        nilai = s.nilai[(nim, kelas.kode)]
        print("  (kosongkan untuk mempertahankan nilai lama)")
        nilai.ubah(*self._input_komponen(nilai))
        s.simpan()
        print(f"  Nilai diperbarui. NA = {nilai.nilai_akhir:.2f} ({nilai.huruf})")

    def rekap_nilai(self, s):
        kelas = self._pilih_kelas(s)
        peserta = s.peserta_kelas(kelas.kode)
        judul(f"REKAP NILAI {kelas.kode} - {s.mk_kelas(kelas.kode).nama}")
        self._tabel_nilai(s, kelas, peserta)
        semua_na = [s.nilai[(nim, kelas.kode)].nilai_akhir for nim in peserta if (nim, kelas.kode) in s.nilai]
        if semua_na:
            print(f"  Dinilai: {len(semua_na)}/{len(peserta)} | Rata-rata NA: {sum(semua_na) / len(semua_na):.2f}")
