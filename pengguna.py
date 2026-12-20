"""Class induk (parent) semua pengguna sistem."""
import hashlib
import hmac
from abc import ABC, abstractmethod

from utils import jalankan_menu


def hash_password(password):
    # shortcut: sha256 tanpa salt, cukup untuk tugas kuliah; sistem nyata pakai hashlib.scrypt + salt
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


class Pengguna(ABC):
    """Abstraksi pengguna. Admin, Dosen, dan Mahasiswa mewarisi class ini."""

    peran = "Pengguna"

    def __init__(self, username, nama, password_hash):
        self.username = username
        self.nama = nama
        self._password_hash = password_hash  # enkapsulasi: password hanya dicek lewat login()

    def login(self, password):
        return hmac.compare_digest(hash_password(password), self._password_hash)

    def logout(self):
        print(f"\n{self.nama} telah logout.")

    def ganti_password(self, password_baru):
        self._password_hash = hash_password(password_baru)

    def tampilkan_menu(self, siakad):
        """Menu dibangun dari daftar_menu() milik subclass (polymorphism)."""
        jalankan_menu(f"MENU {self.peran.upper()} - {self.nama}", self.daftar_menu(siakad), "Logout")
        self.logout()

    @abstractmethod
    def daftar_menu(self, siakad):
        """Kembalikan list (label, fungsi) berisi menu khusus peran ini."""

    def to_dict(self):
        return {"username": self.username, "nama": self.nama, "password_hash": self._password_hash}
