"""
==========================================================================
WHITE-BOX TESTING SUITE — FACIAL ABSENTA
==========================================================================
Menguji struktur internal, aliran input-output, keamanan, percabangan,
perulangan (loop), penanganan pengecualian (exception handling), dan data flow
berdasarkan metode Basis Path Testing (Control Flow Graph & Cyclomatic Complexity).

Setiap kelompok pengujian memverifikasi seluruh independent paths (V(G))
agar setiap jalur eksekusi di dalam program dijalankan minimal satu kali.
"""

import io
import json
import sys
import types
import zipfile
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import MagicMock

import numpy as np
import pandas as pd
import pytest

import main as app_main
from cli import menu, utils
from config import settings
from engine import face_engine
from services import attendance_service, auth_service, report_service, user_service
from storage import db_handler


# ==========================================================================
# FIXTURE ISOLASI LINGKUNGAN (DATABASE, LOG, EXPORT, CONFIG/.ENV)
# ==========================================================================

@pytest.fixture(autouse=True)
def isolasi_whitebox(tmp_path, monkeypatch):
    """Mengisolasi seluruh penyimpanan I/O ke direktori sementara tmp_path."""
    data_dir = tmp_path / "data"
    log_path = tmp_path / "logs" / "unknown_attempts.log"
    export_dir = tmp_path / "exports"
    env_path = tmp_path / ".env"

    monkeypatch.setattr(settings, "DATA_DIR", str(data_dir))
    monkeypatch.setattr(settings, "UNKNOWN_LOG_PATH", str(log_path))
    monkeypatch.setattr(settings, "EXPORT_DIR", str(export_dir))
    monkeypatch.setattr(settings, "ENV_PATH", env_path)
    monkeypatch.setattr(settings, "ADMIN_USERNAME", "admin")
    monkeypatch.setattr(settings, "ADMIN_PASSWORD", "admin123")

    konfig_awal = settings.config.copy()
    settings.config["camera_index"] = 0
    settings.config["threshold"] = 0.6
    settings.config["anti_duplicate_delay_menit"] = 30

    asli_simpan = settings.simpan_config
    monkeypatch.setattr(menu, "simpan_config", lambda: asli_simpan(env_file=env_path))

    db_handler.init_db()
    yield {
        "tmp_path": tmp_path,
        "data_dir": data_dir,
        "log_path": log_path,
        "export_dir": export_dir,
        "env_path": env_path,
    }
    settings.config.update(konfig_awal)


def buat_embedding(nilai=0.0):
    """Menghasilkan vektor 128-dimensi deterministik."""
    vec = [0.0] * 128
    vec[0] = float(nilai)
    return vec


def jalankan_menu_utama(monkeypatch, capsys, inputs):
    """Menjalankan loop menu_utama dengan daftar input simulasi."""
    it = iter(inputs)
    monkeypatch.setattr("builtins.input", lambda prompt="": next(it))
    menu.menu_utama()
    return capsys.readouterr().out

# ==========================================================================
# 1. WHITE-BOX: services/auth_service.py — validasi_login() [V(G) = 3]
# ==========================================================================

class TestWhiteBoxAuthService:
    """CFG validasi_login: N=8, E=9, P=2 -> V(G)=3."""

    def test_path_p1_kredensial_kosong(self):
        """P1: Start -> 1(T) -> 2 -> Exit (username kosong / password kosong)."""
        assert auth_service.validasi_login("", "admin123") is False
        assert auth_service.validasi_login("admin", "") is False
        assert auth_service.validasi_login("", "") is False

    def test_path_p2_username_tidak_ditemukan(self):
        """P2: Start -> 1(F) -> 3 -> 4(T) -> 5 -> Exit."""
        assert auth_service.validasi_login("bukanadmin", "admin123") is False

    def test_path_p3_username_ada_verifikasi_password(self):
        """P3: Start -> 1(F) -> 3 -> 4(F) -> 6 -> Exit (password cocok & salah)."""
        assert auth_service.validasi_login("admin", "admin123") is True
        assert auth_service.validasi_login("admin", "salah123") is False
        assert auth_service.validasi_login("Admin", "admin123") is False


# ==========================================================================
# 2. WHITE-BOX: storage/db_handler.py — Keamanan, CSV, & Query Data Flow
# ==========================================================================

