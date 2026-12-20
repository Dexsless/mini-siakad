# Laporan Tugas Besar UAS: Mini SIAKAD

**Mata kuliah:** Object Oriented Programming 1 (3 SKS)
**Kelas:** TIF RP 25F
**Kelompok:** _(isi nama/nomor kelompok)_

---

## 1. Deskripsi

Mini SIAKAD adalah sistem informasi akademik sederhana berbasis CLI yang ditulis dengan Python dan pendekatan Object-Oriented Programming. Seluruh data disimpan di `data/siakad.json`. Program hanya memakai library standar Python.

Sistem ini bukan sekadar kumpulan menu CRUD, karena datanya saling bergantung:

```mermaid
flowchart LR
    A[Admin/BAAK<br/>mahasiswa, dosen,<br/>mata kuliah, kelas, jadwal] -->|kelas + jadwal| M1[Mahasiswa<br/>mengisi KRS]
    M1 -->|peserta kelas| D[Dosen<br/>input & ubah nilai]
    D -->|nilai| M2[Mahasiswa<br/>nilai, transkrip, IPK]
    D -->|nilai| L[Admin<br/>laporan akademik]
    M1 -->|KRS| L
```

- Mahasiswa hanya bisa mengambil kelas yang **dibuat dan dijadwalkan admin**.
- Dosen hanya bisa menilai mahasiswa yang **mengambil kelasnya di KRS**.
- Transkrip, IPK, dan laporan admin dihitung dari **nilai yang diinput dosen**.
- Penghapusan data dijaga agar relasinya tidak rusak. Contohnya, dosen yang masih mengampu kelas tidak bisa dihapus, kelas yang sudah diambil mahasiswa tidak bisa dihapus, dan kelas yang sudah dinilai tidak bisa dibatalkan dari KRS.

## 2. Fitur

### 2.1 Login

- Login memakai username dan password. Password disimpan dalam bentuk hash SHA-256, bukan teks asli, dan diketik tanpa terlihat di layar (`getpass`).
- Jika username **atau** password salah, pesan yang muncul sama, sehingga orang lain tidak bisa menebak username mana yang terdaftar.
- Setelah login, `SIAKAD` memanggil `pengguna.tampilkan_menu()`. Menu yang muncul ditentukan oleh class objek pengguna (Admin, Dosen, atau Mahasiswa), sehingga pengguna **tidak mungkin membuka menu peran lain**.
- Setiap menu peran memiliki pilihan `0. Logout` yang kembali ke menu login.

### 2.2 Menu Admin/BAAK (`admin.py`)

| Menu | Isi |
|------|-----|
| Kelola Data Mahasiswa | Tambah, tampilkan, ubah (termasuk reset password), dan hapus. Menghapus mahasiswa ikut menghapus KRS dan nilainya, setelah konfirmasi. |
| Kelola Data Dosen | Tambah, tampilkan, ubah, dan hapus. Penghapusan ditolak jika dosen masih mengampu kelas. |
| Kelola Mata Kuliah | Tambah, tampilkan, ubah, dan hapus. Penghapusan ditolak jika mata kuliah masih punya kelas. |
| Kelola Kelas Perkuliahan | Membuat kelas dengan memilih mata kuliah, dosen pengampu, dan kapasitas. Kapasitas tidak boleh di bawah jumlah peserta. |
| Kelola Jadwal Perkuliahan | Mengatur hari, jam, dan ruangan. Jadwal ditolak jika ruang bentrok, dosen bentrok, atau peserta kelas jadi punya jadwal bentrok. |
| Lihat Data KRS Mahasiswa | Daftar mahasiswa yang mengambil mata kuliah tertentu, dari semua kelasnya. |
| Laporan Akademik | Ringkasan jumlah data, rekap per mahasiswa (SKS dan IPK), rekap per kelas (peserta, jumlah dinilai, rata-rata NA), dan sebaran nilai huruf. |

### 2.3 Menu Dosen (`dosen.py`)

| Menu | Isi |
|------|-----|
| Profil Dosen | NIDN, nama, program studi |
| Lihat Jadwal Mengajar | Kelas yang diampu beserta jadwal dan jumlah peserta |
| Lihat Daftar Mahasiswa | Peserta kelas yang dipilih (hanya kelas milik dosen tersebut) |
| Input Nilai Mahasiswa | Kehadiran, tugas, UTS, dan UAS (0–100) untuk mahasiswa yang belum dinilai |
| Ubah Nilai Mahasiswa | Memperbarui nilai. Input kosong berarti nilai lama tetap dipakai. |
| Rekap Nilai Perkuliahan | Seluruh nilai di satu kelas beserta rata-rata NA |

### 2.4 Menu Mahasiswa (`mahasiswa.py`)

| Menu | Isi |
|------|-----|
| Profil Mahasiswa | Identitas, total SKS di KRS, dan IPK |
| Lihat Mata Kuliah | Kelas yang sudah dijadwalkan, beserta dosen, jadwal, dan sisa kuota |
| Pengisian KRS | Mengambil atau membatalkan kelas, dengan validasi oleh class `KRS` |
| Lihat KRS Saya | Kelas yang diambil dan total SKS |
| Jadwal Perkuliahan | Jadwal dari KRS, diurutkan per hari dan jam |
| Lihat Nilai | Komponen nilai, NA, dan huruf per mata kuliah |
| Transkrip Nilai | Mata kuliah yang sudah dinilai, SKS × bobot, dan IPK |

