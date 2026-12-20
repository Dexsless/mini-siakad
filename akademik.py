"""Class data akademik: MataKuliah, KelasKuliah, KRS, dan Nilai."""

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu"]
MAKS_SKS = 24
KOLOM_NILAI = ["Hadir", "Tugas", "UTS", "UAS", "NA", "Huruf"]


class MataKuliah:
    def __init__(self, kode, nama, sks):
        self.kode = kode
        self.nama = nama
        self.sks = sks

    def to_dict(self):
        return {"kode": self.kode, "nama": self.nama, "sks": self.sks}


class KelasKuliah:
    """Satu kelas dari sebuah mata kuliah: dosen pengampu, kapasitas, dan jadwal."""

    def __init__(self, kode, kode_mk, nidn, kapasitas, hari="", jam_mulai="", jam_selesai="", ruang=""):
        self.kode = kode
        self.kode_mk = kode_mk
        self.nidn = nidn
        self.kapasitas = kapasitas
        self.hari = hari
        self.jam_mulai = jam_mulai
        self.jam_selesai = jam_selesai
        self.ruang = ruang

    def sudah_dijadwalkan(self):
        return bool(self.hari)

    def teks_jadwal(self):
        if not self.sudah_dijadwalkan():
            return "Belum dijadwalkan"
        return f"{self.hari} {self.jam_mulai}-{self.jam_selesai} ({self.ruang})"

    def bentrok_dengan(self, lain):
        """True jika hari sama dan rentang jam beririsan. Jam 'HH:MM' aman dibandingkan sebagai teks."""
        return (self.sudah_dijadwalkan() and self.hari == lain.hari
                and self.jam_mulai < lain.jam_selesai and lain.jam_mulai < self.jam_selesai)

    def urutan_jadwal(self):
        """Kunci pengurutan: hari, lalu jam. Kelas tanpa jadwal di akhir."""
        return (HARI.index(self.hari) if self.hari in HARI else len(HARI), self.jam_mulai, self.kode)

    def to_dict(self):
        return {"kode": self.kode, "kode_mk": self.kode_mk, "nidn": self.nidn, "kapasitas": self.kapasitas,
                "hari": self.hari, "jam_mulai": self.jam_mulai, "jam_selesai": self.jam_selesai, "ruang": self.ruang}


class KRS:
    """Kartu Rencana Studi satu mahasiswa: daftar kode kelas yang diambil beserta validasinya."""

    def __init__(self, nim, daftar_kelas=None):
        self.nim = nim
        self.daftar_kelas = list(daftar_kelas or [])

    def total_sks(self, siakad):
        return sum(siakad.mk_kelas(kode).sks for kode in self.daftar_kelas)

    def tambah(self, kelas, siakad):
        """Validasi lalu tambahkan kelas. Melempar ValueError berisi alasan jika ditolak."""
        if not kelas.sudah_dijadwalkan():
            raise ValueError(f"Kelas {kelas.kode} belum dijadwalkan, belum bisa diambil.")
        for kode in self.daftar_kelas:
            lain = siakad.kelas[kode]
            if lain.kode_mk == kelas.kode_mk:
                raise ValueError(f"Mata kuliah {kelas.kode_mk} sudah diambil di kelas {kode}.")
            if kelas.bentrok_dengan(lain):
                raise ValueError(f"Jadwal bentrok dengan {kode}: {lain.teks_jadwal()}.")
        if len(siakad.peserta_kelas(kelas.kode)) >= kelas.kapasitas:
            raise ValueError(f"Kelas {kelas.kode} sudah penuh.")
        sks_baru = self.total_sks(siakad) + siakad.mk_kelas(kelas.kode).sks
        if sks_baru > MAKS_SKS:
            raise ValueError(f"Total SKS menjadi {sks_baru}, melebihi batas {MAKS_SKS} SKS.")
        self.daftar_kelas.append(kelas.kode)

    def batal(self, kode_kelas, siakad):
        if kode_kelas not in self.daftar_kelas:
            raise ValueError(f"Kelas {kode_kelas} tidak ada di KRS Anda.")
        if (self.nim, kode_kelas) in siakad.nilai:
            raise ValueError("Kelas ini sudah dinilai dosen, tidak bisa dibatalkan.")
        self.daftar_kelas.remove(kode_kelas)

    def to_dict(self):
        return {"nim": self.nim, "daftar_kelas": self.daftar_kelas}


class Nilai:
    """Nilai satu mahasiswa di satu kelas. NA = 0,1*Kehadiran + 0,2*Tugas + 0,3*UTS + 0,4*UAS."""

    # (batas bawah nilai akhir, huruf, bobot) -- sama dengan tabel konversi di README
    KONVERSI = [(85, "A", 4), (70, "B", 3), (55, "C", 2), (40, "D", 1), (0, "E", 0)]

    def __init__(self, nim, kode_kelas, kehadiran, tugas, uts, uas):
        self.nim = nim
        self.kode_kelas = kode_kelas
        self.ubah(kehadiran, tugas, uts, uas)

    def ubah(self, kehadiran, tugas, uts, uas):
        for komponen in (kehadiran, tugas, uts, uas):
            if not 0 <= komponen <= 100:
                raise ValueError("Setiap komponen nilai harus 0-100.")
        self.kehadiran, self.tugas, self.uts, self.uas = kehadiran, tugas, uts, uas

    @property
    def nilai_akhir(self):
        return round(0.1 * self.kehadiran + 0.2 * self.tugas + 0.3 * self.uts + 0.4 * self.uas, 2)

    def _konversi(self):
        return next((huruf, bobot) for batas, huruf, bobot in self.KONVERSI if self.nilai_akhir >= batas)

    @property
    def huruf(self):
        return self._konversi()[0]

    @property
    def bobot(self):
        return self._konversi()[1]

    def ringkasan(self):
        """Isi baris tabel sesuai KOLOM_NILAI."""
        return [f"{self.kehadiran:g}", f"{self.tugas:g}", f"{self.uts:g}", f"{self.uas:g}",
                f"{self.nilai_akhir:.2f}", self.huruf]

    def to_dict(self):
        return {"nim": self.nim, "kode_kelas": self.kode_kelas, "kehadiran": self.kehadiran,
                "tugas": self.tugas, "uts": self.uts, "uas": self.uas}