class TestWhiteBoxDbHandler:
    """Pengujian jalur internal db_handler (password hash, CSV edge cases, CRUD, query)."""

    def test_verifikasi_password_semua_jalur(self):
        """CFG verifikasi_password: N=8, E=9, P=2 -> V(G)=3."""
        # P1: stored_hash kosong atau tidak mengandung '$'
        assert db_handler.verifikasi_password("admin123", "") is False
        assert db_handler.verifikasi_password("admin123", "tanpadollar") is False
        # P2: salt bukan heksadesimal -> ValueError
        assert db_handler.verifikasi_password("admin123", "zzzz$deadbeef") is False
        # P3: format valid -> cocok (True) & tidak cocok (False)
        hashed = db_handler.hash_password("rahasia")
        assert db_handler.verifikasi_password("rahasia", hashed) is True
        assert db_handler.verifikasi_password("salah", hashed) is False

    def test_baca_csv_dan_init_db_edge_cases(self, isolasi_whitebox):
        """Menguji _baca_csv saat file tidak ada, 0 byte (EmptyDataError), & kolom kurang."""
        # File tidak ada
        df_kosong = db_handler._baca_csv("tidak_ada.csv", db_handler.KOLOM_PENGGUNA)
        assert df_kosong.empty
        assert list(df_kosong.columns) == db_handler.KOLOM_PENGGUNA

        # File 0 byte (EmptyDataError)
        path_nol = isolasi_whitebox["data_dir"] / "nol.csv"
        path_nol.write_text("", encoding="utf-8")
        df_nol = db_handler._baca_csv("nol.csv", db_handler.KOLOM_BIOMETRIK)
        assert df_nol.empty

        # File dengan kolom tidak lengkap
        path_parsial = isolasi_whitebox["data_dir"] / "parsial.csv"
        path_parsial.write_text("id_pengguna\nUSR001\n", encoding="utf-8")
        df_parsial = db_handler._baca_csv("parsial.csv", db_handler.KOLOM_PENGGUNA)
        assert list(df_parsial.columns) == db_handler.KOLOM_PENGGUNA
        assert df_parsial.iloc[0]["nim_nip"] == ""

        # init_db saat admin sudah ada tidak menggandakan ADM001
        db_handler.init_db()
        df_admin = db_handler._baca_csv("pengguna.csv", db_handler.KOLOM_PENGGUNA)
        assert len(df_admin[df_admin["role"] == "Administrator"]) == 1

    def test_helper_id_dan_pengguna_semua_jalur(self):
        """Menguji _generate_id_pengguna, _next_int_id, get_semua_pengguna, get_pengguna."""
        # _next_int_id pada dataframe kosong & non-numerik
        assert db_handler._next_int_id(pd.DataFrame(columns=["id"]), "id") == 1
        assert db_handler._next_int_id(pd.DataFrame([{"id": "abc"}]), "id") == 1

        # _generate_id_pengguna melewati non-USR dan non-digit
        df_mix = pd.DataFrame([
            {"id_pengguna": "ADM001"},
            {"id_pengguna": "USRXYZ"},
            {"id_pengguna": "USR003"},
        ])
        assert db_handler._generate_id_pengguna(df_mix) == "USR004"

        # get_semua_pengguna saat hanya ada admin
        assert db_handler.get_semua_pengguna() == {}
        assert db_handler.get_pengguna("USR999") is None

        # Tambah pengguna dan cek get_pengguna
        uid = db_handler.tambah_pengguna("Andi", "2201001", "Mahasiswa", buat_embedding(0.1))
        assert uid == "USR001"
        assert db_handler.get_pengguna("USR001")["wajah_terdaftar"] is True
        assert len(db_handler.get_semua_pengguna()) == 1

    def test_get_pengguna_by_id_atau_nim_semua_jalur(self):
        """CFG get_pengguna_by_id_atau_nim: N=11, E=13, P=3 -> V(G)=4."""
        db_handler.tambah_pengguna("Budi", "2201001", "Mahasiswa", buat_embedding(0.1))

        # P1: kunci kosong / spasi
        assert db_handler.get_pengguna_by_id_atau_nim("") is None
        assert db_handler.get_pengguna_by_id_atau_nim("   ") is None
        # P2: ditemukan langsung lewat id_pengguna
        res_id = db_handler.get_pengguna_by_id_atau_nim("USR001")
        assert res_id is not None and res_id["nim_nip"] == "2201001"
        # P3: tidak cocok id_pengguna, ditemukan lewat nim_nip
        res_nim = db_handler.get_pengguna_by_id_atau_nim(" 2201001 ")
        assert res_nim is not None and res_nim["id_pengguna"] == "USR001"
        # P4: tidak ditemukan di kedua kolom
        assert db_handler.get_pengguna_by_id_atau_nim("USR999") is None

    def test_update_dan_hapus_pengguna_semua_jalur(self):
        """Menguji seluruh cabang update_pengguna dan hapus_pengguna."""
        uid = db_handler.tambah_pengguna("Citra", "2201003", "Dosen", buat_embedding(0.2))
        db_handler.tambah_absensi(uid, timestamp_dt=datetime(2026, 12, 14, 8, 0, 0))

        # update_pengguna: target tidak ada / admin -> False
        assert db_handler.update_pengguna("ADM001", nama="Hacker") is False
        assert db_handler.update_pengguna("USR999", nama="X") is False
        # update_pengguna: tidak ada field valid berubah -> early return True
        assert db_handler.update_pengguna(uid, nama="") is True
        # update_pengguna: ubah field valid -> True
        assert db_handler.update_pengguna(uid, nama="Citra Baru") is True
        assert db_handler.get_pengguna(uid)["nama"] == "Citra Baru"

        # hapus_pengguna: admin/tidak ada -> False; user valid -> cascade True
        assert db_handler.hapus_pengguna("ADM001") is False
        assert db_handler.hapus_pengguna(uid) is True
        assert db_handler.get_pengguna(uid) is None
        assert db_handler.get_absensi_terakhir(uid) is None

    def test_get_semua_biometrik_filter_dan_json_rusak(self, isolasi_whitebox):
        """Menguji get_semua_biometrik: kosong, hanya admin, JSON invalid, dan data valid."""
        # Kosong
        assert db_handler.get_semua_biometrik() == []

        # Tambah biometrik untuk admin (seharusnya diabaikan oleh filter role != Administrator)
        df_bio = pd.DataFrame([
            {"id_biometrik": "1", "id_pengguna": "ADM001", "vector_embedding": json.dumps(buat_embedding(0.5))},
        ])
        db_handler._simpan_csv(df_bio, "biometrik.csv", db_handler.KOLOM_BIOMETRIK)
        assert db_handler.get_semua_biometrik() == []

        # Tambah user normal dengan JSON rusak, JSON non-list, dan JSON valid
        u1 = db_handler.tambah_pengguna("Dina", "2201004", "Staf", buat_embedding(0.3))
        df_bio2 = db_handler._baca_csv("biometrik.csv", db_handler.KOLOM_BIOMETRIK)
        df_bio2.loc[df_bio2["id_pengguna"] == u1, "vector_embedding"] = "{json_rusak"
        db_handler._simpan_csv(df_bio2, "biometrik.csv", db_handler.KOLOM_BIOMETRIK)
        assert db_handler.get_semua_biometrik() == []

        df_bio2.loc[df_bio2["id_pengguna"] == u1, "vector_embedding"] = json.dumps([])
        db_handler._simpan_csv(df_bio2, "biometrik.csv", db_handler.KOLOM_BIOMETRIK)
        assert db_handler.get_semua_biometrik() == []

        df_bio2.loc[df_bio2["id_pengguna"] == u1, "vector_embedding"] = json.dumps(buat_embedding(0.3))
        db_handler._simpan_csv(df_bio2, "biometrik.csv", db_handler.KOLOM_BIOMETRIK)
        hasil = db_handler.get_semua_biometrik()
        assert len(hasil) == 1
        assert hasil[0][:3] == (u1, "Dina", "2201004")

    def test_get_riwayat_absensi_semua_jalur_filter(self):
        """CFG get_riwayat_absensi: N=18, E=23, P=6 -> V(G)=7."""
        # P1: absensi kosong -> []
        assert db_handler.get_riwayat_absensi() == []

        u1 = db_handler.tambah_pengguna("Eko", "2201005", "Mahasiswa", buat_embedding(0.1))
        u2 = db_handler.tambah_pengguna("Fani", "2201006", "Dosen", buat_embedding(0.2))
        db_handler.tambah_absensi(u1, timestamp_dt=datetime(2026, 12, 10, 8, 0, 0))
        db_handler.tambah_absensi(u2, timestamp_dt=datetime(2026, 12, 14, 9, 0, 0))

        # P2: tanpa filter -> semua baris via loop
        assert len(db_handler.get_riwayat_absensi()) == 2
        # P3: filter tanggal_mulai saja
        assert len(db_handler.get_riwayat_absensi(tanggal_mulai="2026-12-12")) == 1
        # P4: filter tanggal_akhir saja
        assert len(db_handler.get_riwayat_absensi(tanggal_akhir="2026-12-12")) == 1
        # P5: filter id_atau_nim saja (via NIM)
        res_nim = db_handler.get_riwayat_absensi(id_atau_nim="2201005")
        assert len(res_nim) == 1 and res_nim[0]["id_pengguna"] == u1
        # P6: kombinasi filter yang menghasilkan DataFrame kosong -> []
        assert db_handler.get_riwayat_absensi("2026-12-13", "2026-12-14", u1) == []
        # P7: kombinasi filter cocok penuh
        res_full = db_handler.get_riwayat_absensi("2026-12-13", "2026-12-14", "2201006")
        assert len(res_full) == 1 and res_full[0]["nama"] == "Fani"


