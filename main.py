"""Titik masuk program Mini SIAKAD. Jalankan: python main.py"""
import os
import sys

from siakad import SIAKAD

FILE_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "siakad.json")


def main():
    try:
        sistem = SIAKAD(FILE_DATA)
    except (ValueError, KeyError, TypeError) as e:
        # file tidak ditimpa agar data yang rusak masih bisa diperbaiki manual
        print(f"File data tidak bisa dibaca ({FILE_DATA}): {e}")
        print("Perbaiki file tersebut, atau hapus agar dibuat ulang dengan data awal.")
        sys.exit(1)
    try:
        sistem.jalankan()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram dihentikan.")  # data sudah tersimpan setiap kali ada perubahan
    print("Terima kasih telah menggunakan Mini SIAKAD.")


if __name__ == "__main__":
    main()
