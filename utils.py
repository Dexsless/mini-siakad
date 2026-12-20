"""Fungsi bantu input/output CLI.

Semua input pengguna lewat fungsi di sini dan selalu divalidasi,
sehingga program tidak crash walaupun pengguna salah mengetik.
"""
from datetime import datetime

LEBAR = 70


def judul(teks):
    print("\n" + "=" * LEBAR)
    print(teks.center(LEBAR))
    print("=" * LEBAR)


def input_teks(prompt, boleh_kosong=False):
    while True:
        teks = input(prompt).strip()
        if teks or boleh_kosong:
            return teks
        print("  ! Input tidak boleh kosong.")


def input_angka(prompt, minimum, maksimum, desimal=False, boleh_kosong=False):
    """Minta angka dalam rentang [minimum, maksimum]. Input kosong -> None jika boleh_kosong."""
    while True:
        teks = input(prompt).strip()
        if not teks and boleh_kosong:
            return None
        try:
            angka = float(teks.replace(",", ".")) if desimal else int(teks)
        except ValueError:
            print("  ! Harus berupa angka." if desimal else "  ! Harus berupa bilangan bulat.")
            continue
        if minimum <= angka <= maksimum:
            return angka
        print(f"  ! Angka harus antara {minimum} dan {maksimum}.")


def input_jam(prompt):
    while True:
        try:
            return datetime.strptime(input(prompt).strip(), "%H:%M").strftime("%H:%M")
        except ValueError:
            print("  ! Format jam harus HH:MM, contoh 08:00.")


def input_pilihan(prompt, pilihan):
    """Minta salah satu isi `pilihan` (tidak peka huruf besar/kecil) dan kembalikan bentuk aslinya."""
    peta = {str(p).lower(): p for p in pilihan}
    while True:
        teks = input(prompt).strip().lower()
        if teks in peta:
            return peta[teks]
        print(f"  ! Pilih salah satu: {', '.join(str(p) for p in pilihan)}.")


def konfirmasi(prompt):
    return input_pilihan(f"{prompt} (y/n): ", ["y", "n"]) == "y"


def tabel(header, baris):
    if not baris:
        print("  (belum ada data)")
        return
    baris = [[str(sel) for sel in b] for b in baris]
    lebar = [max(len(h), *(len(b[i]) for b in baris)) for i, h in enumerate(header)]
    pola = "  " + " | ".join(f"{{:<{w}}}" for w in lebar)
    print(pola.format(*header))
    print("  " + "-+-".join("-" * w for w in lebar))
    for b in baris:
        print(pola.format(*b))


def jalankan_menu(nama_menu, daftar, label_nol="Kembali"):
    """Tampilkan menu berulang sampai pengguna memilih 0.

    `daftar` berisi pasangan (label, fungsi). Kesalahan validasi (ValueError)
    ditampilkan sebagai pesan, lalu menu muncul lagi tanpa menghentikan program.
    """
    while True:
        judul(nama_menu)
        for nomor, (label, _) in enumerate(daftar, 1):
            print(f"  {nomor}. {label}")
        print(f"  0. {label_nol}")
        pilih = input_pilihan("Pilih menu: ", range(len(daftar) + 1))
        if pilih == 0:
            return
        try:
            daftar[pilih - 1][1]()
        except ValueError as e:
            print(f"  ! {e}")