# ==========================================================================
# 3. WHITE-BOX: services/user_service.py — CRUD & Validasi
# ==========================================================================

class TestWhiteBoxUserService:
    """CFG daftar_pengguna_baru [V(G)=5], edit_data_pengguna [V(G)=6], hapus_data_pengguna."""

    def test_daftar_pengguna_baru_semua_jalur(self, monkeypatch):
        """Menguji seluruh 5 independent paths pada daftar_pengguna_baru()."""
        # P1: field kosong/spasi
        assert user_service.daftar_pengguna_baru(" ", "Nama", "Mahasiswa") == (False, "Semua field harus diisi!")
        # P2: role Administrator ditolak
        ok, msg = user_service.daftar_pengguna_baru("2201001", "Admin Palsu", "Administrator")
        assert ok is False and "Administrator" in msg
        # P3: rekam_wajah gagal
        monkeypatch.setattr(user_service, "rekam_wajah", lambda: (False, "Kamera dibatalkan."))
        assert user_service.daftar_pengguna_baru("2201001", "Gita", "Mahasiswa") == (False, "Kamera dibatalkan.")
        # P4: rekam_wajah sukses -> pendaftaran berhasil
        monkeypatch.setattr(user_service, "rekam_wajah", lambda: (True, buat_embedding(0.4)))
        assert user_service.daftar_pengguna_baru("2201001", "Gita", "Mahasiswa") == (True, "USR001")
        # P5: NIM/NIP duplikat ditolak sebelum membuka kamera
        assert user_service.daftar_pengguna_baru("2201001", "Gita 2", "Dosen") == (
            False, "NIM/NIP '2201001' sudah terdaftar!"
        )

    def test_edit_dan_hapus_data_pengguna_semua_jalur(self, monkeypatch):
        """Menguji seluruh 6 independent paths pada edit_data_pengguna() & jalur hapus."""
        monkeypatch.setattr(user_service, "rekam_wajah", lambda: (True, buat_embedding(0.5)))
        user_service.daftar_pengguna_baru("2201001", "Hana", "Mahasiswa")
        user_service.daftar_pengguna_baru("2201002", "Indra", "Dosen")

        # P1: pengguna tidak ditemukan (atau ADM001)
        ok1, _ = user_service.edit_data_pengguna("USR999", nama="X")
        assert ok1 is False
        assert user_service.lihat_pengguna("ADM001") is None
        # P2: ubah role ke Administrator ditolak
        ok2, _ = user_service.edit_data_pengguna("2201001", role="administrator")
        assert ok2 is False
        # P3: ubah NIM ke NIM yang sudah dipakai orang lain -> gagal duplikat
        ok3, msg3 = user_service.edit_data_pengguna("2201001", nim_nip="2201002")
        assert ok3 is False and "USR002" in msg3
        # P4: ubah NIM ke NIM baru yang belum dipakai -> sukses
        ok4, _ = user_service.edit_data_pengguna("2201001", nama="Hana Putri", nim_nip="2201010")
        assert ok4 is True
        # P5: nim_nip kosong / sama (skip cek duplikat) -> sukses
        ok5, _ = user_service.edit_data_pengguna("USR001", nama="", nim_nip="", role="Asisten")
        assert ok5 is True
        # P6: update_pengguna mengembalikan False (simulasi kegagalan layer DB)
        monkeypatch.setattr(user_service, "update_pengguna", lambda *a, **k: False)
        ok6, msg6 = user_service.edit_data_pengguna("USR001", nama="Gagal")
        assert ok6 is False and "Gagal memperbarui" in msg6

        # Hapus tidak ketemu & hapus ketemu via NIM/NIP
        assert user_service.hapus_data_pengguna("TIDAKADA") is False
        assert user_service.hapus_data_pengguna("2201010") is True
        assert user_service.lihat_semua_pengguna().keys() == {"USR002"}


