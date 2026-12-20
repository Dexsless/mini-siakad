"""Pengujian otomatis. Jalankan: python -m unittest -v"""
import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from akademik import Nilai
from siakad import SIAKAD


class TestSIAKAD(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.folder.name, "siakad.json")
        self.s = SIAKAD(self.path)

    def tearDown(self):
        self.folder.cleanup()

    def test_nilai_akhir_dan_huruf(self):
        n = Nilai("x", "k", 90, 85, 78, 82)
        self.assertEqual(n.nilai_akhir, 82.2)
        self.assertEqual((n.huruf, n.bobot), ("B", 3))
        self.assertEqual(Nilai("x", "k", 85, 85, 85, 85).huruf, "A")  # tepat di batas
        self.assertEqual(Nilai("x", "k", 0, 0, 0, 0).huruf, "E")
        with self.assertRaises(ValueError):
            Nilai("x", "k", 101, 0, 0, 0)

    def test_login(self):
        self.assertTrue(self.s.cari_pengguna("admin").login("admin123"))
        self.assertFalse(self.s.cari_pengguna("admin").login("salah"))
        self.assertTrue(self.s.cari_pengguna("2510001").login("mhs123"))
        self.assertIsNone(self.s.cari_pengguna("tidak-ada"))

    def test_validasi_krs(self):
        s, krs = self.s, self.s.krs_milik("2510001")
        krs.tambah(s.kelas["IF101-A"], s)
        with self.assertRaisesRegex(ValueError, "sudah diambil"):
            krs.tambah(s.kelas["IF101-A"], s)
        with self.assertRaisesRegex(ValueError, "bentrok"):
            krs.tambah(s.kelas["IF104-A"], s)
        s.kelas["IF102-A"].kapasitas = 1  # sudah diisi 2510002
        with self.assertRaisesRegex(ValueError, "penuh"):
            krs.tambah(s.kelas["IF102-A"], s)
        s.matakuliah["IF103"].sks = 22
        with self.assertRaisesRegex(ValueError, "melebihi"):
            krs.tambah(s.kelas["IF103-A"], s)
        with self.assertRaisesRegex(ValueError, "sudah dinilai"):
            s.krs_milik("2510002").batal("IF101-A", s)

    def test_data_tersimpan_setelah_program_dibuka_lagi(self):
        self.s.krs_milik("2510001").tambah(self.s.kelas["IF102-A"], self.s)
        self.s.simpan()
        ulang = SIAKAD(self.path)
        self.assertEqual(ulang.krs["2510001"].daftar_kelas, ["IF102-A"])
        self.assertEqual(ulang.ipk("2510002"), (3.0, 3))

    def test_alur_lengkap_lewat_menu(self):
        """Admin buat MK, kelas, jadwal, mahasiswa -> mahasiswa isi KRS -> dosen input nilai -> transkrip.
        Input yang salah disisipkan untuk memastikan program tidak crash."""
        ketikan = [
            "1", "admin",                                   # login dengan password salah
            "1", "admin",                                   # login admin
            "abc", "9", "3", "1", "if105", "Kecerdasan Buatan", "x", "3", "0",   # tambah MK (input salah dulu)
            "4", "1", "IF105", "IF105-A", "0412088801", "40", "0",              # buat kelas
            "5", "2", "IF105-A", "kamis", "25:00", "08:00", "07:00", "0",       # jam selesai < mulai -> ditolak
            "5", "2", "IF105-A", "Kamis", "08:00", "10:00", "r.301", "0",       # atur jadwal
            "1", "1", "2510009", "Dewi Anggraini", "Teknik Informatika", "1990x", "2025", "rahasia", "0",
            "0",                                            # logout admin
            "1", "2510009",                                 # login mahasiswa baru
            "3", "1", "IF105-A", "1", "IF101-A", "1", "IF104-A", "0",   # KRS: IF104-A bentrok -> ditolak
            "4", "0",
            "1", "0412088801",                              # login dosen
            "4", "IF105-A", "2510009", "100", "90", "80", "abc", "85",  # input nilai
            "5", "IF105-A", "2510009", "", "", "", "",                   # ubah nilai: semua tetap
            "6", "IF105-A", "0",
            "1", "2510009", "7", "0",                       # transkrip
            "0",                                            # keluar
        ]
        password = ["salah", "admin123", "rahasia", "dosen123", "rahasia"]
        keluaran = io.StringIO()
        with patch("builtins.input", side_effect=ketikan), patch("getpass.getpass", side_effect=password), \
                redirect_stdout(keluaran):
            self.s.jalankan()
        teks = keluaran.getvalue()

        self.assertIn("Login gagal", teks)
        self.assertIn("Jam selesai harus setelah jam mulai", teks)
        self.assertIn("Jadwal bentrok dengan IF101-A", teks)
        self.assertIn("NA = 86.00 (A)", teks)
        self.assertIn("IPK: 4.00", teks)

        ulang = SIAKAD(self.path)  # semua perubahan harus tetap ada setelah dibuka ulang
        self.assertEqual(ulang.kelas["IF105-A"].teks_jadwal(), "Kamis 08:00-10:00 (R.301)")
        self.assertEqual(ulang.krs["2510009"].daftar_kelas, ["IF105-A", "IF101-A"])
        self.assertEqual(ulang.nilai[("2510009", "IF105-A")].nilai_akhir, 86.0)


if __name__ == "__main__":
    unittest.main()
