"""
==========================================================
  Facial Absenta - Sistem Absensi Face Recognition
  Kelompok 7 | UPI Kampus Cibiru
==========================================================
Entry point aplikasi.
Jalankan aplikasi:               python main.py
Tampilkan bantuan command line:  python main.py --help
"""

import argparse

from cli.menu import menu_utama
from storage.db_handler import init_db


def parse_args():
    """Membaca argumen command line (-h / --help)."""
    parser = argparse.ArgumentParser(
        prog="facial_absenta",
        description="Facial Absenta - Sistem Absensi Face Recognition Berbasis CLI",
    )
    return parser.parse_args()


if __name__ == "__main__":
    parse_args()
    init_db()
    menu_utama()