# ==========================================================================
# 4. WHITE-BOX: services/attendance_service.py — proses_kehadiran() [V(G)=7]
# ==========================================================================

class TestWhiteBoxAttendanceService:
    """CFG proses_kehadiran: N=19, E=24, P=6 -> V(G)=7."""

    def test_semua_jalur_proses_kehadiran(self, monkeypatch, isolasi_whitebox):
        monkeypatch.setattr(user_service, "rekam_wajah", lambda: (True, buat_embedding(0.6)))
        user_service.daftar_pengguna_baru("2201001", "Joko", "Mahasiswa")

        # P1: status_scan == "batal"
        monkeypatch.setattr(attendance_service, "scan_wajah", lambda bio: ("batal", None))
        assert attendance_service.proses_kehadiran() == ("batal", "Pemindaian wajah dibatalkan.")

        # P2: status_scan == "error_kamera"
        monkeypatch.setattr(attendance_service, "scan_wajah", lambda bio: ("error_kamera", "Kamera putus"))
        assert attendance_service.proses_kehadiran() == ("error_kamera", "Kamera putus")

        # P3: status_scan == "unknown"
        monkeypatch.setattr(attendance_service, "scan_wajah", lambda bio: ("unknown", None))
        st, detail = attendance_service.proses_kehadiran()
        assert st == "unknown" and "Wajah tidak dikenal" in detail
        assert isolasi_whitebox["log_path"].exists()

        # P4: pengguna None atau Administrator -> tidak_ditemukan
        monkeypatch.setattr(attendance_service, "scan_wajah", lambda bio: ("terdeteksi", "ADM001"))
        assert attendance_service.proses_kehadiran() == ("tidak_ditemukan", "ADM001")

        # P5: absensi pertama (terakhir_str is None) -> berhasil
        monkeypatch.setattr(attendance_service, "scan_wajah", lambda bio: ("terdeteksi", "USR001"))
        st_ok, d_ok = attendance_service.proses_kehadiran()
        assert st_ok == "berhasil" and d_ok["nim_nip"] == "2201001"

        # P6: absensi ulang dalam masa jeda (selisih < delay_menit) -> duplikat
        st_dup, d_dup = attendance_service.proses_kehadiran()
        assert st_dup == "duplikat" and d_dup["delay"] == 30

        # P7a: melewati jeda (selisih >= delay_menit) -> berhasil
        df_abs = pd.read_csv(isolasi_whitebox["data_dir"] / "absensi.csv", dtype=str)
        waktu_lama = (datetime.now() - timedelta(minutes=31)).strftime("%Y-%m-%d %H:%M:%S")
        df_abs.loc[df_abs["id_pengguna"] == "USR001", "timestamp_hadir"] = waktu_lama
        df_abs.to_csv(isolasi_whitebox["data_dir"] / "absensi.csv", index=False)
        assert attendance_service.proses_kehadiran()[0] == "berhasil"

        # P7b: delay_menit == 0 menonaktifkan anti-duplikasi -> langsung berhasil
        settings.config["anti_duplicate_delay_menit"] = 0
        assert attendance_service.proses_kehadiran()[0] == "berhasil"


