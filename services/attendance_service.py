"""
Logika pencatatan absensi, anti-duplikasi, dan log unknown.
"""

from datetime import datetime

from config.settings import config
from storage.db_handler import get_pengguna, get_riwayat_absensi, tambah_absensi
from engine.face_engine import scan_wajah


def proses_kehadiran():
    """
    Alur lengkap pencatatan kehadiran:
    1. Scan wajah (simulasi)
    2. Validasi ID pengguna
    3. Cek anti-duplikasi
    4. Catat ke riwayat

    Return: (status: str, detail: dict atau str)
        status: "berhasil", "unknown", "tidak_ditemukan", "duplikat"
    """
    id_terdeteksi = scan_wajah()
    waktu_sekarang = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # --- Wajah tidak dikenali ---
    if id_terdeteksi.lower() == "unknown":
        log = f"{waktu_sekarang} - Wajah tidak dikenal terdeteksi."
        return "unknown", log

    # --- Cek apakah ID terdaftar ---
    pengguna = get_pengguna(id_terdeteksi)
    if pengguna is None:
        return "tidak_ditemukan", id_terdeteksi

    # --- Cek duplikasi absensi hari ini ---
    hari_ini = datetime.now().strftime("%Y-%m-%d")
    for record in get_riwayat_absensi():
        if record["id_pengguna"] == id_terdeteksi and record["waktu"].startswith(hari_ini):
            return "duplikat", {
                "nama": pengguna["nama"],
                "delay": config["anti_duplicate_delay_menit"],
            }

    # --- Catat kehadiran ---
    record = tambah_absensi(id_terdeteksi, pengguna["nama"], waktu_sekarang)
    return "berhasil", {
        "nama": pengguna["nama"],
        "nim_nip": pengguna["nim_nip"],
        "waktu": waktu_sekarang,
    }