Aturan validasi KRS (`KRS.tambah`):

1. Kelas harus sudah dijadwalkan.
2. Mata kuliah yang sama tidak boleh diambil dua kali.
3. Jadwal tidak boleh bentrok dengan kelas lain di KRS.
4. Kelas yang sudah penuh tidak bisa diambil.
5. Total SKS maksimal 24.

## 3. Implementasi OOP

### 3.1 Daftar class

| No | Class | File | Tanggung jawab |
|----|-------|------|----------------|
| 1 | `Pengguna` | `pengguna.py` | Class induk abstrak: `username`, `nama`, password (hash), `login()`, `logout()`, `tampilkan_menu()` |
| 2 | `Admin` | `admin.py` | Mewarisi `Pengguna`: kelola data, kelas, jadwal, KRS, dan laporan |
| 3 | `Dosen` | `dosen.py` | Mewarisi `Pengguna`: NIDN, prodi, jadwal mengajar, dan nilai |
| 4 | `Mahasiswa` | `mahasiswa.py` | Mewarisi `Pengguna`: NIM, prodi, angkatan, KRS, nilai, dan transkrip |
| 5 | `MataKuliah` | `akademik.py` | Kode, nama, dan SKS |
| 6 | `KelasKuliah` | `akademik.py` | Kelas: mata kuliah, dosen pengampu, kapasitas, jadwal, dan cek bentrok |
| 7 | `KRS` | `akademik.py` | Pengambilan dan pembatalan kelas beserta seluruh validasinya |
| 8 | `Nilai` | `akademik.py` | Komponen nilai, perhitungan NA, konversi huruf, dan bobot |
| 9 | `SIAKAD` | `siakad.py` | Alur utama (menu login), penampung semua objek, dan pencarian bersama |
| 10 | `PenyimpananJSON` | `penyimpanan.py` | Membaca dan menyimpan seluruh data ke file JSON |

### 3.2 Diagram class

```mermaid
classDiagram
    class Pengguna {
        <<abstract>>
        +username
        +nama
        #_password_hash
        +login(password) bool
        +logout()
        +ganti_password(baru)
        +tampilkan_menu(siakad)
        +daftar_menu(siakad)*
        +to_dict() dict
    }
    class Admin
    class Dosen {
        +nidn
        +prodi
        +input_nilai(siakad)
        +ubah_nilai(siakad)
        +rekap_nilai(siakad)
    }
    class Mahasiswa {
        +nim
        +prodi
        +angkatan
        +ambil_kelas(siakad)
        +transkrip(siakad)
    }
    class MataKuliah {
        +kode
        +nama
        +sks
    }
    class KelasKuliah {
        +kode
        +kode_mk
        +nidn
        +kapasitas
        +hari
        +jam_mulai
        +jam_selesai
        +ruang
        +bentrok_dengan(lain) bool
    }
    class KRS {
        +nim
        +daftar_kelas
        +tambah(kelas, siakad)
        +batal(kode_kelas, siakad)
        +total_sks(siakad) int
    }
    class Nilai {
        +kehadiran
        +tugas
        +uts
        +uas
        +nilai_akhir float
        +huruf str
        +bobot int
        +ubah(k, t, u, a)
    }
    class SIAKAD {
        +jalankan()
        +login() Pengguna
        +simpan()
        +ipk(nim)
    }
    class PenyimpananJSON {
        +path
        +muat() dict
        +simpan(data)
    }
    Pengguna <|-- Admin
    Pengguna <|-- Dosen
    Pengguna <|-- Mahasiswa
    SIAKAD *-- PenyimpananJSON
    SIAKAD o-- Pengguna
    SIAKAD o-- MataKuliah
    SIAKAD o-- KelasKuliah
    SIAKAD o-- KRS
    SIAKAD o-- Nilai
    KelasKuliah --> MataKuliah : kode_mk
    KelasKuliah --> Dosen : nidn
    KRS --> KelasKuliah : daftar_kelas
    Nilai --> KelasKuliah : kode_kelas
```

### 3.3 Konsep OOP yang dipakai

**Inheritance (pewarisan).** `Admin`, `Dosen`, dan `Mahasiswa` mewarisi `Pengguna`, sehingga `login()`, `logout()`, `ganti_password()`, dan `tampilkan_menu()` cukup ditulis sekali. `Dosen` dan `Mahasiswa` memanggil `super().__init__(...)` lalu menambah atribut sendiri (NIDN/NIM, prodi, angkatan).

```python
class Mahasiswa(Pengguna):
    def __init__(self, nim, nama, prodi, angkatan, password_hash):
        super().__init__(nim, nama, password_hash)  # username mahasiswa = NIM
        self.nim = nim
        ...
```

