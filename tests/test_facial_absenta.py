"""
Pengujian otomatis (pytest) untuk Facial Absenta.
Menguji seluruh layer (storage, config, services, dan CLI) secara terisolasi
menggunakan database, log, folder ekspor, dan file .env sementara.
"""

import csv
import json
import zipfile
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch

import pandas as pd
import pytest

from cli import menu
from config import settings
from services.attendance_service import proses_kehadiran
from services.auth_service import validasi_login
from services.report_service import (
    ekspor_csv,
    ekspor_excel,
    ekspor_json,
    filter_absensi,
    validasi_tanggal,
)
from services.user_service import (
    daftar_pengguna_baru,
    edit_data_pengguna,
    hapus_data_pengguna,
    lihat_pengguna,
    lihat_semua_pengguna,
)
from storage import db_handler


@pytest.fixture(autouse=True)
def isolated_env(tmp_path, monkeypatch):
    """Mengisolasi folder CSV data, log unknown, folder export, dan config untuk setiap test."""
    data_dir = tmp_path / "data"
    unknown_log = tmp_path / "logs" / "unknown_attempts.log"
    export_dir = tmp_path / "exports"
    env_file = tmp_path / ".env"

    monkeypatch.setattr(settings, "DATA_DIR", str(data_dir))
    monkeypatch.setattr(settings, "UNKNOWN_LOG_PATH", str(unknown_log))
    monkeypatch.setattr(settings, "EXPORT_DIR", str(export_dir))
    monkeypatch.setattr(settings, "ENV_PATH", env_file)
    monkeypatch.setattr(settings, "ADMIN_USERNAME", "admin")
    monkeypatch.setattr(settings, "ADMIN_PASSWORD", "admin123")
    monkeypatch.setitem(settings.config, "camera_index", 0)
    monkeypatch.setitem(settings.config, "threshold", 0.6)
    monkeypatch.setitem(settings.config, "anti_duplicate_delay_menit", 30)

    db_handler.init_db()
    return tmp_path


# ============================================================
# 1. SKEMA DATABASE CSV (PANDAS) & ERD
# ============================================================

def test_erd_tables_and_seed_admin():
    """Verifikasi file CSV sesuai ERD.md dan akun admin default terbentuk."""
    data_dir = Path(settings.DATA_DIR)
    for nama_csv in ("pengguna.csv", "biometrik.csv", "absensi.csv"):
        assert (data_dir / nama_csv).exists()

    df_pengguna = pd.read_csv(data_dir / "pengguna.csv", dtype=str, keep_default_na=False)
    assert set(db_handler.KOLOM_PENGGUNA).issubset(df_pengguna.columns)

    admin = db_handler.get_admin_by_username("admin")
    assert admin is not None
    assert admin["role"] == "Administrator"


# ============================================================
# 2. AUTENTIKASI ADMIN (TC11 - TC19)
# ============================================================

def test_auth_login_cases():
    assert validasi_login("admin", "admin123") is True
    assert validasi_login("admin", "salah123") is False
    assert validasi_login("bukanadmin", "admin123") is False
    assert validasi_login("", "") is False
    assert validasi_login("Admin", "ADMIN123") is False
    assert validasi_login(" admin ", " admin123 ") is False


# ============================================================
# 3. MANAJEMEN PENGGUNA & BIOMETRIK (TC32 - TC50)
# ============================================================