# ==========================================================================
# 5. WHITE-BOX: engine/face_engine.py — rekam_wajah() [V(G)=9] & scan_wajah() [V(G)=10]
# ==========================================================================

class TestWhiteBoxFaceEngine:
    """Menguji seluruh cabang loop, timeout, threshold, dan exception pada face_engine."""

    def test_rekam_wajah_semua_jalur(self, monkeypatch):
        """CFG rekam_wajah: N=25, E=32, P=8 -> V(G)=9."""
        # P1: Kamera gagal dibuka
        cap_closed = MagicMock()
        cap_closed.isOpened.return_value = False
        monkeypatch.setattr(face_engine.cv2, "VideoCapture", lambda idx: cap_closed)
        ok, msg = face_engine.rekam_wajah()
        assert ok is False and "tidak dapat dibuka" in msg

        # Setup kamera terbuka untuk jalur-jalur di dalam loop
        dummy_frame = np.zeros((100, 100, 3), dtype=np.uint8)
        cap_open = MagicMock()
        cap_open.isOpened.return_value = True
        monkeypatch.setattr(face_engine.cv2, "VideoCapture", lambda idx: cap_open)
        monkeypatch.setattr(face_engine.cv2, "imshow", lambda *a, **k: None)

        # P2: cap.read() gagal (ret=False)
        cap_open.read.return_value = (False, None)
        ok, msg = face_engine.rekam_wajah()
        assert ok is False and "Gagal membaca frame" in msg

        # P3: Exception di dalam try + destroyAllWindows juga melempar error di finally
        cap_open.read.side_effect = RuntimeError("Kamera crash")
        monkeypatch.setattr(face_engine.cv2, "destroyAllWindows", lambda: (_ for _ in ()).throw(RuntimeError("GUI err")))
        ok, msg = face_engine.rekam_wajah()
        assert ok is False and "Kamera crash" in msg

        # Reset read & destroyAllWindows untuk jalur tombol & deteksi wajah
        cap_open.read.side_effect = None
        cap_open.read.return_value = (True, dummy_frame)
        monkeypatch.setattr(face_engine.cv2, "destroyAllWindows", lambda: None)

        # P4: Preview (bukan SPASI/Q) -> lalu Q untuk keluar
        tombol_p4 = iter([ord("a"), ord("q")])
        monkeypatch.setattr(face_engine.cv2, "waitKey", lambda ms: next(tombol_p4))
        monkeypatch.setattr(face_engine.face_recognition, "face_locations", lambda img: [(5, 25, 25, 5)])
        ok, msg = face_engine.rekam_wajah()
        assert ok is False and "dibatalkan" in msg

        # P5, P6, P7, P8: SPASI (0 wajah) -> SPASI (>1 wajah) -> SPASI (encodings=[]) -> SPASI (sukses)
        tombol_p58 = iter([32, 32, 32, 32])
        monkeypatch.setattr(face_engine.cv2, "waitKey", lambda ms: next(tombol_p58))
        lokasi_seq = iter([
            [],                                    # preview 1
            [],                                    # full 1 -> 0 wajah (P5)
            [(10, 40, 40, 10)],                    # preview 2
            [(10, 40, 40, 10), (50, 90, 90, 50)],  # full 2 -> >1 wajah (P6)
            [(10, 40, 40, 10)],                    # preview 3
            [(10, 40, 40, 10)],                    # full 3 -> 1 wajah, encodings kosong (P7)
            [(10, 40, 40, 10)],                    # preview 4
            [(10, 40, 40, 10)],                    # full 4 -> 1 wajah, sukses (P8)
        ])
        monkeypatch.setattr(face_engine.face_recognition, "face_locations", lambda img: next(lokasi_seq))
        enc_seq = iter([[], [np.array(buat_embedding(0.77))]])
        monkeypatch.setattr(face_engine.face_recognition, "face_encodings", lambda img, locs: next(enc_seq))

        ok, vec = face_engine.rekam_wajah()
        assert ok is True and len(vec) == 128 and vec[0] == 0.77

    def test_scan_wajah_semua_jalur(self, monkeypatch):
        """CFG scan_wajah: N=26, E=34, P=9 -> V(G)=10."""
        daftar_bio = [("USR001", "Budi", "2201001", buat_embedding(0.0))]

        # P1: Kamera gagal dibuka
        cap_closed = MagicMock()
        cap_closed.isOpened.return_value = False
        monkeypatch.setattr(face_engine.cv2, "VideoCapture", lambda idx: cap_closed)
        assert face_engine.scan_wajah(daftar_bio)[0] == "error_kamera"

        dummy_frame = np.zeros((100, 100, 3), dtype=np.uint8)
        cap_open = MagicMock()
        cap_open.isOpened.return_value = True
        monkeypatch.setattr(face_engine.cv2, "VideoCapture", lambda idx: cap_open)
        monkeypatch.setattr(face_engine.cv2, "imshow", lambda *a, **k: None)
        monkeypatch.setattr(face_engine.cv2, "destroyAllWindows", lambda: None)

        # P2: Timeout 30 detik
        waktu_seq = iter([0.0, 31.0])
        monkeypatch.setattr(face_engine.time, "time", lambda: next(waktu_seq))
        st, msg = face_engine.scan_wajah(daftar_bio)
        assert st == "batal" and "timeout" in msg.lower()

        # P3: Exception di dalam try + destroyAllWindows error di finally
        monkeypatch.setattr(face_engine.time, "time", lambda: 0.0)
        cap_open.read.side_effect = RuntimeError("Driver error")
        monkeypatch.setattr(face_engine.cv2, "destroyAllWindows", lambda: (_ for _ in ()).throw(RuntimeError("GUI")))
        st, msg = face_engine.scan_wajah(daftar_bio)
        assert st == "error_kamera" and "Driver error" in msg

        # Reset mocks
        cap_open.read.side_effect = None
        cap_open.read.return_value = (True, dummy_frame)
        monkeypatch.setattr(face_engine.cv2, "destroyAllWindows", lambda: None)

        # P4: Kamera terputus saat read()
        cap_open.read.return_value = (False, None)
        assert face_engine.scan_wajah(daftar_bio)[0] == "error_kamera"

        # P5: Tidak ada wajah terdeteksi -> lalu tombol ESC (27) membatalkan
        cap_open.read.return_value = (True, dummy_frame)
        monkeypatch.setattr(face_engine.face_recognition, "face_locations", lambda img: [])
        monkeypatch.setattr(face_engine.cv2, "waitKey", lambda ms: 27)
        assert face_engine.scan_wajah(daftar_bio) == ("batal", None)

        # P6 & P7: Wajah ada -> encodings kosong (1 frame) -> lanjut loop -> jarak > threshold (14x) -> unknown (frame ke-15)
        monkeypatch.setattr(face_engine.face_recognition, "face_locations", lambda img: [(10, 40, 40, 10)])
        enc_seq = iter([[]] + [[np.array(buat_embedding(5.0))] for _ in range(15)])
        monkeypatch.setattr(face_engine.face_recognition, "face_encodings", lambda img, locs: next(enc_seq))
        monkeypatch.setattr(face_engine.cv2, "waitKey", lambda ms: 255)
        assert face_engine.scan_wajah(daftar_bio) == ("unknown", None)

        # P8: Wajah cocok (jarak_min <= threshold)
        monkeypatch.setattr(
            face_engine.face_recognition, "face_encodings", lambda img, locs: [np.array(buat_embedding(0.2))]
        )
        assert face_engine.scan_wajah(daftar_bio) == ("terdeteksi", "USR001")