**Abstraction.** `Pengguna` adalah class abstrak (`ABC`) dengan method abstrak `daftar_menu()`. `Pengguna` tidak bisa dibuat langsung sebagai objek. Setiap subclass wajib menentukan menunya sendiri.

**Polymorphism.** `SIAKAD.sesi_login()` cukup memanggil `pengguna.tampilkan_menu(self)` tanpa memeriksa peran. `tampilkan_menu()` memanggil `self.daftar_menu()`, yang isinya berbeda di `Admin`, `Dosen`, dan `Mahasiswa`. Inilah yang membuat pengguna otomatis diarahkan ke menu sesuai perannya. `to_dict()` juga di-override di `Dosen` dan `Mahasiswa` agar atribut tambahannya ikut tersimpan.

```python
def sesi_login(self):
    pengguna = self.login()
    if pengguna:
        pengguna.tampilkan_menu(self)  # menu yang muncul sesuai class pengguna
```

**Encapsulation.**

- Password disimpan di atribut terlindung `_password_hash` dan hanya dicek lewat `login()` (perbandingan hash dengan `hmac.compare_digest`) atau diganti lewat `ganti_password()`.
- `Nilai.ubah()` menolak komponen di luar 0–100. `nilai_akhir`, `huruf`, dan `bobot` adalah `@property` yang selalu dihitung dari komponen, sehingga tidak bisa tidak sinkron.
- Aturan pengambilan KRS hanya ada di `KRS.tambah()` dan `KRS.batal()`. Menu mahasiswa tidak perlu tahu detail validasinya.

**Composition dan asosiasi.** `SIAKAD` memiliki satu `PenyimpananJSON` dan menampung semua objek dalam dictionary (`self.mahasiswa`, `self.kelas`, `self.krs`, `self.nilai`, dan seterusnya). `KelasKuliah` terhubung ke `MataKuliah` dan `Dosen` lewat kode, `KRS` ke `KelasKuliah`, dan `Nilai` ke pasangan (NIM, kelas).

## 4. Penanganan Input dan Error

Program tidak crash walaupun input salah:

- Semua input lewat fungsi di `utils.py` (`input_teks`, `input_angka`, `input_jam`, `input_pilihan`). Fungsi-fungsi ini mengulang pertanyaan sampai inputnya valid: pilihan menu di luar daftar, huruf saat diminta angka, angka di luar rentang, atau format jam yang salah.
- Pelanggaran aturan bisnis (KRS bentrok, kelas penuh, data tidak ditemukan, data masih dipakai) dilempar sebagai `ValueError`. Pesan error ditangkap di `jalankan_menu()` lalu ditampilkan, dan menu muncul lagi.
- `Ctrl+C` atau akhir input menutup program dengan rapi. Data tetap aman karena setiap perubahan langsung disimpan.
- Jika `data/siakad.json` rusak, program berhenti dengan pesan yang jelas dan **tidak menimpa** file tersebut, sehingga data masih bisa diperbaiki.

## 5. Penyimpanan JSON

Satu file `data/siakad.json` berisi tujuh daftar: `admin`, `dosen`, `mahasiswa`, `matakuliah`, `kelas`, `krs`, dan `nilai`. Setiap class punya `to_dict()` untuk disimpan. Saat dibaca, `SIAKAD` membuat ulang objeknya dengan `Class(**data)`.

- Data contoh hanya dibuat **sekali**, saat file belum ada. Setelah itu semua data dibaca dari JSON dan dikelola lewat menu admin, tidak ditulis permanen di source code.
- `PenyimpananJSON.simpan()` menulis ke file sementara lalu `os.replace()`, sehingga file lama tidak rusak bila program terhenti saat menyimpan.

## 6. Pengujian

`python -m unittest -v` menjalankan 5 pengujian di `test_siakad.py`:

1. Perhitungan NA, konversi huruf (termasuk tepat di batas 85), dan penolakan nilai di luar 0–100.
2. Login benar dan salah.
3. Seluruh aturan KRS: mata kuliah ganda, jadwal bentrok, kelas penuh, SKS melebihi batas, dan pembatalan kelas yang sudah dinilai.
4. Data tetap ada setelah program dibuka ulang.
5. Alur lengkap lewat menu: admin membuat mata kuliah, kelas, jadwal, dan mahasiswa; mahasiswa mengisi KRS; dosen menginput dan mengubah nilai; transkrip menampilkan IPK. Input salah sengaja disisipkan di tengah alur.

## 7. Kontribusi Anggota

| Nama | NPM | Kontribusi |
|------|-----|------------|
| _(isi)_ | _(isi)_ | `SIAKAD`, `PenyimpananJSON`, `main.py`, integrasi alur |
| _(isi)_ | _(isi)_ | `Admin`: CRUD mahasiswa, dosen, mata kuliah, kelas, jadwal, laporan |
| _(isi)_ | _(isi)_ | `Dosen` dan `Nilai`: input, ubah, rekap nilai, konversi huruf |
| _(isi)_ | _(isi)_ | `Mahasiswa`, `KRS`, `KelasKuliah`: pengisian KRS, validasi, jadwal, transkrip |
| _(isi)_ | _(isi)_ | `Pengguna`, `utils.py`, pengujian, README, dan laporan |