def test_user_crud_and_duplicate_nim():
    # Pendaftaran valid -> ID otomatis USR001, USR002
    ok1, id1 = daftar_pengguna_baru("2201001", "Budi Santoso", "Mahasiswa", sim_mode=True)
    ok2, id2 = daftar_pengguna_baru("2201002", "Siti Aminah", "Dosen", sim_mode=True)
    assert (ok1, id1) == (True, "USR001")
    assert (ok2, id2) == (True, "USR002")

    # Field kosong ditolak
    ok_empty, msg_empty = daftar_pengguna_baru("", "Rina", "Mahasiswa", sim_mode=True)
    assert ok_empty is False
    assert "Semua field" in msg_empty

    # Duplikat NIM/NIP ditolak (TC39 fix)
    ok_dup, msg_dup = daftar_pengguna_baru("2201001", "Budi Duplikat", "Mahasiswa", sim_mode=True)
    assert ok_dup is False
    assert "sudah terdaftar" in msg_dup

    # Biometrik 1-to-1 tersimpan
    biometrik = db_handler.get_semua_biometrik()
    assert len(biometrik) == 2
    assert len(biometrik[0][2]) == 128

    # Tampilkan semua
    semua = lihat_semua_pengguna()
    assert set(semua.keys()) == {"USR001", "USR002"}
    assert semua["USR001"]["wajah_terdaftar"] is True

    # Edit sebagian field (kosong tidak menimpa data lama)
    ok_edit, _ = edit_data_pengguna("USR002", nama="", nim_nip="", role="Staf")
    assert ok_edit is True
    u2 = lihat_pengguna("USR002")
    assert u2["nama"] == "Siti Aminah"
    assert u2["role"] == "Staf"

    # Edit dengan NIM/NIP milik user lain ditolak
    ok_edit_dup, _ = edit_data_pengguna("USR002", nim_nip="2201001")
    assert ok_edit_dup is False

    # Hapus user -> cascade hapus biometrik
    assert hapus_data_pengguna("USR002") is True
    assert lihat_pengguna("USR002") is None
    assert len(db_handler.get_semua_biometrik()) == 1


# ============================================================
# 4. PRESENSI, ANTI-DUPLIKASI & LOG UNKNOWN (TC20 - TC29)
# ============================================================

def test_attendance_flow_anti_duplicate_and_unknown(monkeypatch):
    daftar_pengguna_baru("2201001", "Budi Santoso", "Mahasiswa", sim_mode=True)

    # Presensi berhasil
    monkeypatch.setattr("builtins.input", lambda _: "USR001")
    status, detail = proses_kehadiran(sim_mode=True)
    assert status == "berhasil"
    assert detail["nama"] == "Budi Santoso"

    # Percobaan kedua langsung -> ditolak oleh anti-duplikasi
    monkeypatch.setattr("builtins.input", lambda _: "USR001")
    status2, detail2 = proses_kehadiran(sim_mode=True)
    assert status2 == "duplikat"
    assert detail2["delay"] == 30

    # Simulasi waktu sudah melewati delay -> diizinkan absen lagi
    waktu_lama = (datetime.now() - timedelta(minutes=35)).strftime("%Y-%m-%d %H:%M:%S")
    absensi_csv = Path(settings.DATA_DIR) / "absensi.csv"
    df_abs = pd.read_csv(absensi_csv, dtype=str, keep_default_na=False)
    df_abs["timestamp_hadir"] = waktu_lama
    df_abs.to_csv(absensi_csv, index=False, encoding="utf-8")
    monkeypatch.setattr("builtins.input", lambda _: "USR001")
    status3, _ = proses_kehadiran(sim_mode=True)
    assert status3 == "berhasil"

    # Wajah unknown -> tercatat ke file log khusus
    monkeypatch.setattr("builtins.input", lambda _: "UNKNOWN")
    status_unk, _ = proses_kehadiran(sim_mode=True)
    assert status_unk == "unknown"
    with open(settings.UNKNOWN_LOG_PATH, encoding="utf-8") as f:
        isi_log = f.read()
    assert "UNKNOWN" in isi_log

    # ID tidak ditemukan
    monkeypatch.setattr("builtins.input", lambda _: "USR999")
    status_nf, detail_nf = proses_kehadiran(sim_mode=True)
    assert status_nf == "tidak_ditemukan"
    assert detail_nf == "USR999"


# ============================================================
# 5. REKAP FILTER & EKSPOR CSV / EXCEL / JSON (TC51 - TC55)
# ============================================================

