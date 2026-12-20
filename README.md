# Mini SIAKAD

Mini SIAKAD (Sistem Informasi Akademik) berbasis **Python OOP** dengan tampilan **CLI** dan penyimpanan **file JSON**.
Dibuat untuk UAS Object Oriented Programming 1, kelas TIF RP 25F, Universitas Teknologi Bandung.

Alurnya saling terhubung:

1. **Admin/BAAK** mengelola mahasiswa, dosen, mata kuliah, kelas, dan jadwal.
2. **Mahasiswa** mengisi KRS dari kelas yang dibuat admin. KRS divalidasi: jadwal bentrok, kapasitas penuh, mata kuliah ganda, dan batas 24 SKS ditolak.
3. **Dosen** memberi nilai kepada mahasiswa yang ada di KRS kelasnya.
4. Mahasiswa melihat nilai, transkrip, dan IPK. Admin melihat laporan rekapnya.

Program hanya memakai library standar Python (`json`, `os`, `datetime`, `abc`, `hashlib`, `hmac`, `getpass`).

## Anggota Kelompok

| Nama | NPM | Peran |
|------|-----|-------|
| _(isi)_ | _(isi)_ | Ketua, `siakad.py`, `main.py`, `penyimpanan.py` |
| _(isi)_ | _(isi)_ | `admin.py`: menu Admin/BAAK |
| _(isi)_ | _(isi)_ | `dosen.py` dan class `Nilai` |
| _(isi)_ | _(isi)_ | `mahasiswa.py`, class `KRS`, `KelasKuliah` |
| _(isi)_ | _(isi)_ | `pengguna.py`, `utils.py`, pengujian, dokumentasi |

## Akun Uji

| Peran | Username | Password | Keterangan |
|-------|----------|----------|------------|
| Admin/BAAK | `admin` | `admin123` | |
| Dosen | `0412088801` | `dosen123` | Arif Hidayat: mengampu IF101-A dan IF103-A |
| Dosen | `0415079002` | `dosen123` | Rina Kusuma: mengampu IF102-A dan IF104-A |
| Mahasiswa | `2510001` | `mhs123` | KRS masih kosong, cocok untuk demo pengisian KRS |
| Mahasiswa | `2510002` | `mhs123` | Sudah punya KRS dan satu nilai |
| Mahasiswa | `2510003` | `mhs123` | KRS masih kosong |

Username dosen adalah NIDN, dan username mahasiswa adalah NIM. Saat menambah dosen atau mahasiswa baru, admin mengisi password awalnya.

## Aturan Konversi Nilai

Nilai akhir: **NA = (0,1 × Kehadiran) + (0,2 × Tugas) + (0,3 × UTS) + (0,4 × UAS)**. Setiap komponen bernilai 0–100.

| Nilai Akhir | Huruf | Bobot |
|-------------|-------|-------|
| 85 – 100    | A     | 4     |
| 70 – < 85   | B     | 3     |
| 55 – < 70   | C     | 2     |
| 40 – < 55   | D     | 1     |
| 0 – < 40    | E     | 0     |

IPK = Σ(SKS × bobot) / Σ SKS, dihitung dari mata kuliah yang sudah dinilai.

## Screenshot

Login dan menu Admin:

![Login dan menu admin](docs/screenshots/login-admin.png)

Validasi KRS (jadwal bentrok) di menu Mahasiswa:

![Pengisian KRS](docs/screenshots/krs-mahasiswa.png)

Rekap nilai di menu Dosen:

![Rekap nilai dosen](docs/screenshots/rekap-nilai-dosen.png)

Transkrip dan IPK mahasiswa:

![Transkrip mahasiswa](docs/screenshots/transkrip-mahasiswa.png)

## Cara Menjalankan

Syarat: Python 3.8 atau lebih baru. Tidak ada library yang perlu di-install.

```bash
git clone <link-repository-kelompok>
cd mini-siakad
python main.py
```

Di macOS atau Linux, gunakan `python3` jika perintah `python` tidak tersedia.

- Saat pertama kali dijalankan, program membuat `data/siakad.json` berisi data contoh dan akun uji di atas. Setiap perubahan langsung tersimpan ke file itu dan terbaca lagi saat program dibuka kembali.
- Untuk kembali ke data awal, hapus `data/siakad.json`.
- Untuk menjalankan pengujian otomatis: `python -m unittest -v`

## Struktur Project

```
mini-siakad/
├── main.py           # titik masuk program
├── siakad.py         # class SIAKAD: alur utama + data di memori
├── penyimpanan.py    # class PenyimpananJSON
├── pengguna.py       # class Pengguna (induk abstrak)
├── admin.py          # class Admin(Pengguna)
├── dosen.py          # class Dosen(Pengguna)
├── mahasiswa.py      # class Mahasiswa(Pengguna)
├── akademik.py       # class MataKuliah, KelasKuliah, KRS, Nilai
├── utils.py          # input tervalidasi, tabel, dan menu
├── test_siakad.py    # pengujian otomatis
├── data/siakad.json  # dibuat otomatis saat program dijalankan
└── docs/
    ├── laporan.md    # laporan: fitur, implementasi OOP, kontribusi
    └── screenshots/
```

## Skenario Demo Singkat

1. Login `admin`. Tambah mata kuliah, buat kelasnya, lalu atur jadwal. Bisa juga coba jadwal yang bentrok ruang agar terlihat penolakannya.
2. Logout, lalu login `2510001`. Buka **Pengisian KRS**, ambil `IF101-A`, lalu coba `IF104-A`: ditolak karena jadwalnya bentrok.
3. Logout, lalu login `0412088801`. Buka **Input Nilai** untuk `IF101-A`, lalu **Rekap Nilai**.
4. Logout, lalu login `2510001`. Buka **Lihat Nilai** dan **Transkrip** untuk melihat IPK.
5. Login `admin`, lalu buka **Laporan Akademik**.