# ==========================================================================
# 6. WHITE-BOX: services/report_service.py & config/settings.py & main.py
# ==========================================================================

class TestWhiteBoxReportConfigMain:
    """Menguji validasi_tanggal, ekspor (termasuk branch openpyxl), settings, utils, dan main."""

    def test_report_service_semua_jalur(self, monkeypatch):
        # validasi_tanggal: valid, tidak zero-padded, ValueError
        assert report_service.validasi_tanggal("2026-12-14") is True
        assert report_service.validasi_tanggal("2026-12-2") is False
        assert report_service.validasi_tanggal("2026-99-99") is False

        data = [
            {
                "id_absensi": 1,
                "id_pengguna": "USR001",
                "nim_nip": "2201001",
                "nama": "Kiki",
                "role": "Mahasiswa",
                "tanggal_hadir": "2026-12-14",
                "waktu_hadir": "08:00:00",
                "timestamp_hadir": "2026-12-14 08:00:00",
                "status": "Hadir",
            }
        ]
        assert report_service.filter_absensi() == []
        p_csv = Path(report_service.ekspor_csv(data, "uji"))
        p_json = Path(report_service.ekspor_json(data, "uji"))
        assert p_csv.exists() and p_json.exists()

        # Jalur fallback openpyxl tidak terpasang (_tulis_xlsx_sederhana + >26 kolom Excel)
        assert report_service._nama_kolom_excel(26) == "AA"
        monkeypatch.setitem(sys.modules, "openpyxl", None)
        p_xlsx = Path(report_service.ekspor_excel(data, "uji"))
        with zipfile.ZipFile(p_xlsx, "r") as zf:
            assert "xl/worksheets/sheet1.xml" in zf.namelist()

        # Jalur openpyxl tersedia (mock modul openpyxl)
        ws_mock = MagicMock()
        wb_mock = MagicMock()
        wb_mock.active = ws_mock
        openpyxl_mock = types.SimpleNamespace(Workbook=lambda: wb_mock)
        monkeypatch.setitem(sys.modules, "openpyxl", openpyxl_mock)
        report_service.ekspor_excel(data, "uji_openpyxl")
        wb_mock.save.assert_called_once()

    def test_settings_dan_utils_semua_jalur(self, tmp_path, monkeypatch):
        # _resolve_path relatif vs absolut
        abs_p = str(tmp_path / "custom")
        assert settings._resolve_path(abs_p) == abs_p
        assert Path(settings._resolve_path("relatif")).is_absolute()

        # _baca_int & _baca_float: None, kosong, invalid, valid
        monkeypatch.delenv("TEST_INT", raising=False)
        assert settings._baca_int("TEST_INT", 7) == 7
        monkeypatch.setenv("TEST_INT", "   ")
        assert settings._baca_int("TEST_INT", 7) == 7
        monkeypatch.setenv("TEST_INT", "bukan_angka")
        assert settings._baca_int("TEST_INT", 7) == 7
        monkeypatch.setenv("TEST_INT", "12")
        assert settings._baca_int("TEST_INT", 7) == 12

        monkeypatch.delenv("TEST_FLT", raising=False)
        assert settings._baca_float("TEST_FLT", 0.6) == 0.6
        monkeypatch.setenv("TEST_FLT", "")
        assert settings._baca_float("TEST_FLT", 0.6) == 0.6
        monkeypatch.setenv("TEST_FLT", "abc")
        assert settings._baca_float("TEST_FLT", 0.6) == 0.6
        monkeypatch.setenv("TEST_FLT", "0.45")
        assert settings._baca_float("TEST_FLT", 0.6) == 0.45

        # simpan_config: membuat .env baru lalu memperbarui .env yang sudah ada
        env_baru = tmp_path / "baru.env"
        settings.simpan_config(env_file=env_baru)
        assert env_baru.exists()
        settings.config["camera_index"] = 2
        settings.simpan_config(env_file=env_baru)
        assert "CAMERA_INDEX=2" in env_baru.read_text(encoding="utf-8")

        # cli/utils tekan_enter normal dan EOFError
        monkeypatch.setattr("builtins.input", lambda prompt="": "")
        utils.tekan_enter()
        monkeypatch.setattr("builtins.input", lambda prompt="": (_ for _ in ()).throw(EOFError()))
        utils.tekan_enter()

        # main.parse_args & blok __main__
        import runpy
        old_argv = sys.argv
        try:
            sys.argv = ["main.py"]
            args = app_main.parse_args()
            assert vars(args) == {}

            dipanggil = []
            monkeypatch.setattr(db_handler, "init_db", lambda: dipanggil.append("init_db"))
            monkeypatch.setattr(menu, "menu_utama", lambda: dipanggil.append("menu_utama"))
            runpy.run_path(app_main.__file__, run_name="__main__")
            assert dipanggil == ["init_db", "menu_utama"]
        finally:
            sys.argv = old_argv