def test_report_filter_and_exports():
    daftar_pengguna_baru("2201001", "Budi Santoso", "Mahasiswa", sim_mode=True)
    daftar_pengguna_baru("2201002", "Siti Aminah", "Dosen", sim_mode=True)

    db_handler.tambah_absensi("USR001", datetime(2026, 12, 1, 8, 0, 0))
    db_handler.tambah_absensi("USR002", datetime(2026, 12, 2, 9, 0, 0))

    assert validasi_tanggal("2026-12-02") is True
    assert validasi_tanggal("2026-99-99") is False

    # Filter rentang tanggal & NIM
    semua = filter_absensi()
    assert len(semua) == 2

    hanya_dec2 = filter_absensi(tanggal_mulai="2026-12-02", tanggal_akhir="2026-12-02")
    assert len(hanya_dec2) == 1
    assert hanya_dec2[0]["id_pengguna"] == "USR002"

    by_nim = filter_absensi(id_atau_nim="2201001")
    assert len(by_nim) == 1
    assert by_nim[0]["nama"] == "Budi Santoso"

    # Ekspor CSV
    csv_path = ekspor_csv(semua, label="test")
    with open(csv_path, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 2

    # Ekspor JSON
    json_path = ekspor_json(semua, label="test")
    with open(json_path, encoding="utf-8") as f:
        data_json = json.load(f)
    assert len(data_json) == 2

    # Ekspor Excel (.xlsx valid archive)
    xlsx_path = ekspor_excel(semua, label="test")
    assert zipfile.is_zipfile(xlsx_path)
    with zipfile.ZipFile(xlsx_path) as zf:
        assert "xl/worksheets/sheet1.xml" in zf.namelist()
        sheet_xml = zf.read("xl/worksheets/sheet1.xml").decode("utf-8")
        assert "Budi Santoso" in sheet_xml


# ============================================================
# 6. INTEGRASI CLI & KONFIGURASI .ENV (TC56 - TC70)
# ============================================================

def test_cli_end_to_end_and_config_persistence(capsys):
    # Skenario: Daftar USR001 -> Absen USR001 -> Ubah Config -> Keluar
    inputs = iter([
        "2",                  # Menu 2: Kelola Pengguna
        "admin", "admin123",  # Login
        "1",                  # Sub-menu 1: Daftar baru
        "2201010", "Farhan", "Mahasiswa",
        "",                   # tekan_enter
        "0",                  # kembali ke menu utama
        "1",                  # Menu 1: Catat Kehadiran
        "USR001",             # input ID simulasi
        "",                   # tekan_enter
        "4",                  # Menu 4: Konfigurasi Sistem
        "admin", "admin123",  # Login
        "2", "0.45",          # Ubah threshold -> 0.45
        "",                   # tekan_enter
        "0",                  # kembali
        "0",                  # keluar aplikasi
    ])

    with patch("builtins.input", lambda _="": next(inputs)):
        menu.menu_utama(sim_mode=True)

    output = capsys.readouterr().out
    assert "Farhan" in output
    assert "Kehadiran berhasil dicatat!" in output
    assert settings.config["threshold"] == 0.45
    assert "TOLERANCE_THRESHOLD=0.45" in settings.ENV_PATH.read_text(encoding="utf-8")


# ============================================================
# 7. FAULT TOLERANCE ENGINE KAMERA (SKPL-NF02)
# ============================================================

def test_face_engine_camera_error_graceful(monkeypatch):
    """Jika kamera gagal dibuka, aplikasi mengembalikan error tanpa crash."""
    from engine import face_engine

    class FakeFailedCap:
        def isOpened(self):
            return False

        def release(self):
            pass

    monkeypatch.setattr(face_engine.cv2, "VideoCapture", lambda idx: FakeFailedCap())
    monkeypatch.setattr(face_engine.cv2, "destroyAllWindows", lambda: None)

    ok, msg = face_engine.rekam_wajah(sim_mode=False)
    assert ok is False
    assert "tidak dapat dibuka" in msg

    status, err = face_engine.scan_wajah([], sim_mode=False)
    assert status == "error_kamera"
    assert "tidak dapat dibuka" in err


def test_face_engine_matching_and_unknown_real_mode(monkeypatch):
    """Menguji logika pencocokan embedding (distance <= threshold vs unknown) pada scan_wajah."""
    import numpy as np
    from engine import face_engine

    class FakeOkCap:
        def isOpened(self):
            return True

        def read(self):
            return True, np.zeros((120, 160, 3), dtype=np.uint8)

        def release(self):
            pass

    monkeypatch.setattr(face_engine.cv2, "VideoCapture", lambda idx: FakeOkCap())
    monkeypatch.setattr(face_engine.cv2, "imshow", lambda *a: None)
    monkeypatch.setattr(face_engine.cv2, "waitKey", lambda *a: 0)
    monkeypatch.setattr(face_engine.cv2, "destroyAllWindows", lambda: None)
    monkeypatch.setattr(face_engine.face_recognition, "face_locations", lambda img: [(10, 50, 50, 10)])

    # Kasus 1: Wajah cocok dengan USR001
    vec_budi = np.zeros(128, dtype=np.float64)
    monkeypatch.setattr(face_engine.face_recognition, "face_encodings", lambda img, locs: [vec_budi])
    daftar = [("USR001", "Budi", vec_budi.tolist())]
    status, val = face_engine.scan_wajah(daftar, sim_mode=False)
    assert (status, val) == ("terdeteksi", "USR001")

    # Kasus 2: Wajah jauh melebihi threshold -> unknown setelah 15 frame
    vec_asing = np.ones(128, dtype=np.float64)
    monkeypatch.setattr(face_engine.face_recognition, "face_encodings", lambda img, locs: [vec_asing])
    status_unk, val_unk = face_engine.scan_wajah(daftar, sim_mode=False)
    assert (status_unk, val_unk) == ("unknown", None)


def test_cli_full_menu_navigation_and_error_handling(capsys):
    """Menguji navigasi menu utama, input tidak valid, edit/tampil/hapus user, rekap, dan config error."""
    inputs = iter([
        "abc",                # Menu utama tidak valid
        "",
        "2",                  # Menu 2
        "admin", "salah",     # Login gagal
        "",
        "2",                  # Menu 2 lagi
        "admin", "admin123",  # Login sukses
        "1", "2201099", "Dewi", "Dosen", "",
        "2", "",              # Tampilkan pengguna
        "3", "USR001", "Dewi Sari", "", "", "",  # Edit pengguna
        "9", "",              # Pilihan sub-menu tidak valid
        "4", "USR001", "n", "",  # Batal hapus
        "0",                  # Kembali ke menu utama
        "1", "USR001", "",    # Catat kehadiran Dewi Sari
        "3", "admin", "admin123",
        "2026-99-99", "", "", "",  # Tanggal invalid tidak crash
        "3", "admin", "admin123",
        "", "", "",           # Filter semua
        "2", "",              # Ekspor Excel
        "4", "admin", "admin123",
        "1", "bukan_angka", "",  # Camera index non-numerik
        "2", "1.5", "",       # Threshold > 1.0
        "3", "-5", "",        # Delay negatif
        "0",
        "2", "admin", "admin123",
        "4", "USR001", "y", "",  # Hapus pengguna
        "0",
        "0",                  # Keluar
    ])

    with patch("builtins.input", lambda _="": next(inputs)):
        menu.menu_utama(sim_mode=True)

    out = capsys.readouterr().out
    assert "Pilihan tidak valid" in out
    assert "Username atau password salah" in out
    assert "Dewi Sari" in out
    assert "Format Tanggal Mulai tidak valid" in out
    assert ".xlsx" in out
    assert "berhasil dihapus" in out


