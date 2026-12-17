"""
Konfigurasi sistem & kredensial untuk Facial Absenta.
Membaca dan menyimpan nilai konfigurasi ke file .env (menggunakan python-dotenv).
"""

import os
from pathlib import Path
from dotenv import load_dotenv, set_key

# Path root project & file .env
BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"

# Muat variabel dari .env jika file tersedia
load_dotenv(dotenv_path=ENV_PATH)

# Kredensial admin default (digunakan untuk inisialisasi akun admin di DB)
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME") or "admin"
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD") or "admin123"


def _resolve_path(raw_path):
    """Mengubah path relatif menjadi path absolut terhadap root project."""
    p = Path(raw_path)
    return str(p if p.is_absolute() else BASE_DIR / p)


# Path penyimpanan folder CSV database, log unknown, dan hasil ekspor laporan
DATA_DIR = _resolve_path(os.getenv("DATA_DIR") or "storage/data")
UNKNOWN_LOG_PATH = _resolve_path(os.getenv("UNKNOWN_LOG_PATH") or "logs/unknown_attempts.log")
EXPORT_DIR = _resolve_path(os.getenv("EXPORT_DIR") or "exports")


def _baca_int(nama_env, default):
    """Membaca integer dari environment variable dengan fallback aman."""
    nilai = os.getenv(nama_env)
    if nilai is None or nilai.strip() == "":
        return default
    try:
        return int(nilai)
    except (TypeError, ValueError):
        return default


def _baca_float(nama_env, default):
    """Membaca float dari environment variable dengan fallback aman."""
    nilai = os.getenv(nama_env)
    if nilai is None or nilai.strip() == "":
        return default
    try:
        return float(nilai)
    except (TypeError, ValueError):
        return default


# Konfigurasi teknis sistem (dapat diubah saat runtime via Menu 4)
config = {
    "camera_index": _baca_int("CAMERA_INDEX", 0),
    "threshold": _baca_float("TOLERANCE_THRESHOLD", 0.6),
    "anti_duplicate_delay_menit": _baca_int("ANTI_DUPLICATE_DELAY", 30),
}


def simpan_config(env_file=None):
    """
    Menyimpan perubahan konfigurasi ke file .env agar permanen saat restart.
    Jika file .env belum ada, akan dibuat otomatis.
    """
    env_path = Path(env_file or ENV_PATH)
    if not env_path.exists():
        env_path.write_text(
            f"ADMIN_USERNAME={ADMIN_USERNAME}\n"
            f"ADMIN_PASSWORD={ADMIN_PASSWORD}\n",
            encoding="utf-8",
        )

    set_key(str(env_path), "CAMERA_INDEX", str(config["camera_index"]), quote_mode="never")
    set_key(str(env_path), "TOLERANCE_THRESHOLD", str(config["threshold"]), quote_mode="never")
    set_key(str(env_path), "ANTI_DUPLICATE_DELAY", str(config["anti_duplicate_delay_menit"]), quote_mode="never")