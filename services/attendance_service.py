"""
Logika pencatatan absensi, anti-duplikasi berbasis jeda menit, dan log unknown.
"""

from datetime import datetime

from config.settings import config
from engine.face_engine import scan_wajah
from storage.db_handler import (
    catat_log_unknown,
    get_absensi_terakhir,
    get_pengguna,
    get_semua_biometrik,
    tambah_absensi,
)


def proses_kehadiran(sim_mode=False):
    """
    Alur lengkap pencatatan kehadiran:
    1. Ambil seluruh embedding terdaftar dari database
    2. Scan wajah (kamera real-time atau mode simulasi)
    3. Tangani pembatalan / error kamera / wajah unknown
    4. Validasi ID pengguna terdaftar
    5. Cek batas jeda anti-duplikasi (dalam menit)
    6. Catat kehadiran ke database

    Return: (status: str, detail: dict atau str)
      status: "berhasil", "unknown", "tidak_ditemukan", "duplikat", "batal", "error_kamera"
    """
    daftar_biometrik = get_semua_biometrik()
    status_scan, nilai = scan_wajah(daftar_biometrik, sim_mode=sim_mode)

    if status_scan == "batal":
        return "batal", nilai or "Pemindaian wajah dibatalkan."

    if status_scan == "error_kamera":
        return "error_kamera", nilai

    waktu_sekarang = datetime.now()
    waktu_str = waktu_sekarang.strftime("%Y-%m-%d %H:%M:%S")

    # --- Wajah tidak dikenali ---
    if status_scan == "unknown":
        path_log = catat_log_unknown(waktu_str)
        return "unknown", f"{waktu_str} - Wajah tidak dikenal dicatat ke {path_log}"

    # --- Cek apakah ID terdaftar (non-admin) ---
    pengguna = get_pengguna(nilai)
    if pengguna is None or pengguna["role"] == "Administrator":
        return "tidak_ditemukan", nilai

    # --- Cek anti-duplikasi berdasarkan jeda menit ---
    delay_menit = config["anti_duplicate_delay_menit"]
    terakhir_str = get_absensi_terakhir(nilai)
    if terakhir_str and delay_menit > 0:
        terakhir_dt = datetime.strptime(terakhir_str, "%Y-%m-%d %H:%M:%S")
        selisih_menit = (waktu_sekarang - terakhir_dt).total_seconds() / 60
        if selisih_menit < delay_menit:
            sisa_menit = max(1, int(round(delay_menit - selisih_menit)))
            return "duplikat", {
                "nama": pengguna["nama"],
                "delay": delay_menit,
                "sisa_menit": sisa_menit,
            }

    # --- Catat kehadiran ---
    tambah_absensi(nilai, timestamp_dt=waktu_sekarang, status="Hadir")
    return "berhasil", {
        "id_pengguna": nilai,
        "nama": pengguna["nama"],
        "nim_nip": pengguna["nim_nip"],
        "role": pengguna["role"],
        "waktu": waktu_str,
    }
