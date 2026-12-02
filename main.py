"""
==========================================================
  Facial Absenta - Sistem Absensi Face Recognition
  Kelompok 7 | UPI Kampus Cibiru
==========================================================
Entry point aplikasi.
Jalankan mode normal (kamera):   python main.py
Jalankan mode simulasi (tanpa kamera): python main.py --sim
"""

import argparse

from cli.menu import menu_utama
from storage.db_handler import init_db


def parse_args():
    """Membaca argumen command line (--help / --sim)."""
    parser = argparse.ArgumentParser(
        prog="facial_absenta",
        description="Facial Absenta - Sistem Absensi Face Recognition Berbasis CLI",
    )
    parser.add_argument(
        "--sim",
        action="store_true",
        help="Jalankan dalam mode simulasi teks tanpa membuka kamera webcam",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    init_db()
    menu_utama(sim_mode=args.sim)
