"""Class PenyimpananJSON: membaca dan menyimpan seluruh data ke satu file JSON."""
import json
import os


class PenyimpananJSON:
    def __init__(self, path):
        self.path = path

    def muat(self):
        """Kembalikan isi file sebagai dict, atau None jika file belum ada."""
        if not os.path.exists(self.path):
            return None
        with open(self.path, encoding="utf-8") as f:
            return json.load(f)

    def simpan(self, data):
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        sementara = self.path + ".tmp"
        with open(sementara, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        # tulis ke file sementara lalu ganti sekaligus, agar file lama tidak rusak bila program terhenti saat menyimpan
        os.replace(sementara, self.path)