# ==========================================================================
# 7. WHITE-BOX: cli/menu.py — Seluruh Cabang Menu & Penanganan Error I/O
# ==========================================================================

class TestWhiteBoxCliMenu:
    """Menjalankan seluruh percabangan UI di cli/menu.py."""

    def test_menu_catat_kehadiran_enam_status(self, monkeypatch, capsys):
        skenario = iter([
            ("batal", "Dibatalkan."),
            ("error_kamera", "Kamera rusak."),
            ("unknown", "2026-12-14 08:00:00 - Unknown"),
            ("tidak_ditemukan", "USR999"),
            ("duplikat", {"nama": "Lina", "delay": 30, "sisa_menit": 10}),
            ("berhasil", {
                "id_pengguna": "USR001",
                "nama": "Lina",
                "nim_nip": "2201007",
                "role": "Mahasiswa",
                "waktu": "2026-12-14 08:01:00",
            }),
        ])
        monkeypatch.setattr(menu, "proses_kehadiran", lambda: next(skenario))
        out = jalankan_menu_utama(monkeypatch, capsys, [
            "1", "", "1", "", "1", "", "1", "", "1", "", "1", "", "0"
        ])
        assert "Dibatalkan." in out
        assert "Kamera rusak." in out
        assert "Wajah tidak dikenali (Unknown)." in out
        assert "ID 'USR999' tidak ditemukan dalam data." in out
        assert "coba lagi ~10 menit lagi" in out
        assert "Kehadiran berhasil dicatat!" in out

    def test_menu_kelola_dan_rekap_dan_konfigurasi_dan_interrupt(self, monkeypatch, capsys):
        monkeypatch.setattr(user_service, "rekam_wajah", lambda: (True, buat_embedding(0.8)))

        # Eksekusi menu 2 (daftar gagal -> daftar sukses -> tampil -> edit -> hapus), menu 3, menu 4
        out = jalankan_menu_utama(
            monkeypatch,
            capsys,
            [
                "9", "",                                 # pilihan menu utama invalid
                "2", "admin", "salah", "",                # login gagal
                "2", "admin", "admin123",
                "2", "",                                  # tampil saat kosong
                "1", "", "Nama", "Mahasiswa", "",         # daftar gagal (NIM kosong)
                "1", "2201008", "Mira", "Mahasiswa", "",  # daftar sukses -> USR001
                "2", "", "",                              # tampil semua
                "2", "2201008", "",                       # cari via NIM
                "2", "TIDAK", "",                         # cari tidak ketemu
                "3", "TIDAK", "",                         # edit tidak ketemu
                "3", "2201008", "", "", "Administrator", "",  # edit gagal (role Administrator)
                "3", "2201008", "Mira", "2201008", "Dosen", "",  # edit sukses
                "4", "TIDAK", "",                         # hapus tidak ketemu
                "4", "2201008", "n", "",                  # hapus batal
                "8", "",                                  # sub-menu 2 invalid
                "0",
                # Menu 3: semua cabang validasi + ekspor + OSError
                "3", "admin", "admin123", "2026-13-01", "2026-12-14", "", "",
                "3", "admin", "admin123", "2026-12-14", "2026-99-01", "", "",
                "3", "admin", "admin123", "2026-12-15", "2026-12-14", "", "",
                "3", "admin", "admin123", "", "", "", "", # data absensi kosong
                # Menu 4: semua cabang valid/invalid konfigurasi
                "4", "admin", "admin123",
                "1", "-1", "", "1", "abc", "", "1", "0", "",
                "2", "1.5", "", "2", "abc", "", "2", "0.5", "",
                "3", "-5", "", "3", "abc", "", "3", "10", "",
                "9", "", "0",
                # Hapus USR001 agar cabang konfirmasi 'y' juga tercakup
                "2", "admin", "admin123", "4", "USR001", "y", "", "0",
                "0",
            ],
        )
        assert "Pilihan tidak valid. Silakan coba lagi." in out
        assert "Semua field harus diisi!" in out
        assert "Pengguna berhasil didaftarkan!" in out
        assert "Data pengguna 'USR001' berhasil diperbarui." in out
        assert "Format Tanggal Mulai tidak valid!" in out
        assert "Format Tanggal Akhir tidak valid!" in out
        assert "Tanggal Mulai tidak boleh lebih besar dari Tanggal Akhir!" in out
        assert "Tidak ada data absensi yang sesuai filter." in out
        assert "Aplikasi Facial Absenta ditutup." in out

        # Uji cabang ekspor Menu 3 (1, 2, 3, 0/else, dan OSError)
        uid_nadia = db_handler.tambah_pengguna("Nadia", "2201009", "Staf", buat_embedding(0.9))
        db_handler.tambah_absensi(uid_nadia, timestamp_dt=datetime(2026, 12, 14, 10, 0, 0))
        out_ekspor = jalankan_menu_utama(
            monkeypatch,
            capsys,
            [
                "3", "admin", "admin123", "", "", "", "1", "",
                "3", "admin", "admin123", "", "", "", "2", "",
                "3", "admin", "admin123", "", "", "", "3", "",
                "3", "admin", "admin123", "", "", "", "0", "",
                "0",
            ],
        )
        assert out_ekspor.count("Laporan berhasil diekspor ke") == 3
        assert "Ekspor dibatalkan." in out_ekspor

        # Simulasi OSError saat ekspor
        monkeypatch.setattr(menu, "ekspor_csv", lambda *a, **k: (_ for _ in ()).throw(OSError("Disk penuh")))
        out_os = jalankan_menu_utama(
            monkeypatch,
            capsys,
            ["3", "admin", "admin123", "", "", "", "1", "", "0"],
        )
        assert "Gagal menulis file laporan: Disk penuh" in out_os

        # Simulasi KeyboardInterrupt pada menu_utama
        monkeypatch.setattr("builtins.input", lambda prompt="": (_ for _ in ()).throw(KeyboardInterrupt()))
        menu.menu_utama()
        assert "Aplikasi Facial Absenta dihentikan oleh pengguna." in capsys.readouterr().out
